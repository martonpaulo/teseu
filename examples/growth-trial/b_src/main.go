// Command lendb is the Lend server in a usual layout: one package, one binary.
package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"log"
	"net/http"
	"os"
	//<step1>
	"strconv"
	"strings"
	//</step1>
	"sync"
	"time"
)

type Loan struct {
	ID       string    `json:"id"`
	Item     string    `json:"item"`
	Borrower string    `json:"borrower"`
	LentOn   time.Time `json:"lent_on"`
	DueOn    time.Time `json:"due_on"`
	Note     string    `json:"note,omitempty"`
}

//<step2>
type Store interface {
	All() ([]Loan, error)
	Add(Loan) error
}

//</step2>
type memStore struct {
	mu    sync.Mutex
	loans []Loan
}

func (s *memStore) All() ([]Loan, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	return append([]Loan(nil), s.loans...), nil
}

func (s *memStore) Add(l Loan) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.loans = append(s.loans, l)
	return nil
}

type server struct {
	//<step2>
	store Store
	//</step2>
	//<day1only>
	store *memStore
	//</day1only>
	now func() time.Time
}

func (s *server) routes() http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /v1/loans", s.listV1)
	//<step1>
	mux.HandleFunc("GET /v2/loans", s.listV2)
	mux.HandleFunc("POST /v2/loans", s.lendV2)
	//</step1>
	return mux
}

func (s *server) listV1(w http.ResponseWriter, r *http.Request) {
	//<step1>
	w.Header().Set("Deprecation", "@1782864000")
	w.Header().Set("Sunset", "Thu, 01 Jul 2027 00:00:00 GMT")
	w.Header().Set("Link", `</v2/loans>; rel="successor-version"`)
	//</step1>
	loans, err := s.store.All()
	if err != nil {
		http.Error(w, "the loans cannot be read", 500)
		return
	}
	type row struct {
		ID     string `json:"id"`
		Item   string `json:"item"`
		Person string `json:"person"`
		Due    string `json:"due"`
		Note   string `json:"note,omitempty"`
	}
	out := struct {
		Loans []row `json:"loans"`
	}{Loans: []row{}}
	for _, l := range loans {
		out.Loans = append(out.Loans, row{l.ID, l.Item, l.Borrower, l.DueOn.Format(time.DateOnly), l.Note})
	}
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(out)
}

//<step1>
type rowV2 struct {
	ID       string            `json:"id"`
	Item     string            `json:"item"`
	Borrower map[string]string `json:"borrower"`
	LentAt   string            `json:"lent_at"`
	DueAt    string            `json:"due_at"`
	Note     string            `json:"note"`
}

func toV2(l Loan) rowV2 {
	return rowV2{l.ID, l.Item, map[string]string{"name": l.Borrower}, l.LentOn.UTC().Format(time.RFC3339), l.DueOn.UTC().Format(time.RFC3339), l.Note}
}

func (s *server) listV2(w http.ResponseWriter, r *http.Request) {
	loans, err := s.store.All()
	if err != nil {
		http.Error(w, "the loans cannot be read", 500)
		return
	}
	out := struct {
		Loans []rowV2 `json:"loans"`
	}{Loans: []rowV2{}}
	for _, l := range loans {
		out.Loans = append(out.Loans, toV2(l))
	}
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(out)
}

func (s *server) lendV2(w http.ResponseWriter, r *http.Request) {
	var in struct {
		Item     string            `json:"item"`
		Borrower map[string]string `json:"borrower"`
		Days     int               `json:"days"`
	}
	if err := json.NewDecoder(r.Body).Decode(&in); err != nil {
		http.Error(w, `{"error":"the body is not JSON"}`, 400)
		return
	}
	item, who := strings.TrimSpace(in.Item), strings.TrimSpace(in.Borrower["name"])
	if in.Days <= 0 {
		in.Days = 14
	}
	loans, _ := s.store.All()
	for _, l := range loans {
		if strings.EqualFold(l.Item, item) || item == "" || who == "" {
			http.Error(w, `{"error":"the item is already lent or has no name"}`, 409)
			return
		}
	}
	day := s.now().UTC().Truncate(24 * time.Hour)
	l := Loan{ID: strconv.FormatInt(time.Now().UnixNano(), 36), Item: item, Borrower: who, LentOn: day, DueOn: day.AddDate(0, 0, in.Days)}
	if err := s.store.Add(l); err != nil {
		http.Error(w, `{"error":"the loan was not saved"}`, 500)
		return
	}
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(201)
	_ = json.NewEncoder(w).Encode(toV2(l))
}

//</step1>
func main() {
	addr := flag.String("addr", "127.0.0.1:8080", "address to listen on")
	//<step2>
	data := flag.String("data", "", "path of the data file; empty keeps the loans in memory")
	//</step2>
	flag.Parse()
	//<step3>
	if flag.Arg(0) == "remind" {
		n, err := remind(&fileStore{Path: *data}, &outbox{}, time.Now())
		if err != nil {
			fmt.Fprintln(os.Stderr, "remind:", err)
			os.Exit(1)
		}
		fmt.Printf("%d reminders sent\n", n)
		return
	}
	//</step3>
	//<step2>
	var store Store = &memStore{}
	if *data != "" {
		store = &fileStore{Path: *data}
	}
	//</step2>
	//<day1only>
	store := &memStore{}
	//</day1only>
	_ = fmt.Sprint
	_ = os.Stderr
	log.Fatal(http.ListenAndServe(*addr, (&server{store: store, now: time.Now}).routes()))
}

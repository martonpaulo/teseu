// Package v2 is version 2 of the API. The borrower became an object and the due date a full time,
// so a caller of version 1 would break: that is why this is a new version and not a change to version 1.
package v2

import (
	"encoding/json"
	"errors"
	"net/http"
	"time"

	"example.com/lend/core"
)

type borrower struct {
	Name string `json:"name"`
}

type loan struct {
	ID       string   `json:"id"`
	Item     string   `json:"item"`
	Borrower borrower `json:"borrower"`
	LentAt   string   `json:"lent_at"`
	DueAt    string   `json:"due_at"`
	Note     string   `json:"note"`
}

func translate(l core.Loan) loan {
	return loan{ID: l.ID, Item: l.Item, Borrower: borrower{Name: l.Borrower},
		LentAt: l.LentOn.UTC().Format(time.RFC3339), DueAt: l.DueOn.UTC().Format(time.RFC3339), Note: l.Note}
}

// Handler answers GET and POST /v2/loans.
func Handler(svc core.Service, now func() time.Time) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /v2/loans", func(w http.ResponseWriter, r *http.Request) {
		loans, err := svc.List()
		if err != nil {
			http.Error(w, "the loans cannot be read", http.StatusInternalServerError)
			return
		}
		out := struct {
			Loans []loan `json:"loans"`
		}{Loans: []loan{}}
		for _, l := range loans {
			out.Loans = append(out.Loans, translate(l))
		}
		writeJSON(w, http.StatusOK, out)
	})
	mux.HandleFunc("POST /v2/loans", func(w http.ResponseWriter, r *http.Request) {
		// Unknown fields in the request are ignored, as the documents of the API say.
		var in struct {
			Item     string   `json:"item"`
			Borrower borrower `json:"borrower"`
			Days     int      `json:"days"`
		}
		if err := json.NewDecoder(r.Body).Decode(&in); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]string{"error": "the body is not JSON"})
			return
		}
		if in.Days <= 0 {
			in.Days = 14
		}
		l, err := svc.Lend(in.Item, in.Borrower.Name, now(), in.Days)
		switch {
		case errors.Is(err, core.ErrEmpty), errors.Is(err, core.ErrAlreadyOut):
			writeJSON(w, http.StatusConflict, map[string]string{"error": err.Error()})
		case err != nil:
			writeJSON(w, http.StatusInternalServerError, map[string]string{"error": "the loan was not saved"})
		default:
			writeJSON(w, http.StatusCreated, translate(l))
		}
	})
	return mux
}

func writeJSON(w http.ResponseWriter, status int, v any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(v)
}

package main

import (
	"bytes"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"example.com/lend/core"
	"example.com/lend/edges/memstore"
)

var day = time.Date(2026, 3, 2, 0, 0, 0, 0, time.UTC)

func server(t *testing.T) *httptest.Server {
	t.Helper()
	store := memstore.New(core.Loan{ID: "1", Item: "Drill", Borrower: "Sam", LentOn: day, DueOn: day.AddDate(0, 0, 7), Note: "with two bits"})
	n := 1
	svc := core.Service{Store: store, NewID: func() string { n++; return string(rune('0' + n)) }}
	ts := httptest.NewServer(routes(svc, func() time.Time { return day }))
	t.Cleanup(ts.Close)
	return ts
}

// Rule 14.4: a recorded example of each version is a test. It fails when an answer changes.
// Run with UPDATE=1 to record the answers again after a change that the version allows.
// The POST records rule 14.1 for a request: the server ignores a field that it does not know.
func TestRecordedAnswers(t *testing.T) {
	for _, c := range []struct{ name, method, path, body string }{
		{"v1-loans", http.MethodGet, "/v1/loans", ""},
		{"v2-loans", http.MethodGet, "/v2/loans", ""},
		{"v2-post-unknown-field", http.MethodPost, "/v2/loans", `{"item":"Tent","borrower":{"name":"Kim"},"days":3,"color":"green"}`},
	} {
		ts := server(t)
		req, err := http.NewRequest(c.method, ts.URL+c.path, strings.NewReader(c.body))
		if err != nil {
			t.Fatal(err)
		}
		resp, err := http.DefaultClient.Do(req)
		if err != nil {
			t.Fatal(err)
		}
		var body bytes.Buffer
		_, _ = body.ReadFrom(resp.Body)
		resp.Body.Close()
		got := "status: " + resp.Status + "\n"
		for _, h := range []string{"Content-Type", "Deprecation", "Sunset", "Link"} {
			if v := resp.Header.Get(h); v != "" {
				got += h + ": " + v + "\n"
			}
		}
		got += "\n" + body.String()
		path := filepath.Join("testdata", c.name+".txt")
		if os.Getenv("UPDATE") == "1" {
			if err := os.WriteFile(path, []byte(got), 0o644); err != nil {
				t.Fatal(err)
			}
		}
		want, err := os.ReadFile(path)
		if err != nil {
			t.Fatal(err)
		}
		if got != string(want) {
			t.Errorf("%s changed.\n--- recorded\n%s\n--- now\n%s", c.name, want, got)
		}
	}
}

// Rule 14.3: the old version carries its end date, and the new one does not.
func TestOnlyTheOldVersionHasAnEndDate(t *testing.T) {
	ts := server(t)
	r1, _ := http.Get(ts.URL + "/v1/loans")
	r2, _ := http.Get(ts.URL + "/v2/loans")
	r1.Body.Close()
	r2.Body.Close()
	if r1.Header.Get("Sunset") != "Thu, 01 Jul 2027 00:00:00 GMT" || r1.Header.Get("Deprecation") != "@1782864000" {
		t.Fatalf("v1 headers: %v", r1.Header)
	}
	if r2.Header.Get("Sunset") != "" || r2.Header.Get("Deprecation") != "" {
		t.Fatalf("v2 must not carry an end date: %v", r2.Header)
	}
}

// Rule 14.1: a caller written before "note" existed ignores it and keeps working.
// A caller that refuses unknown fields breaks on an addition that the version allows.
func TestAnOldCallerIgnoresANewField(t *testing.T) {
	ts := server(t)
	resp, err := http.Get(ts.URL + "/v1/loans")
	if err != nil {
		t.Fatal(err)
	}
	var body bytes.Buffer
	_, _ = body.ReadFrom(resp.Body)
	resp.Body.Close()
	if !strings.Contains(body.String(), `"note"`) {
		t.Fatal("this test needs the new optional field in the answer")
	}
	type oldLoan struct{ ID, Item, Person, Due string }
	var tolerant struct{ Loans []oldLoan }
	if err := json.Unmarshal(body.Bytes(), &tolerant); err != nil || tolerant.Loans[0].Person != "Sam" {
		t.Fatalf("the tolerant caller broke: %v %+v", err, tolerant)
	}
	strict := json.NewDecoder(bytes.NewReader(body.Bytes()))
	strict.DisallowUnknownFields()
	var s struct {
		Loans []struct {
			ID     string `json:"id"`
			Item   string `json:"item"`
			Person string `json:"person"`
			Due    string `json:"due"`
		} `json:"loans"`
	}
	if err := strict.Decode(&s); err == nil {
		t.Fatal("a strict caller should break on the new field: this is why callers ignore what they do not know")
	}
}

// Both versions read and write the same core: a loan made through v2 shows in v1.
func TestBothVersionsShareTheCore(t *testing.T) {
	ts := server(t)
	resp, err := http.Post(ts.URL+"/v2/loans", "application/json",
		strings.NewReader(`{"item":"Tent","borrower":{"name":"Kim"},"days":3,"color":"green"}`))
	if err != nil {
		t.Fatal(err)
	}
	resp.Body.Close()
	if resp.StatusCode != http.StatusCreated {
		t.Fatalf("status %d, want 201 (an unknown request field is ignored)", resp.StatusCode)
	}
	r1, _ := http.Get(ts.URL + "/v1/loans")
	var b bytes.Buffer
	_, _ = b.ReadFrom(r1.Body)
	r1.Body.Close()
	if !strings.Contains(b.String(), `"person":"Kim"`) {
		t.Fatalf("v1 does not show the loan made through v2: %s", b.String())
	}
}

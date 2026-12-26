package main

import (
	"io"
	"net/http"
	"net/http/httptest"
	//<step1>
	"strings"
	//</step1>
	"testing"
	"time"
)

var day = time.Date(2026, 3, 2, 0, 0, 0, 0, time.UTC)

func newServer(t *testing.T) *httptest.Server {
	s := &memStore{loans: []Loan{{ID: "1", Item: "Drill", Borrower: "Sam", LentOn: day, DueOn: day.AddDate(0, 0, 7), Note: "with two bits"}}}
	ts := httptest.NewServer((&server{store: s, now: func() time.Time { return day }}).routes())
	t.Cleanup(ts.Close)
	return ts
}

func get(t *testing.T, url string) (*http.Response, string) {
	r, err := http.Get(url)
	if err != nil {
		t.Fatal(err)
	}
	b, _ := io.ReadAll(r.Body)
	r.Body.Close()
	return r, string(b)
}

func TestV1(t *testing.T) {
	_, body := get(t, newServer(t).URL+"/v1/loans")
	want := `{"loans":[{"id":"1","item":"Drill","person":"Sam","due":"2026-03-09","note":"with two bits"}]}` + "\n"
	if body != want {
		t.Fatalf("got %s", body)
	}
}

//<step1>
func TestV2AndTheEndOfV1(t *testing.T) {
	ts := newServer(t)
	r1, _ := get(t, ts.URL+"/v1/loans")
	if r1.Header.Get("Sunset") != "Thu, 01 Jul 2027 00:00:00 GMT" {
		t.Fatal("no Sunset on v1")
	}
	_, body := get(t, ts.URL+"/v2/loans")
	want := `{"loans":[{"id":"1","item":"Drill","borrower":{"name":"Sam"},"lent_at":"2026-03-02T00:00:00Z","due_at":"2026-03-09T00:00:00Z","note":"with two bits"}]}` + "\n"
	if body != want {
		t.Fatalf("got %s", body)
	}
	resp, err := http.Post(ts.URL+"/v2/loans", "application/json", strings.NewReader(`{"item":"Tent","borrower":{"name":"Kim"},"days":3}`))
	if err != nil || resp.StatusCode != 201 {
		t.Fatalf("post: %v %v", err, resp)
	}
	resp.Body.Close()
	if _, b := get(t, ts.URL+"/v1/loans"); !strings.Contains(b, `"person":"Kim"`) {
		t.Fatalf("v1 lacks the v2 loan: %s", b)
	}
}

//</step1>

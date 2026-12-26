// Package v1 is version 1 of the API. It translates the core's loans into the shape that version 1 promised.
package v1

import (
	"encoding/json"
	"fmt"
	"net/http"
	"time"

	"example.com/lend/core"
)

// loan is the shape of version 1. Note was added inside version 1: a new optional field breaks no caller.
type loan struct {
	ID     string `json:"id"`
	Item   string `json:"item"`
	Person string `json:"person"`
	Due    string `json:"due"`
	Note   string `json:"note,omitempty"`
}

// Ends says when version 1 was marked old and when it stops answering. The joining file sets them.
type Ends struct {
	Deprecated time.Time
	Sunset     time.Time
}

// Handler answers GET /v1/loans.
func Handler(svc core.Service, ends Ends) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /v1/loans", func(w http.ResponseWriter, r *http.Request) {
		// RFC 9745 and RFC 8594: the caller can read the end date in every answer.
		w.Header().Set("Deprecation", fmt.Sprintf("@%d", ends.Deprecated.Unix()))
		w.Header().Set("Sunset", ends.Sunset.UTC().Format(http.TimeFormat))
		w.Header().Set("Link", `</v2/loans>; rel="successor-version"`)
		loans, err := svc.List()
		if err != nil {
			http.Error(w, "the loans cannot be read", http.StatusInternalServerError)
			return
		}
		out := struct {
			Loans []loan `json:"loans"`
		}{Loans: []loan{}}
		for _, l := range loans {
			out.Loans = append(out.Loans, loan{ID: l.ID, Item: l.Item, Person: l.Borrower, Due: l.DueOn.Format(time.DateOnly), Note: l.Note})
		}
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(out)
	})
	return mux
}

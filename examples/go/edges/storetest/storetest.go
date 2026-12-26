// Package storetest is the contract of core.Store. The stand-in and every real adapter run the same test,
// so the stand-in cannot drift from the real thing.
package storetest

import (
	"testing"
	"time"

	"example.com/lend/core"
)

// Run checks one implementation of core.Store. It needs an empty store.
func Run(t *testing.T, empty func() core.Store) {
	t.Helper()
	s := empty()
	if loans, err := s.Loans(); err != nil || len(loans) != 0 {
		t.Fatalf("an empty store gave %v, %v", loans, err)
	}
	day := time.Date(2026, 3, 2, 0, 0, 0, 0, time.UTC)
	want := core.Loan{ID: "1", Item: "Drill", Borrower: "Sam", LentOn: day, DueOn: day.AddDate(0, 0, 7), Note: "two bits"}
	if err := s.Add(want); err != nil {
		t.Fatal(err)
	}
	got, err := s.Loans()
	if err != nil || len(got) != 1 {
		t.Fatalf("after one add: %v, %v", got, err)
	}
	if g := got[0]; g.ID != want.ID || g.Item != want.Item || g.Borrower != want.Borrower ||
		!g.LentOn.Equal(want.LentOn) || !g.DueOn.Equal(want.DueOn) || g.Note != want.Note {
		t.Fatalf("read back %+v, want %+v", g, want)
	}
}

package main

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"example.com/lend/core"
	"example.com/lend/edges/filestore"
	"example.com/lend/edges/memstore"
)

var day = time.Date(2026, 3, 2, 0, 0, 0, 0, time.UTC)

func twoLoans() []core.Loan {
	return []core.Loan{
		{ID: "1", Item: "Drill", Borrower: "Sam", LentOn: day, DueOn: day.AddDate(0, 0, 7), Note: "two bits"},
		{ID: "2", Item: "Ladder", Borrower: "Ana", LentOn: day, DueOn: day.AddDate(0, 0, 3)},
	}
}

// fileWith writes the loans into a new data file through its own adapter and returns the store.
func fileWith(t *testing.T, loans []core.Loan) filestore.Store {
	t.Helper()
	s := filestore.Store{Path: filepath.Join(t.TempDir(), "lend.json")}
	for _, l := range loans {
		if err := s.Add(l); err != nil {
			t.Fatal(err)
		}
	}
	return s
}

func TestCopyLeavesTheOriginal(t *testing.T) {
	from := fileWith(t, twoLoans())
	before, err := os.ReadFile(from.Path)
	if err != nil {
		t.Fatal(err)
	}
	to := memstore.New()
	n, err := copyLoans(from, to)
	if err != nil || n != 2 {
		t.Fatalf("copied %d, %v; want 2", n, err)
	}
	after, _ := os.ReadFile(from.Path)
	if string(after) != string(before) {
		t.Fatalf("the old file changed:\n%s\nwant\n%s", after, before)
	}
	got, _ := to.Loans()
	if d := differ(got, twoLoans()); d != "" {
		t.Fatal(d)
	}
}

func TestCopyIntoAFile(t *testing.T) {
	to := filestore.Store{Path: filepath.Join(t.TempDir(), "new.json")}
	if n, err := copyLoans(memstore.New(twoLoans()...), to); err != nil || n != 2 {
		t.Fatalf("copied %d, %v; want 2", n, err)
	}
	got, _ := to.Loans()
	if d := differ(got, twoLoans()); d != "" {
		t.Fatal(d)
	}
}

func TestCopyTwiceChangesNothing(t *testing.T) {
	from, to := memstore.New(twoLoans()...), memstore.New()
	if _, err := copyLoans(from, to); err != nil {
		t.Fatal(err)
	}
	n, err := copyLoans(from, to)
	if err != nil || n != 0 {
		t.Fatalf("second run copied %d, %v; want 0 and no error", n, err)
	}
	got, _ := to.Loans()
	if len(got) != 2 {
		t.Fatalf("the new store holds %d loans after two runs, want 2", len(got))
	}
}

func TestCopyRefusesOtherData(t *testing.T) {
	other := core.Loan{ID: "9", Item: "Saw", Borrower: "Lee", LentOn: day, DueOn: day}
	to := memstore.New(other)
	_, err := copyLoans(memstore.New(twoLoans()...), to)
	if err == nil || !strings.Contains(err.Error(), "writes nothing") {
		t.Fatalf("got %v, want a refusal", err)
	}
	if got, _ := to.Loans(); len(got) != 1 {
		t.Fatalf("the new store holds %d loans, want only the one it had", len(got))
	}
}

// losesNotes is a new store that drops the note of every loan it keeps.
type losesNotes struct{ *memstore.Store }

func (s losesNotes) Add(l core.Loan) error { l.Note = ""; return s.Store.Add(l) }

func TestCopyFailsWhenReadBackDiffers(t *testing.T) {
	_, err := copyLoans(memstore.New(twoLoans()...), losesNotes{memstore.New()})
	if err == nil || !strings.Contains(err.Error(), "did not keep") || !strings.Contains(err.Error(), "loan 1") {
		t.Fatalf("got %v, want the loan that was not kept", err)
	}
}

func TestCopyRefusesNewerData(t *testing.T) {
	path := filepath.Join(t.TempDir(), "lend.json")
	if err := os.WriteFile(path, []byte(`{"version": 99, "loans": []}`), 0o600); err != nil {
		t.Fatal(err)
	}
	to := memstore.New()
	_, err := copyLoans(filestore.Store{Path: path}, to)
	if err == nil || !strings.Contains(err.Error(), "writes nothing") {
		t.Fatalf("got %v, want a refusal", err)
	}
	if got, _ := to.Loans(); len(got) != 0 {
		t.Fatalf("the new store holds %d loans, want none", len(got))
	}
}

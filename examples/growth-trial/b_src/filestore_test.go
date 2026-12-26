package main

import (
	"path/filepath"
	"testing"
)

func TestFileStore(t *testing.T) {
	s := &fileStore{Path: filepath.Join(t.TempDir(), "lend.json")}
	if err := s.Add(Loan{ID: "1", Item: "Drill", Borrower: "Sam", DueOn: day}); err != nil {
		t.Fatal(err)
	}
	got, err := s.All()
	if err != nil || len(got) != 1 || !got[0].DueOn.Equal(day) {
		t.Fatalf("%v %v", got, err)
	}
}

package filestore

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"example.com/lend/core"
	"example.com/lend/edges/storetest"
)

func TestContract(t *testing.T) {
	storetest.Run(t, func() core.Store { return Store{Path: filepath.Join(t.TempDir(), "lend.json")} })
}

func TestAddThenReadBack(t *testing.T) {
	s := Store{Path: filepath.Join(t.TempDir(), "lend.json")}
	day := time.Date(2026, 3, 2, 0, 0, 0, 0, time.UTC)
	if err := s.Add(core.Loan{ID: "1", Item: "Drill", Borrower: "Sam", LentOn: day, DueOn: day.AddDate(0, 0, 7)}); err != nil {
		t.Fatal(err)
	}
	got, err := s.Loans()
	if err != nil || len(got) != 1 || got[0].Item != "Drill" || !got[0].DueOn.Equal(day.AddDate(0, 0, 7)) {
		t.Fatalf("got %+v, %v", got, err)
	}
}

func TestNewerDataIsNotWritten(t *testing.T) {
	path := filepath.Join(t.TempDir(), "lend.json")
	newer := `{"version": 2, "loans": []}`
	if err := os.WriteFile(path, []byte(newer), 0o600); err != nil {
		t.Fatal(err)
	}
	err := Store{Path: path}.Add(core.Loan{ID: "1", Item: "Drill", Borrower: "Sam"})
	if err == nil || !strings.Contains(err.Error(), "writes nothing") {
		t.Fatalf("got %v, want a refusal", err)
	}
	if b, _ := os.ReadFile(path); string(b) != newer {
		t.Fatalf("the file changed: %s", b)
	}
}

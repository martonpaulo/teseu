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

// A newer build may add a field inside this version. This build keeps it when it writes the file back.
func TestAddKeepsUnknownFields(t *testing.T) {
	path := filepath.Join(t.TempDir(), "lend.json")
	newer := `{"version": 1, "owner": {"name": "Ana"}, "loans": [
		{"id": "1", "item": "Drill", "borrower": "Sam", "lent_on": "2026-03-02", "due_on": "2026-03-09", "color": "green"}]}`
	if err := os.WriteFile(path, []byte(newer), 0o600); err != nil {
		t.Fatal(err)
	}
	day := time.Date(2026, 3, 2, 0, 0, 0, 0, time.UTC)
	if err := (Store{Path: path}).Add(core.Loan{ID: "2", Item: "Tent", Borrower: "Kim", LentOn: day, DueOn: day}); err != nil {
		t.Fatal(err)
	}
	b, _ := os.ReadFile(path)
	for _, want := range []string{`"owner": {`, `"name": "Ana"`, `"color": "green"`, `"item": "Tent"`} {
		if !strings.Contains(string(b), want) {
			t.Errorf("the file lost %s:\n%s", want, b)
		}
	}
	got, err := Store{Path: path}.Loans()
	if err != nil || len(got) != 2 || got[0].Item != "Drill" || got[1].Item != "Tent" {
		t.Fatalf("got %+v, %v", got, err)
	}
}

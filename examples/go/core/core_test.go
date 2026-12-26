package core

import (
	"errors"
	"os"
	"path/filepath"
	"regexp"
	"testing"
	"time"
)

var monday = time.Date(2026, 3, 2, 15, 4, 0, 0, time.UTC)

func TestNewLoanRefusesAnItemThatIsOut(t *testing.T) {
	first, err := NewLoan(nil, "1", "Drill", "Sam", monday, 7)
	if err != nil {
		t.Fatal(err)
	}
	if got := first.DueOn.Format("2006-01-02"); got != "2026-03-09" {
		t.Fatalf("due on %s, want 2026-03-09", got)
	}
	if _, err := NewLoan([]Loan{first}, "2", "drill", "Kim", monday, 7); !errors.Is(err, ErrAlreadyOut) {
		t.Fatalf("got %v, want ErrAlreadyOut", err)
	}
	if _, err := NewLoan(nil, "3", " ", "Kim", monday, 7); !errors.Is(err, ErrEmpty) {
		t.Fatalf("got %v, want ErrEmpty", err)
	}
}

// Rule 19: the decision takes the time as a value, so the test picks any day it needs.
func TestRemindersOnlyForLateLoansAndOncePerDay(t *testing.T) {
	loans := []Loan{
		{ID: "1", Item: "Drill", Borrower: "Sam", DueOn: monday.AddDate(0, 0, -3).Truncate(24 * time.Hour)},
		{ID: "2", Item: "Tent", Borrower: "Kim", DueOn: monday.AddDate(0, 0, 4).Truncate(24 * time.Hour)},
	}
	got := Reminders(loans, nil, monday)
	if len(got) != 1 || got[0].Item != "Drill" || got[0].DaysLate != 3 {
		t.Fatalf("got %+v, want one reminder for the drill, 3 days late", got)
	}
	again := Reminders(loans, map[string]bool{got[0].Key: true}, monday)
	if len(again) != 0 {
		t.Fatalf("second run on the same day got %+v, want nothing", again)
	}
	if next := Reminders(loans, map[string]bool{got[0].Key: true}, monday.AddDate(0, 0, 1)); len(next) != 1 {
		t.Fatalf("next day got %+v, want one reminder", next)
	}
}

// Rule 14: the core has one shape and does not know that versions of the API exist.
func TestCoreNamesNoVersionOfTheAPI(t *testing.T) {
	files, _ := filepath.Glob("*.go")
	version := regexp.MustCompile(`\bv[0-9]+\b|/v[0-9]+`)
	judged := 0
	for _, f := range files {
		if filepath.Ext(f) != ".go" || regexp.MustCompile(`_test\.go$`).MatchString(f) {
			continue
		}
		b, err := os.ReadFile(f)
		if err != nil {
			t.Fatal(err)
		}
		judged++
		if loc := version.FindIndex(b); loc != nil {
			t.Errorf("%s names a version: %q", f, b[loc[0]:loc[1]])
		}
	}
	if judged == 0 {
		t.Fatal("judged zero files")
	}
}

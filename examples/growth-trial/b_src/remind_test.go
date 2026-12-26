package main

import (
	"testing"
	"time"
)

func TestRemindTwiceSendsOnce(t *testing.T) {
	s := &memStore{loans: []Loan{{ID: "1", Item: "Drill", Borrower: "Sam", DueOn: time.Date(2026, 3, 9, 0, 0, 0, 0, time.UTC)}}}
	box := &outbox{}
	at := time.Date(2026, 3, 12, 6, 0, 0, 0, time.UTC)
	for i := 0; i < 2; i++ {
		if _, err := remind(s, box, at); err != nil {
			t.Fatal(err)
		}
	}
	if len(box.sent) != 1 || box.sent[0] != "Sam: The Drill is 3 days late." {
		t.Fatalf("%q", box.sent)
	}
}

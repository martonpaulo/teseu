package main

import (
	"testing"
	"time"

	"example.com/lend/core"
	"example.com/lend/edges/memstore"
	"example.com/lend/edges/outbox"
)

func TestTwoRunsOnOneDaySendOneMessage(t *testing.T) {
	day := time.Date(2026, 3, 12, 6, 0, 0, 0, time.UTC)
	due := time.Date(2026, 3, 9, 0, 0, 0, 0, time.UTC)
	svc := core.Service{Store: memstore.New(core.Loan{ID: "1", Item: "Drill", Borrower: "Sam", DueOn: due})}
	box := &outbox.Outbox{}
	for run := 1; run <= 2; run++ {
		if _, err := remind(svc, box, day.Add(time.Duration(run)*time.Hour)); err != nil {
			t.Fatal(err)
		}
	}
	if len(box.Sent) != 1 || box.Sent[0] != "Sam: The Drill is 3 days late." {
		t.Fatalf("sent %q, want one message", box.Sent)
	}
}

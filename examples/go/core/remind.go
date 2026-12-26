package core

import (
	"fmt"
	"sort"
	"time"
)

// Reminder is one message to send to a borrower who is late.
type Reminder struct {
	Key      string // the same loan on the same day has the same key, so a second run sends nothing new
	Borrower string
	Item     string
	DaysLate int
}

// Reminders decides who gets a message today. It takes the loans, the keys already sent and the
// time as values, and touches nothing outside. A job that runs twice on one day gets nothing new.
func Reminders(loans []Loan, sent map[string]bool, now time.Time) []Reminder {
	today := now.UTC().Truncate(24 * time.Hour)
	var out []Reminder
	for _, l := range loans {
		late := int(today.Sub(l.DueOn).Hours() / 24)
		if late <= 0 {
			continue
		}
		key := fmt.Sprintf("%s/%s", l.ID, today.Format("2006-01-02"))
		if sent[key] {
			continue
		}
		out = append(out, Reminder{Key: key, Borrower: l.Borrower, Item: l.Item, DaysLate: late})
	}
	sort.Slice(out, func(i, j int) bool { return out[i].Key < out[j].Key })
	return out
}

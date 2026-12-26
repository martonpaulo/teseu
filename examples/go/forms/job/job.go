package main

import (
	"fmt"
	"time"

	"example.com/lend/core"
)

// Mailer is what the job needs from a mail service.
type Mailer interface {
	Keys() map[string]bool
	Send(key, to, text string)
}

// remind sends today's reminders. It can run twice with the same result (rule 5):
// the core skips the keys already sent, and the mailer ignores a key it has seen.
func remind(svc core.Service, mail Mailer, now time.Time) (int, error) {
	loans, err := svc.List()
	if err != nil {
		return 0, err
	}
	todo := core.Reminders(loans, mail.Keys(), now)
	for _, r := range todo {
		mail.Send(r.Key, r.Borrower, fmt.Sprintf("The %s is %d days late.", r.Item, r.DaysLate))
	}
	return len(todo), nil
}

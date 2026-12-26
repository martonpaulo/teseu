package main

import (
	"fmt"
	"time"
)

type outbox struct {
	keys map[string]bool
	sent []string
}

func (o *outbox) send(key, to, text string) {
	if o.keys == nil {
		o.keys = map[string]bool{}
	}
	if !o.keys[key] {
		o.keys[key] = true
		o.sent = append(o.sent, to+": "+text)
	}
}

func remind(store Store, box *outbox, now time.Time) (int, error) {
	loans, err := store.All()
	if err != nil {
		return 0, err
	}
	today, n := now.UTC().Truncate(24*time.Hour), 0
	for _, l := range loans {
		late := int(today.Sub(l.DueOn).Hours() / 24)
		key := l.ID + "/" + today.Format(time.DateOnly)
		if late > 0 && !box.keys[key] {
			box.send(key, l.Borrower, fmt.Sprintf("The %s is %d days late.", l.Item, late))
			n++
		}
	}
	return n, nil
}

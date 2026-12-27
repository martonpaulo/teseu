package main

import (
	"fmt"

	"example.com/lend/core"
)

// copyLoans moves every loan from one storage engine to another (rule 10). It speaks only the core's
// words, so it names no field of either format, and it changes neither adapter nor the core.
// Before it says yes it proves four things: it wrote every loan, it read them back through the new
// adapter, they equal what the old one gave, and the old one still gives the same. It never changes
// the old engine: a person puts it aside after the joining file uses the new one.
// It can run twice with the same result (rule 5): a destination that already holds the same loans is
// left as it is, and one that holds other loans is refused.
func copyLoans(from, to core.Store) (int, error) {
	src, err := from.Loans()
	if err != nil {
		return 0, fmt.Errorf("reading the old store: %w", err)
	}
	dst, err := to.Loans()
	if err != nil {
		return 0, fmt.Errorf("reading the new store: %w", err)
	}
	if len(dst) > 0 {
		if differ(dst, src) == "" {
			return 0, nil
		}
		return 0, fmt.Errorf("the new store holds other loans: it writes nothing")
	}
	for _, l := range src {
		if err := to.Add(l); err != nil {
			return 0, fmt.Errorf("writing loan %s: %w", l.ID, err)
		}
	}
	back, err := to.Loans()
	if err != nil {
		return 0, fmt.Errorf("reading the new store back: %w", err)
	}
	if d := differ(back, src); d != "" {
		return 0, fmt.Errorf("the new store did not keep the loans: %s", d)
	}
	again, err := from.Loans()
	if err != nil {
		return 0, fmt.Errorf("reading the old store again: %w", err)
	}
	if d := differ(again, src); d != "" {
		return 0, fmt.Errorf("the old store changed during the copy: %s", d)
	}
	return len(src), nil
}

// differ says how two lists of loans differ, or returns "" when they hold the same loans in the same order.
func differ(got, want []core.Loan) string {
	if len(got) != len(want) {
		return fmt.Sprintf("%d loans, want %d", len(got), len(want))
	}
	for i, w := range want {
		g := got[i]
		if g.ID != w.ID || g.Item != w.Item || g.Borrower != w.Borrower || g.Note != w.Note ||
			!g.LentOn.Equal(w.LentOn) || !g.DueOn.Equal(w.DueOn) {
			return fmt.Sprintf("loan %s reads %+v, want %+v", w.ID, g, w)
		}
	}
	return ""
}

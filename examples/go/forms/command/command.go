package main

import (
	"encoding/json"
	"fmt"
	"io"
	"strconv"
	"time"

	"example.com/lend/core"
)

// usage is the text that people read. The JSON output is for programs: its "format" is a promise (rule 14).
const usage = `usage:
  lend list [--json]
  lend add ITEM BORROWER [DAYS]`

func run(args []string, out, errOut io.Writer, svc core.Service, now time.Time) int {
	if len(args) == 0 {
		fmt.Fprintln(errOut, usage)
		return 2
	}
	switch args[0] {
	case "list":
		loans, err := svc.List()
		if err != nil {
			fmt.Fprintln(errOut, "lend:", err)
			return 1
		}
		if len(args) > 1 && args[1] == "--json" {
			type row struct {
				Item     string `json:"item"`
				Borrower string `json:"borrower"`
				Due      string `json:"due"`
			}
			doc := struct {
				Format int   `json:"format"`
				Loans  []row `json:"loans"`
			}{Format: 1, Loans: []row{}}
			for _, l := range loans {
				doc.Loans = append(doc.Loans, row{l.Item, l.Borrower, l.DueOn.Format(time.DateOnly)})
			}
			_ = json.NewEncoder(out).Encode(doc)
			return 0
		}
		for _, l := range loans {
			fmt.Fprintf(out, "%s, lent to %s, due %s\n", l.Item, l.Borrower, l.DueOn.Format("2 Jan 2006"))
		}
		return 0
	case "add":
		if len(args) < 3 {
			fmt.Fprintln(errOut, usage)
			return 2
		}
		days := 14
		if len(args) > 3 {
			d, err := strconv.Atoi(args[3])
			if err != nil || d <= 0 {
				fmt.Fprintln(errOut, "lend: DAYS is a whole number above zero")
				return 2
			}
			days = d
		}
		l, err := svc.Lend(args[1], args[2], now, days)
		if err != nil {
			fmt.Fprintln(errOut, "lend:", err)
			return 1
		}
		fmt.Fprintf(out, "%s is lent to %s until %s\n", l.Item, l.Borrower, l.DueOn.Format("2 Jan 2006"))
		return 0
	}
	fmt.Fprintln(errOut, usage)
	return 2
}

// Command job sends the reminders of the day. A scheduler starts it. This is the one file that picks the adapters.
package main

import (
	"flag"
	"fmt"
	"os"
	"time"

	"example.com/lend/core"
	"example.com/lend/edges/filestore"
	"example.com/lend/edges/outbox"
)

func main() {
	data := flag.String("data", "lend.json", "path of the data file")
	flag.Parse()
	box := &outbox.Outbox{}
	n, err := remind(core.Service{Store: filestore.Store{Path: *data}}, box, time.Now())
	if err != nil {
		fmt.Fprintln(os.Stderr, "job:", err)
		os.Exit(1)
	}
	fmt.Printf("%d reminders sent\n", n)
}

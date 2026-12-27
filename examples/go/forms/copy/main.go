// Command copy moves the loans from one data file to another, once. This is the one file that picks the adapters.
// A second engine adds its adapter here, and the copy itself does not change.
package main

import (
	"flag"
	"fmt"
	"os"

	"example.com/lend/edges/filestore"
)

func main() {
	from := flag.String("from", "lend.json", "path of the data file to copy")
	to := flag.String("to", "", "path of the new data file")
	flag.Parse()
	if *to == "" {
		fmt.Fprintln(os.Stderr, "copy: -to is needed")
		os.Exit(2)
	}
	n, err := copyLoans(filestore.Store{Path: *from}, filestore.Store{Path: *to})
	if err != nil {
		fmt.Fprintln(os.Stderr, "copy:", err)
		os.Exit(1)
	}
	fmt.Printf("%d loans copied, read back and compared; %s is unchanged\n", n, *from)
}

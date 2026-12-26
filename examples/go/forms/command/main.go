// Command lend is the command-line form of Lend. This is the one file that picks the adapters (rule 4).
package main

import (
	"flag"
	"os"
	"strconv"
	"time"

	"example.com/lend/core"
	"example.com/lend/edges/filestore"
)

func main() {
	data := flag.String("data", "lend.json", "path of the data file")
	flag.Parse()
	svc := core.Service{Store: filestore.Store{Path: *data}, NewID: func() string { return strconv.FormatInt(time.Now().UnixNano(), 36) }}
	os.Exit(run(flag.Args(), os.Stdout, os.Stderr, svc, time.Now()))
}

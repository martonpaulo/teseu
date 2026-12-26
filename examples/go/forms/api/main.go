// Command api serves the Lend API. This is the one file that picks the adapters (rule 4).
package main

import (
	"flag"
	"log"
	"net/http"
	"strconv"
	"time"

	"example.com/lend/core"
	"example.com/lend/edges/filestore"
	"example.com/lend/edges/memstore"
)

func main() {
	addr := flag.String("addr", "127.0.0.1:8080", "address to listen on")
	data := flag.String("data", "", "path of the data file; empty keeps the loans in memory")
	flag.Parse()

	var store core.Store = memstore.New()
	if *data != "" {
		store = filestore.Store{Path: *data}
	}
	svc := core.Service{Store: store, NewID: func() string { return strconv.FormatInt(time.Now().UnixNano(), 36) }}

	log.Printf("listening on %s", *addr)
	log.Fatal(http.ListenAndServe(*addr, routes(svc, time.Now)))
}

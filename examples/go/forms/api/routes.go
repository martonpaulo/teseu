package main

import (
	"net/http"
	"time"

	"example.com/lend/core"
	v1 "example.com/lend/forms/api/v1"
	v2 "example.com/lend/forms/api/v2"
)

// The end of version 1 is written when version 2 opens (rule 14).
var v1Ends = v1.Ends{
	Deprecated: time.Date(2026, 7, 1, 0, 0, 0, 0, time.UTC),
	Sunset:     time.Date(2027, 7, 1, 0, 0, 0, 0, time.UTC),
}

// routes gives each version its own prefix. Both versions call the same core.
func routes(svc core.Service, now func() time.Time) http.Handler {
	mux := http.NewServeMux()
	mux.Handle("/v1/", v1.Handler(svc, v1Ends))
	mux.Handle("/v2/", v2.Handler(svc, now))
	return mux
}

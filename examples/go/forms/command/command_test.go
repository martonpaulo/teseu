package main

import (
	"bytes"
	"testing"
	"time"

	"example.com/lend/core"
	"example.com/lend/edges/memstore"
)

func TestAddThenListForPrograms(t *testing.T) {
	svc := core.Service{Store: memstore.New(), NewID: func() string { return "1" }}
	day := time.Date(2026, 3, 2, 9, 0, 0, 0, time.UTC)
	var out, errOut bytes.Buffer
	if code := run([]string{"add", "Drill", "Sam", "7"}, &out, &errOut, svc, day); code != 0 {
		t.Fatalf("add: %d %s", code, errOut.String())
	}
	out.Reset()
	if code := run([]string{"list", "--json"}, &out, &errOut, svc, day); code != 0 {
		t.Fatal(errOut.String())
	}
	want := `{"format":1,"loans":[{"item":"Drill","borrower":"Sam","due":"2026-03-09"}]}` + "\n"
	if out.String() != want {
		t.Fatalf("got %q\nwant %q", out.String(), want)
	}
	if code := run([]string{"add", "drill", "Kim"}, &out, &errOut, svc, day); code != 1 {
		t.Fatalf("a second loan of the same item: exit %d, want 1", code)
	}
}

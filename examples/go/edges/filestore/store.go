// Package filestore keeps loans in one JSON file. It is the only file that knows the file's format.
package filestore

import (
	"bytes"
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"sort"
	"time"

	"example.com/lend/core"
)

// Version is the version of the stored data. Code that meets a newer one writes nothing.
const Version = 1

// file is the stored file. It keeps the fields that this build does not know, at the top and in each
// loan, and writes them back as they were: a newer build may have added them inside this version (rule 14).
type file struct {
	Version int
	Loans   []json.RawMessage
	Rest    map[string]json.RawMessage
}

// loan is the stored shape. It is translated to core.Loan in both directions.
type loan struct {
	ID       string `json:"id"`
	Item     string `json:"item"`
	Borrower string `json:"borrower"`
	LentOn   string `json:"lent_on"`
	DueOn    string `json:"due_on"`
	Note     string `json:"note,omitempty"`
}

// Store implements core.Store.
type Store struct{ Path string }

func (s Store) read() (file, error) {
	b, err := os.ReadFile(s.Path)
	if errors.Is(err, os.ErrNotExist) {
		return file{Version: Version}, nil
	}
	if err != nil {
		return file{}, err
	}
	var all map[string]json.RawMessage
	if err := json.Unmarshal(b, &all); err != nil {
		return file{}, err
	}
	f := file{Rest: all}
	if raw, ok := all["version"]; ok {
		if err := json.Unmarshal(raw, &f.Version); err != nil {
			return file{}, err
		}
	}
	if raw, ok := all["loans"]; ok {
		if err := json.Unmarshal(raw, &f.Loans); err != nil {
			return file{}, err
		}
	}
	delete(all, "version")
	delete(all, "loans")
	if f.Version > Version {
		return file{}, fmt.Errorf("%s has data version %d, and this build knows %d: it writes nothing", s.Path, f.Version, Version)
	}
	return f, nil
}

// encode writes the version first, then the fields this build does not know, then the loans.
// Each value is compacted first, so the same file always gives the same bytes.
func (f file) encode() ([]byte, error) {
	var buf bytes.Buffer
	fmt.Fprintf(&buf, `{"version":%d`, f.Version)
	keys := make([]string, 0, len(f.Rest))
	for k := range f.Rest {
		keys = append(keys, k)
	}
	sort.Strings(keys)
	for _, k := range keys {
		name, _ := json.Marshal(k)
		buf.WriteString("," + string(name) + ":")
		if err := json.Compact(&buf, f.Rest[k]); err != nil {
			return nil, err
		}
	}
	buf.WriteString(`,"loans":[`)
	for i, raw := range f.Loans {
		if i > 0 {
			buf.WriteByte(',')
		}
		if err := json.Compact(&buf, raw); err != nil {
			return nil, err
		}
	}
	buf.WriteString("]}")
	var out bytes.Buffer
	if err := json.Indent(&out, buf.Bytes(), "", "  "); err != nil {
		return nil, err
	}
	return out.Bytes(), nil
}

// Loans reads every loan.
func (s Store) Loans() ([]core.Loan, error) {
	f, err := s.read()
	if err != nil {
		return nil, err
	}
	out := make([]core.Loan, 0, len(f.Loans))
	for _, raw := range f.Loans {
		var l loan
		if err := json.Unmarshal(raw, &l); err != nil {
			return nil, err
		}
		lent, _ := time.Parse(time.DateOnly, l.LentOn)
		due, _ := time.Parse(time.DateOnly, l.DueOn)
		out = append(out, core.Loan{ID: l.ID, Item: l.Item, Borrower: l.Borrower, LentOn: lent, DueOn: due, Note: l.Note})
	}
	return out, nil
}

// Add writes one more loan, then reads the file back and compares, before it says yes.
func (s Store) Add(l core.Loan) error {
	f, err := s.read()
	if err != nil {
		return err
	}
	row, err := json.Marshal(loan{ID: l.ID, Item: l.Item, Borrower: l.Borrower,
		LentOn: l.LentOn.Format(time.DateOnly), DueOn: l.DueOn.Format(time.DateOnly), Note: l.Note})
	if err != nil {
		return err
	}
	f.Loans = append(f.Loans, row)
	b, err := f.encode()
	if err != nil {
		return err
	}
	tmp := s.Path + ".tmp"
	if err := os.WriteFile(tmp, b, 0o600); err != nil {
		return err
	}
	if err := os.Rename(tmp, s.Path); err != nil {
		return err
	}
	back, err := s.read()
	if err != nil {
		return err
	}
	again, err := back.encode()
	if err != nil {
		return err
	}
	if !bytes.Equal(again, b) {
		return fmt.Errorf("%s did not keep what was written", s.Path)
	}
	return nil
}

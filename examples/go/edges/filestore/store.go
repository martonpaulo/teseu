// Package filestore keeps loans in one JSON file. It is the only file that knows the file's format.
package filestore

import (
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"reflect"
	"time"

	"example.com/lend/core"
)

// Version is the version of the stored data. Code that meets a newer one writes nothing.
const Version = 1

type file struct {
	Version int    `json:"version"`
	Loans   []loan `json:"loans"`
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
	var f file
	if err := json.Unmarshal(b, &f); err != nil {
		return file{}, err
	}
	if f.Version > Version {
		return file{}, fmt.Errorf("%s has data version %d, and this build knows %d: it writes nothing", s.Path, f.Version, Version)
	}
	return f, nil
}

// Loans reads every loan.
func (s Store) Loans() ([]core.Loan, error) {
	f, err := s.read()
	if err != nil {
		return nil, err
	}
	out := make([]core.Loan, 0, len(f.Loans))
	for _, l := range f.Loans {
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
	f.Loans = append(f.Loans, loan{ID: l.ID, Item: l.Item, Borrower: l.Borrower,
		LentOn: l.LentOn.Format(time.DateOnly), DueOn: l.DueOn.Format(time.DateOnly), Note: l.Note})
	b, err := json.MarshalIndent(f, "", "  ")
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
	if !reflect.DeepEqual(back, f) {
		return fmt.Errorf("%s did not keep what was written", s.Path)
	}
	return nil
}

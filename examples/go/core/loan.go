// Package core holds the rules of Lend, a made-up product that records what you lend.
// It names no screen, no network, no store and no version of the API.
package core

import (
	"errors"
	"strings"
	"time"
)

// Loan is one item lent to one borrower.
type Loan struct {
	ID       string
	Item     string
	Borrower string
	LentOn   time.Time
	DueOn    time.Time
	Note     string
}

// ErrAlreadyOut means the item is lent and not returned.
var ErrAlreadyOut = errors.New("the item is already lent")

// ErrEmpty means an item or a borrower has no name.
var ErrEmpty = errors.New("the item and the borrower need a name")

// Store is what the core needs from storage. An adapter in edges implements it.
type Store interface {
	Loans() ([]Loan, error)
	Add(Loan) error
}

// Service is the list of use cases. Each form calls it and nothing else of the core.
type Service struct {
	Store Store
	NewID func() string
}

// List returns every loan.
func (s Service) List() ([]Loan, error) { return s.Store.Loans() }

// Lend records a new loan. The time comes in as a value.
func (s Service) Lend(item, borrower string, now time.Time, days int) (Loan, error) {
	existing, err := s.Store.Loans()
	if err != nil {
		return Loan{}, err
	}
	loan, err := NewLoan(existing, s.NewID(), item, borrower, now, days)
	if err != nil {
		return Loan{}, err
	}
	return loan, s.Store.Add(loan)
}

// NewLoan is the decision: it takes the facts and the time, and returns the loan or the reason why not.
func NewLoan(existing []Loan, id, item, borrower string, now time.Time, days int) (Loan, error) {
	item, borrower = strings.TrimSpace(item), strings.TrimSpace(borrower)
	if item == "" || borrower == "" {
		return Loan{}, ErrEmpty
	}
	for _, l := range existing {
		if strings.EqualFold(l.Item, item) {
			return Loan{}, ErrAlreadyOut
		}
	}
	day := now.UTC().Truncate(24 * time.Hour)
	return Loan{ID: id, Item: item, Borrower: borrower, LentOn: day, DueOn: day.AddDate(0, 0, days)}, nil
}

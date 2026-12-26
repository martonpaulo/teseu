// Package memstore keeps loans in memory. It is the stand-in store for tests and for day one.
package memstore

import (
	"sync"

	"example.com/lend/core"
)

// Store implements core.Store.
type Store struct {
	mu    sync.Mutex
	loans []core.Loan
}

// New returns a store that holds the given loans.
func New(loans ...core.Loan) *Store { return &Store{loans: loans} }

// Loans returns a copy, so a caller cannot change the store by accident.
func (s *Store) Loans() ([]core.Loan, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	return append([]core.Loan(nil), s.loans...), nil
}

// Add appends one loan.
func (s *Store) Add(l core.Loan) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.loans = append(s.loans, l)
	return nil
}

package main

import (
	"encoding/json"
	"errors"
	"os"
)

// fileStore keeps the loans in one JSON file.
type fileStore struct{ Path string }

func (s *fileStore) All() ([]Loan, error) {
	b, err := os.ReadFile(s.Path)
	if errors.Is(err, os.ErrNotExist) {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	var loans []Loan
	return loans, json.Unmarshal(b, &loans)
}

func (s *fileStore) Add(l Loan) error {
	loans, err := s.All()
	if err != nil {
		return err
	}
	b, err := json.Marshal(append(loans, l))
	if err != nil {
		return err
	}
	return os.WriteFile(s.Path, b, 0o600)
}

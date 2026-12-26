package memstore

import (
	"testing"

	"example.com/lend/core"
	"example.com/lend/edges/storetest"
)

func TestContract(t *testing.T) { storetest.Run(t, func() core.Store { return New() }) }

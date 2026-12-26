// Package outbox is the stand-in for a mail service. A real one would be another adapter with the same methods.
package outbox

import "sync"

// Outbox records each message by its key and sends a key once.
type Outbox struct {
	mu   sync.Mutex
	Sent []string
	keys map[string]bool
}

// Keys returns the keys already sent.
func (o *Outbox) Keys() map[string]bool {
	o.mu.Lock()
	defer o.mu.Unlock()
	out := map[string]bool{}
	for k := range o.keys {
		out[k] = true
	}
	return out
}

// Send records one message. A key that was sent before is ignored, so a retry is safe.
func (o *Outbox) Send(key, to, text string) {
	o.mu.Lock()
	defer o.mu.Unlock()
	if o.keys == nil {
		o.keys = map[string]bool{}
	}
	if o.keys[key] {
		return
	}
	o.keys[key] = true
	o.Sent = append(o.Sent, to+": "+text)
}

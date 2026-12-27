// Package reply is code that both versions of the API share. It decides no shape of an answer: each
// version's folder does that. A change here changes every version at once, so the recorded answers of
// every version are its test (rule 14). A version folder never imports another version folder.
package reply

import (
	"encoding/json"
	"net/http"
)

// JSON writes v as the body of the answer, with its status.
func JSON(w http.ResponseWriter, status int, v any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(v)
}

#!/usr/bin/env bash
# Alpha, beta and stable on a scratch Go module proxy. Each step prints what a consumer gets.
#   bash examples/channels/trial.sh EMPTY_FOLDER
# It needs Go and Python, and it uses no network: the proxy and the module cache are inside the folder.
set -u
scripts=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$1" && cd "$1" || exit 2
here=$(pwd)
mkdir -p proxy src app modcache
printf 'module example.com/tally\n\ngo 1.22\n' > src/go.mod
printf 'module example.com/app\n\ngo 1.22\n' > app/go.mod
printf 'package main\n\nimport (\n\t"fmt"\n\n\t"example.com/tally"\n)\n\nfunc main() { fmt.Println(tally.Channel) }\n' > app/main.go
export GOPROXY=file://$here/proxy GOMODCACHE=$here/modcache GONOSUMDB=example.com GOFLAGS=-modcacherw GOTOOLCHAIN=local
pub() { printf 'package tally\n\n// Channel says which build this is.\nconst Channel = "%s"\n' "$2" > src/tally.go; python3 "$scripts/publish.py" proxy src example.com/tally "$1"; }
get() { (cd app && go get "example.com/tally@$1" 2>&1 | sed 's/^/  go get: /'; printf '  go.mod requires: '; grep tally go.mod | tr -d '\t'; printf '  runs: '; go run . 2>&1); }

echo "== 1. alpha only"; pub v1.0.0-alpha.1 alpha; get latest
echo "== 2. beta published"; pub v1.0.0-beta.1 beta; get latest
echo "== 3. stable published"; pub v1.0.0 stable; get latest
echo "== 4. the next beta: latest stays on stable"; pub v1.1.0-beta.1 beta-next; get latest
echo "  versions: $(cd app && go list -m -versions example.com/tally)"
echo "== 5. a person joins the beta by naming it"; get v1.1.0-beta.1
echo "== 6. the person leaves the beta for stable"; get v1.0.0
echo "== 7. a published version is changed in place"
pub v1.0.0 changed-stable >/dev/null; rm -rf modcache/cache/download/example.com/tally/@v/v1.0.0.*  modcache/example.com/tally@v1.0.0
(cd app && go mod download example.com/tally@v1.0.0 2>&1 | sed 's/^/  /'; go run . 2>&1 | sed 's/^/  /')
pub v1.0.0 stable >/dev/null
echo "== 8. close the beta: v1.1.0 retracts v1.1.0-beta.1"
printf 'module example.com/tally\n\ngo 1.22\n\nretract v1.1.0-beta.1 // the beta is closed: use v1.1.0\n' > src/go.mod
pub v1.1.0 stable-next; get latest
echo "  versions: $(cd app && go list -m -versions example.com/tally)"
echo "  with retracted: $(cd app && go list -m -retracted -versions example.com/tally)"
echo "  get the closed beta: $(cd app && go get example.com/tally@v1.1.0-beta.1 2>&1 | tr '\n' ' ')"

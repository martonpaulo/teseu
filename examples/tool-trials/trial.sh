#!/usr/bin/env bash
# Three existing tools tried on a copy of the examples, before any checker is written:
# ast-grep for calls that the core may not make, depguard for the core's list of imports,
# and pytest-testmon to run only the tests that a change touches.
#   bash examples/tool-trials/trial.sh EMPTY_FOLDER
# It needs podman. Each tool runs in a throwaway container, at a pinned version.
set -u
here=$(cd "$(dirname "$0")" && pwd)
examples=$(dirname "$here")
mkdir -p "$1" && cd "$1" || exit 2
work=$(pwd)
py=docker.io/library/python:3-slim
lint=docker.io/golangci/golangci-lint:v2.1.6
run_py() { podman run --rm -v "$work:/w:Z" -w "/w/$1" "$py" sh -c "pip install -q --root-user-action=ignore $2 >/dev/null 2>&1; $3" 2>&1; }
run_lint() { podman run --rm -v "$work:/w:Z" -w "/w/$1/go" -e GOFLAGS=-buildvcs=false "$lint" sh -c 'golangci-lint run -c ../tool-trials/golangci.yml ./... ; echo "exit $?"' 2>&1; }
sg="ast-grep scan -c tool-trials/sgconfig.yml --inspect summary . > /tmp/out 2>&1; e=\$?; grep -E '^ +┌|scannedFileCount' /tmp/out; echo \"exit \$e\""

cp -r "$examples" clean
cp -r "$examples" planted
printf 'package core\n\nimport "time"\n\n// Today is a planted break: the core reads the clock.\nfunc Today() time.Time { return time.Now() }\n' > planted/go/core/clock.go
printf 'package core\n\nimport clock "time"\n\n// Later is a planted break that renames the package.\nfunc Later() clock.Time { return clock.Now() }\n' > planted/go/core/alias.go
printf 'package core\n\nimport "net/http"\n\n// Fetch is a planted break: the core reaches the network.\nfunc Fetch(u string) (*http.Response, error) { return http.Get(u) }\n' > planted/go/core/net.go
printf 'export const today = () => Date.now();\n' > planted/js/core/planted.js
printf '@_silgen_name("getpid")\nfunc planted() -> Int32\n' > planted/swift/Sources/LendCore/Planted.swift
cp -r planted moved
mv moved/go/core moved/go/domain

echo "== ast-grep: the examples as they are"; run_py clean ast-grep-cli==0.39.5 "$sg"
echo "== ast-grep: four planted breaks (Go clock, Go clock through an alias, JS clock, Swift C call)"; run_py planted ast-grep-cli==0.39.5 "$sg"
echo "== ast-grep: the same, with the Go core renamed to domain/"; run_py moved ast-grep-cli==0.39.5 "$sg"
echo "== depguard: the examples as they are"; run_lint clean | tail -3
echo "== depguard: a planted import of net/http"; run_lint planted | tail -6
echo "== depguard: the same, with the Go core renamed to domain/"; run_lint moved | tail -3
echo "== depguard: the same files, with the glob **/core/**/*.go"
sed 's#"\*\*/core/\*\.go"#"**/core/**/*.go"#' planted/tool-trials/golangci.yml > planted/tool-trials/golangci.yml.new && mv planted/tool-trials/golangci.yml.new planted/tool-trials/golangci.yml
run_lint planted | tail -3
t='python3 -m pytest -q -o cache_dir=/tmp/pc --testmon 2>&1 | tail -1'
echo "== pytest-testmon on python/, one step after another"
run_py clean/python "pytest==8.4.2 pytest-testmon==2.1.3" "
echo '-- first run:'; $t
echo '-- no change:'; $t
echo '-- one line of the store adapter:'; sed -i 's/indent=2/indent=4/' edges/json_store.py; $t
echo '-- one line of the core:'; sed -i 's/loan.due < today\\]/today > loan.due]/' core/loans.py; $t
echo '-- a sample of stored data made unreadable:'; echo '{' > samples/json/v1.json; $t
echo '-- the same, all tests:'; python3 -m pytest -q -o cache_dir=/tmp/pc 2>&1 | tail -1"

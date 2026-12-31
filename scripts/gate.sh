#!/usr/bin/env bash
# The repository's gate, the same here and in Validate: each example's tests, the checker's tests, and the checker
# on itself and on each example that has a base file. The site is checked page by page, with its version.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root/examples/go" && go test ./... && go run ./tool/checkcore core
cd "$root/examples/python" && python3 -m unittest discover -s tests -t .
cd "$root/examples/js" && node --test tests/*.test.js
"$root/scripts/validate-site.sh"
python3 "$root/scripts/test_site_version.py"
python3 "$root/scripts/site_version.py"
export PYTHONPATH="$root/checker/src"
cd "$root/checker" && python3 -m unittest discover -s tests -t .
for project in checker examples/go examples/js examples/living examples/python; do
  echo "== $project"
  cd "$root/$project"
  python3 -m teseu prove
  python3 -m teseu check
done

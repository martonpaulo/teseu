# Examples

Small code that runs, one example for each rule of [the rules page](../docs/rules.md). All four examples are parts of one made-up product, Lend, which records what you lend and to whom. Each one uses only what its language gives, with no package to install.

| Folder | Language | What it shows | How to run its tests |
| :--- | :--- | :--- | :--- |
| [`go/`](go/) | Go | A server with two versions of its API, a command, a scheduled job and a copy between two stores | `go test ./...` |
| [`python/`](python/) | Python | Stored data with versions, names, frozen values and small checks | `python3 -m unittest discover -s tests -t .` |
| [`js/`](js/) | JavaScript | A web client, channels, a probe and a check of the public names | `node --test tests/*.test.js` |
| [`swift/`](swift/) | Swift | The first client, with each place as its own build unit | `swift test` |
| [`living/`](living/) | Python | Sprout, a second made-up product with a core, two forms, an outside service and a store, grown one step per commit | `python3 -m unittest discover -s tests -t .` |
| [`cases/`](cases/) | JSON | One table of cases that the web and the Swift tests both read | |
| [`growth-trial/`](growth-trial/) | Python and Go | The Go server grown by three steps in two layouts | See [its page](growth-trial/README.md) |
| [`channels/`](channels/) | Shell and Python | Alpha, beta and stable on a scratch Go module proxy | `bash channels/trial.sh EMPTY_FOLDER` |
| [`channels/registries.sh`](channels/registries.sh) | Shell, with podman | Alpha, beta and stable on two scratch registries, for npm and for pip | `bash channels/registries.sh` |
| [`ci/`](ci/) | YAML | The checker in a build on GitLab | |
| [`tool-trials/`](tool-trials/) | Shell, with podman | ast-grep, depguard and pytest-testmon tried on these examples, with planted breaks | `bash tool-trials/trial.sh EMPTY_FOLDER` |

These files are made to be copied. They are under [MIT-0](LICENSE): copy them with no notice.

## One example for each rule

| Rule | Example |
| :--- | :--- |
| [1. Three places](../docs/rules.md#1-three-places) | The folders of [`go/`](go/): `core/`, `edges/`, `forms/` and `tool/` |
| [2. A list of what the core may use](../docs/rules.md#2-a-list-of-what-the-core-may-use) | [`go/tool/checkcore/main.go`](go/tool/checkcore/main.go) and its list, [`allowed.txt`](go/tool/checkcore/allowed.txt), and the calls refused in [`tool-trials/rules/`](tool-trials/rules/) |
| [3. One adapter for each outside thing](../docs/rules.md#3-one-adapter-for-each-outside-thing-you-use) | [`python/edges/json_store.py`](python/edges/json_store.py) |
| [4. One place joins the parts](../docs/rules.md#4-one-place-joins-the-parts) | [`go/forms/api/main.go`](go/forms/api/main.go) |
| [5. The form is a part](../docs/rules.md#5-the-form-is-a-part) | Three forms on one core: [`go/forms/`](go/forms/), with a job that can run twice in [`job_test.go`](go/forms/job/job_test.go) |
| [6. A rule lives where every client reaches it](../docs/rules.md#6-a-rule-lives-where-every-client-reaches-it) | [`cases/can-extend.json`](cases/can-extend.json), read by [`js/tests/extend.test.js`](js/tests/extend.test.js) and [`ExtendTests.swift`](swift/Tests/LendCoreTests/ExtendTests.swift) |
| [7. Growth adds and does not move](../docs/rules.md#7-growth-adds-and-does-not-move) | [`python/tool/growth_check.py`](python/tool/growth_check.py) |
| [8. The name is data](../docs/rules.md#8-the-name-is-data) | [`python/core/product.py`](python/core/product.py), tested in [`test_names.py`](python/tests/test_names.py) |
| [9. Frozen values are written down](../docs/rules.md#9-frozen-values-are-written-down) | [`python/RECORD.md`](python/RECORD.md) and [`python/tool/frozen_check.py`](python/tool/frozen_check.py), with a rename drill in [`python/tool/drill.py`](python/tool/drill.py) |
| [10. Stored data has one owner and one version](../docs/rules.md#10-stored-data-has-one-owner-and-one-version) | [`python/edges/json_steps.py`](python/edges/json_steps.py) and [`python/samples/json/`](python/samples/json/), and a copy between two stores in [`go/forms/copy/`](go/forms/copy/) |
| [11. Choices are recorded](../docs/rules.md#11-choices-are-recorded-not-assumed) | [`go/RECORD.md`](go/RECORD.md), and the time and the language passed as values in [`js/forms/web/view.js`](js/forms/web/view.js) |
| [12. A version number says what it promises](../docs/rules.md#12-a-version-number-says-what-it-promises) | [`js/tool/surface-check.js`](js/tool/surface-check.js) |
| [13. A channel is a promise](../docs/rules.md#13-a-channel-is-a-promise-not-a-feeling) | [`js/forms/web/build.js`](js/forms/web/build.js) |
| [14. An API has a version of its own](../docs/rules.md#14-an-api-has-a-version-of-its-own) | [`go/forms/api/`](go/forms/api/), with the recorded answers in [`testdata/`](go/forms/api/testdata/) |
| [15. Know what others promise you](../docs/rules.md#15-know-what-others-promise-you) | The probe [`js/tests/probe.test.js`](js/tests/probe.test.js), and the read-back in [`python/edges/json_store.py`](python/edges/json_store.py) |
| [16. Leaving is planned](../docs/rules.md#16-leaving-is-planned) | [`python/tool/leftovers.py`](python/tool/leftovers.py) |
| [17. Each part is checked alone, with a budget](../docs/rules.md#17-each-part-is-checked-alone-with-a-budget) | [`python/tool/budget.py`](python/tool/budget.py), and the build units of [`swift/Package.swift`](swift/Package.swift) |
| [18. A check proves that it can fail](../docs/rules.md#18-a-check-proves-that-it-can-fail) | [`go/tool/checkcore/main_test.go`](go/tool/checkcore/main_test.go) |
| [19. A decision is a pure function](../docs/rules.md#19-a-decision-is-a-pure-function) | `Reminders` in [`go/core/remind.go`](go/core/remind.go) |
| [20. A broken rule is written down](../docs/rules.md#20-a-broken-rule-is-written-down) | [`python/tool/exceptions_check.py`](python/tool/exceptions_check.py) |

## What these examples do not show

- A real database, a real mail service or a real store. Each one is a stand-in adapter.
- A Mac app. The Swift example builds its core and a command, which also run on Linux.
- How every example grew. Each one is its last state. Only the Go server has its steps, in [`growth-trial/`](growth-trial/).

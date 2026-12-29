# Versions and channels

This page shows [rule 12](../rules.md#12-a-version-number-says-what-it-promises) and [rule 13](../rules.md#13-a-channel-is-a-promise-not-a-feeling) on real hosts. A project with stable alone needs only the first section.

## Each part has its own number

A product has several parts with versions. Each number moves for its own reason.

| Part | Its number says | Example in Lend |
| :--- | :--- | :--- |
| The app or the library | What an update does to the public names, or to the person | `1.2.0` in [`package.json`](../../examples/js/package.json) |
| The API | What a caller must change | `/v1` and `/v2` in the [Go server](../../examples/go/forms/api/) |
| The stored data | Which steps the code runs before it reads | `"version": 2` in [the samples](../../examples/python/samples/) |
| A file format or an output for programs | What a reader must change | `"format": 1` in the [command's output](../../examples/go/forms/command/command.go) |

A new version of the app can keep the API at `/v2` and the stored data at version 2. One number never stands for another.

## The channel on six hosts

These come from the documents of each host, read in December 2026. The Go module proxy, npm and a Python index were tried on servers that run on one computer, in the last two sections. The stores were only read.

| Host | Make a channel | Move a build up | Close a channel | What it does not allow |
| :--- | :--- | :--- | :--- | :--- |
| [npm](https://docs.npmjs.com/cli/v11/commands/npm-dist-tag) | `npm publish --tag beta` puts the version under the tag `beta` | `npm dist-tag add lend@1.3.0 latest` moves the same files to `latest` | Remove the tag, and `npm deprecate` the versions | A version number is never used twice. A pre-release needs an explicit tag in npm 11 |
| A Go module proxy | A pre-release version, such as `v1.1.0-beta.1` | Publish a new version, `v1.1.0` | `retract` in the `go.mod` of a later version | No tags: a stable is a new upload with a new number. A published version never changes |
| [PyPI](https://packaging.python.org/en/latest/specifications/version-specifiers/#pre-releases) | A pre-release version, such as `1.1.0b1` | Publish a new version, `1.1.0` | [Yank](https://docs.pypi.org/project-management/yanking/) the version | No tags: a stable is a new upload with a new number. A file name is never used twice |
| [Google Play](https://support.google.com/googleplay/android-developer/answer/9845334) | A test track: internal, closed or open | Promote the release from one track to the next, with the same bundle | Stop the track's release | Each upload needs a higher version code |
| [App Store, with TestFlight](https://developer.apple.com/help/app-store-connect/test-a-beta-version/overview-of-testflight/) | A group of testers in TestFlight. External testers wait for a review of the beta | Submit the tested build for review | Expire the build. A build ends 90 days after its upload | Up to 10,000 external testers for each app |
| GitHub releases | A release marked «pre-release» | Remove the mark: the same files become the latest release | Delete the release or mark it again | A tag can move, unless the repository protects its tags or its releases |

## How a person leaves the beta

| Host | The person does | Their data |
| :--- | :--- | :--- |
| npm, Go or PyPI | Names the stable version again: `npm install lend@latest`, `go get example.com/lend@v1.0.0`, `pip install lend==1.0.0` | A library holds no data of its own. The program that uses it decides |
| Google Play | Leaves the program on its page, then [uninstalls and installs the public version](https://support.google.com/googleplay/answer/15654751) | Lost with the uninstall, unless the app keeps it elsewhere |
| App Store | Stops testing in TestFlight, then installs the App Store version | The App Store version replaces the beta as the same app, so it opens the beta's data |
| GitHub releases | Downloads the latest release | As the program decides |

So a beta that writes data must write data that stable can open ([rule 13](../rules.md#13-a-channel-is-a-promise-not-a-feeling)). On Google Play a person can lose their data on the way out, so the beta's page says so.

## A trial on a scratch registry

A small Go module went from alpha to beta to stable on a module proxy made of plain files (`GOPROXY=file://...`). A second module used it with `go get`. The run used Go 1.27.5 on Linux.

| Step | `go get ...@latest` gives |
| :--- | :--- |
| Only `v1.0.0-alpha.1` exists | `v1.0.0-alpha.1` |
| `v1.0.0-beta.1` is published | `v1.0.0-beta.1` |
| `v1.0.0` is published | `v1.0.0` |
| `v1.1.0-beta.1` is published | Still `v1.0.0` |
| `v1.1.0` retracts `v1.1.0-beta.1` | `v1.1.0`, and the list of versions no longer shows the beta |

What this corrects or adds to the table above:

1. **An alpha is not hidden before the first stable.** With no stable version, a caller who asks for the latest gets the alpha. Publish a stable version first, even `v0.1.0`, or keep the alpha off the registry.
2. **A tested build cannot move up.** The stable is a new version with a new upload. When `v1.0.0` was changed in place, a caller that had it before got `checksum mismatch` and the build stopped.
3. **A person joins and leaves by the number.** `go get ...@v1.1.0-beta.1` joins the beta. `go get ...@v1.0.0` goes back.
4. **A closed beta still installs.** `go get` of the retracted beta works, with a warning that gives the author's reason.

To repeat the trial, run [`examples/channels/trial.sh`](../../examples/channels/trial.sh) with an empty folder. It uses no network. [`output.txt`](../../examples/channels/output.txt) is the output of the run above.

## A trial on two more registries

On 29 December 2026 the same three steps ran on two registry servers, each in a container on one Linux laptop. Verdaccio 7.2.1 served npm 11.21.3, and pypiserver 2.4.3 served pip 26.3. They are stand-ins. The public registries can add rules of their own.

| Step | `npm install tally` | `pip install tally` | `pip install --pre tally` |
| :--- | :--- | :--- | :--- |
| Only an alpha exists | The alpha | The alpha | The alpha |
| A beta is published | The alpha, still | The beta | The beta |
| A stable is published | The stable | The stable | The stable |
| The next beta is published | | The stable | The next beta |

What this adds:

1. **The first alpha becomes `latest` on npm**, even with `--tag alpha`. The tag stays on it until a stable version, or a person, moves it.
2. **A tested build can move up on npm.** `npm dist-tag add tally@1.0.0-beta.1 latest` gave the same files to everyone. Their number still said beta.
3. **pip has no channel before the first stable.** It gives a pre-release to everyone when nothing else exists.
4. **No server took the same number twice.**
5. **A closed beta still installs by its number** on npm. Only its tag is gone.

So Teseu publishes a stable version before its first alpha. To repeat the trial, run [`registries.sh`](../../examples/channels/registries.sh) with podman. [`registries-output.txt`](../../examples/channels/registries-output.txt) is its output.

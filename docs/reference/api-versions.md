# Versions of an API

This page shows [rule 14](../rules.md#14-an-api-has-a-version-of-its-own) with one server that answers two versions at once. The code is the [Go example](../../examples/go/forms/api/).

## One core, two translations

```text
core/loan.go          one shape of a loan, with no version
forms/api/
  main.go             joins the parts
  routes.go           /v1/ goes to v1, /v2/ goes to v2
  reply/reply.go      code both versions share: writing JSON
  v1/v1.go            the shape of version 1
  v2/v2.go            the shape of version 2
  testdata/           one recorded answer for each version
```

Version 2 changed two things that need a new version: the borrower became an object, and the due date became a full time.

```text
GET /v1/loans  {"loans":[{"id":"1","item":"Drill","person":"Sam","due":"2026-03-09","note":"with two bits"}]}
GET /v2/loans  {"loans":[{"id":"1","item":"Drill","borrower":{"name":"Sam"},"lent_at":"2026-03-02T00:00:00Z","due_at":"2026-03-09T00:00:00Z","note":"with two bits"}]}
```

The field `note` came later inside version 1. A new optional field needs no new version.

Both versions call the same `core.Service`. A loan made through `POST /v2/loans` shows in `GET /v1/loans`. [`core_test.go`](../../examples/go/core/core_test.go) fails if a core file names a version, such as `v1` or `/v2`.

## What two versions share

In [the blind trial](../evidence.md#outcomes), version 2 copied the sign-in and the error handling of version 1. The copies then drift apart, and nothing in a version's promise needs them apart.

So code that decides no shape of an answer is shared: sign-in, the log of a request, writing JSON. It lives in one package of the API's own folder, beside the version folders: [`reply/`](../../examples/go/forms/api/reply/reply.go) in the Go example. Each version folder keeps what it promises: its field names, its types, its status codes and its error messages.

A version folder never imports another. Version 1 goes away at its end date, and version 2 must not go with it. A change to the shared package changes every version at once, so the recorded answers of every version are its test.

## A field that is not known

A server ignores a field of a request that it does not know, as a caller ignores one in an answer. A newer client may send a field that an older server never had. The recorded answer [`v2-post-unknown-field.txt`](../../examples/go/forms/api/testdata/v2-post-unknown-field.txt) shows `POST /v2/loans` with `"color"`: the loan is made and the answer says nothing of the color.

A reader that also writes keeps the fields that it does not know. Otherwise an old build erases what a newer build added inside the same version, as soon as it saves. The Go [file store](../../examples/go/edges/filestore/store.go) keeps each loan as it read it and writes back the fields that it does not know, at the top of the file and in each loan; `TestAddKeepsUnknownFields` in [`store_test.go`](../../examples/go/edges/filestore/store_test.go) checks it. A store that rebuilds its file from the core's values, as the Python example does, cannot keep them: it keeps the rows that it read beside the values, as the Go store does.

## The order of errors

A request can be wrong in several ways at once. The server checks them in this order, and answers the first:

1. Who is calling: 401 when nobody, 403 when that person may not. A stranger learns nothing before this check, not even whether a loan exists.
2. The address and the version: 404 for an unknown route, 410 for a version past its end date.
3. The shape of the request: 400 when the body is not what the version promised. An unknown field is not an error.
4. The rules of the product: 409 or 422, with the core's reason.

Each error then names the first thing that the caller can fix. Write the order in the documents of the API; it stays the same inside a version.

## What the tests hold

| Test in [`api_test.go`](../../examples/go/forms/api/api_test.go) | It fails when |
| :--- | :--- |
| `TestRecordedAnswers` | The status, a header or the body of either version, or of a `POST` with an unknown field, is not the recorded one in `testdata/` |
| `TestOnlyTheOldVersionHasAnEndDate` | Version 1 lacks its end date, or version 2 has one |
| `TestAnOldCallerIgnoresANewField` | A caller written before `note` cannot read the answer |
| `TestBothVersionsShareTheCore` | A loan made through version 2 is missing in version 1, or an unknown field in the request is refused |

When `person` was renamed to `borrower` inside version 1, on a copy, three of these tests failed. The first failure prints the recorded answer next to the new one.

A change that the version allows, such as a new optional field, records the answer again: `UPDATE=1 go test ./forms/api/`. The reviewer then sees the new answer in the change.

## The end date in every answer

Version 1 answers with three headers:

```text
Deprecation: @1782864000
Sunset: Thu, 01 Jul 2027 00:00:00 GMT
Link: </v2/loans>; rel="successor-version"
```

`Deprecation` ([RFC 9745](https://www.rfc-editor.org/rfc/rfc9745.html)) is the time when version 1 became old, as seconds since 1970: 1 July 2026. `Sunset` ([RFC 8594](https://www.rfc-editor.org/rfc/rfc8594.html)) is the time when it stops answering. The joining file of the API sets both dates, on the day that version 2 opens.

## Callers ignore what they do not know

The test reads the same answer twice. A caller that ignores unknown fields keeps working. A caller that refuses them, with Go's `DisallowUnknownFields`, breaks on the new `note`. So write the rule in the documents of the API, and use the tolerant decoder in your own clients.

The server does the same with a request: `POST /v2/loans` ignores a field that it does not know, such as `"color"` ([a field that is not known](#a-field-that-is-not-known)).

## In the address or in a header

| | In the address: `/v2/loans` | In a header: `Accept: application/vnd.lend.v2+json`, or `Api-Version: 2026-07-01` |
| :--- | :--- | :--- |
| A person can try it | In a browser, by typing the address | Only with a tool that sets headers |
| Caches and logs | See the version with no setting | Need `Vary` on the header, and a log field |
| Folders in the code | One prefix for each version, as in this example | The same folders. The form reads the header and picks the translation |
| Fits | A public API, and most small projects | An API with many small versions, such as one by date |

Either one is a choice of [rule 11](../rules.md#11-choices-are-recorded-not-assumed). The Go example writes it in [its record](../../examples/go/RECORD.md).

## Other kinds of API

**GraphQL.** A schema has no number in the address, so each field is the unit. Adding a field or a type breaks nothing. Removing or renaming a field, making an argument required, or changing a type from optional to required on input breaks a caller. Mark the field `@deprecated(reason: "...")`, count who still asks for it, and remove it after its end date.

**Events.** A message on a queue or a log has readers that you do not see. Put a version in each message, such as `"type": "loan.created", "version": 2`. A new optional field breaks nothing. A renamed field, a new meaning or a new type is a new version, and the writer sends both versions until the last reader moves.

**Webhooks.** A webhook is your API calling a stranger's server. Its payload has a version, as an event does. The stranger picks the version when they subscribe, and they move to the next one when they choose, before its end date.

## When an API needs no version

An API needs no version when every caller changes in the same release as the server. Two examples are a page that the server sends with each visit, and two programs that always deploy together. A client that a person installs, such as an app on a phone, is never in this case.

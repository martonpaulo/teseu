// The rule that every client needs (rule 6). The web client has the same rule in JavaScript,
// and both test suites read one table: examples/cases/can-extend.json.

public let maxExtensions = 2

/// A loan can be extended at most twice, and never once it is late.
public func canExtend(extensions: Int, daysLate: Int) -> Bool {
    extensions < maxExtensions && daysLate <= 0
}

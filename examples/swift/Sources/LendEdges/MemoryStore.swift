import LendCore

/// The stand-in store. A file or a database is another adapter with the same protocol.
public struct MemoryStore: LoanStore {
    let saved: [Loan]
    public init(_ saved: [Loan]) { self.saved = saved }
    public func loans() throws -> [Loan] { saved }
}

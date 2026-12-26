/// One item lent to one borrower. The core uses no framework: dates are whole days, counted by the caller.
public struct Loan: Equatable, Sendable {
    public let item: String
    public let borrower: String
    public let extensions: Int
    public let daysLate: Int

    public init(item: String, borrower: String, extensions: Int, daysLate: Int) {
        self.item = item
        self.borrower = borrower
        self.extensions = extensions
        self.daysLate = daysLate
    }
}

/// What the core needs from storage. An adapter in LendEdges implements it.
public protocol LoanStore {
    func loans() throws -> [Loan]
}

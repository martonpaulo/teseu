// The form, and the one file that picks the adapters (rule 4). On a Mac this would be the app's entry point.
import LendCore
import LendEdges

let store: LoanStore = MemoryStore([
    Loan(item: "Drill", borrower: "Sam", extensions: 0, daysLate: 0),
    Loan(item: "Tent", borrower: "Kim", extensions: 1, daysLate: 4),
])
for loan in try store.loans() {
    let extend = canExtend(extensions: loan.extensions, daysLate: loan.daysLate) ? "can be extended" : "cannot be extended"
    print("\(loan.item), lent to \(loan.borrower): \(extend)")
}

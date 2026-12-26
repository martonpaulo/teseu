// Rule 6.2: this suite and the web suite read the same table of cases.
import Foundation
import LendCore
import XCTest

private struct Table: Decodable {
    struct Case: Decodable {
        let name: String
        let extensions: Int
        let daysLate: Int
        let expected: Bool
    }
    let rule: String
    let cases: [Case]
}

final class ExtendTests: XCTestCase {
    func testEveryCaseOfTheSharedTable() throws {
        let url = URL(fileURLWithPath: #filePath)
            .deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent()
            .deletingLastPathComponent().appendingPathComponent("cases/can-extend.json")
        let table = try JSONDecoder().decode(Table.self, from: Data(contentsOf: url))
        XCTAssertFalse(table.cases.isEmpty, "judged zero cases")
        for c in table.cases {
            XCTAssertEqual(canExtend(extensions: c.extensions, daysLate: c.daysLate), c.expected,
                           "\(table.rule) Case: \(c.name)")
        }
    }
}

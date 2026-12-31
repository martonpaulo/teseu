"""The check of the site's version catches an old footer and a missing notes page."""
import tempfile
import unittest
from pathlib import Path

import site_version


class SiteVersion(unittest.TestCase):
    def test_it_catches_an_old_footer_and_a_version_with_no_notes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            notes = root / "site/release-notes/1.0.0/index.html"
            notes.parent.mkdir(parents=True)
            notes.write_text("<footer>Version 1.0.0.</footer>", encoding="utf-8")
            changelog = root / "CHANGELOG.md"
            changelog.write_text("## [1.0.0] - 2026-01-01\n", encoding="utf-8")
            self.assertEqual(site_version.problems(root), [])
            changelog.write_text("## [1.1.0] - 2026-02-01\n## [1.0.0] - 2026-01-01\n", encoding="utf-8")
            self.assertEqual(len(site_version.problems(root)), 2)


if __name__ == "__main__":
    unittest.main()

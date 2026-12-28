import unittest

from tools import check_private


class Private(unittest.TestCase):
    DIFF = "+++ b/a.py\n+x = 'Гончаренко'\n-y = 'Савицький'\n+++ b/Гончаренки.md\n+Савицькийська\n"

    def test_whole_words_in_added_lines(self):
        self.assertEqual(check_private.find(["гончаренко", "Савицький"], self.DIFF), [("a.py", "Гончаренко")])
        self.assertEqual(check_private.find([], self.DIFF), [])


if __name__ == "__main__":
    unittest.main()

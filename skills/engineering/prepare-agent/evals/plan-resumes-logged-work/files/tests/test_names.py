import unittest

import names


class SlugTest(unittest.TestCase):
    def test_separators_and_dots_are_removed(self):
        self.assertEqual(names.slug("../A&B Ltd."), "a-b-ltd")

    def test_nothing_left_is_refused(self):
        with self.assertRaises(ValueError):
            names.slug("日本")

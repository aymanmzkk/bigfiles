import contextlib
import io
import os
import tempfile
import unittest

import bigfiles


class BigFilesTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name
        for name, size in (("a.txt", 10), ("b.log", 3000), ("c.txt", 200)):
            with open(os.path.join(self.root, name), "wb") as f:
                f.write(b"x" * size)

    def names(self, files):
        return [os.path.basename(path) for _, path in files]

    def test_sorted_largest_first(self):
        self.assertEqual(self.names(bigfiles.largest(self.root)), ["b.log", "c.txt", "a.txt"])

    def test_count(self):
        self.assertEqual(self.names(bigfiles.largest(self.root, 1)), ["b.log"])

    def test_extension_filter(self):
        for ext in ("txt", ".TXT"):
            files = bigfiles.largest(self.root, ext=ext)
            self.assertEqual(self.names(files), ["c.txt", "a.txt"])

    def test_human_size(self):
        self.assertEqual(bigfiles.human_size(10), "10 B")
        self.assertEqual(bigfiles.human_size(1536), "1.5 KB")

    def test_missing_folder_is_an_error(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as caught:
                bigfiles.main([os.path.join(self.root, "missing")])
        self.assertEqual(caught.exception.code, 2)


if __name__ == "__main__":
    unittest.main()

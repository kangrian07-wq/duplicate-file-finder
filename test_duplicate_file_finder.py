import os, tempfile, unittest
from duplicate_file_finder import find_duplicates, hash_file, human

class TestDuplicates(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        def write(rel, data):
            path = os.path.join(self.dir, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f: f.write(data)
            return path
        self.a = write("a.txt", b"hello world")
        self.b = write("sub/b.txt", b"hello world")
        self.c = write("c.txt", b"hello worle")  # same size, different content
        self.d = write("d.txt", b"unique")
    def test_finds_only_true_duplicates(self):
        groups = find_duplicates([self.dir])
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["files"], sorted([self.a, self.b]))
        self.assertEqual(groups[0]["wasted_bytes"], 11)
    def test_min_size_filter(self):
        self.assertEqual(find_duplicates([self.dir], min_size=100), [])
    def test_hash_and_human(self):
        self.assertEqual(hash_file(self.a), hash_file(self.b))
        self.assertNotEqual(hash_file(self.a), hash_file(self.c))
        self.assertEqual(human(2048), "2.0 KB")

if __name__ == "__main__":
    unittest.main()

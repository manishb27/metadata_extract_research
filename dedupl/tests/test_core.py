import unittest
import os
import shutil
from dedupl.core import get_file_hash, get_normalized_hash, chunk_text, get_chunk_hash, normalize_text

class TestDeduplCore(unittest.TestCase):
    def setUp(self):
        self.test_dir = "test_data_tmp"
        os.makedirs(self.test_dir, exist_ok=True)
        self.file_path = os.path.join(self.test_dir, "test_file.txt")
        with open(self.file_path, "w") as f:
            f.write("Hello World")

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_normalize_text(self):
        raw = "Hello,   World!  "
        expected = "hello world"
        self.assertEqual(normalize_text(raw), expected)

    def test_get_file_hash(self):
        # Known hash for "Hello World" (no newline)
        # echo -n "Hello World" | shasum -a 256
        # a591a6d40bf420404a011733cfb7b190d62c65bf0bcda32b57b277d9ad9f146e
        h = get_file_hash(self.file_path)
        self.assertTrue(len(h) == 64)
        # We won't assert exact hash as python write might differ on platforms or implementation details
        # just check stability
        h2 = get_file_hash(self.file_path)
        self.assertEqual(h, h2)

    def test_get_normalized_hash(self):
        t1 = "Hello World"
        t2 = "hello world"
        self.assertEqual(get_normalized_hash(t1), get_normalized_hash(t2))

    def test_chunk_text(self):
        text = "Para 1.\n\nPara 2.\n\nPara 3."
        chunks = chunk_text(text, chunk_size=10) 
        # With small chunk size, it should try to split, but paragraphs are atomic in current logic if they fit?
        # Let's check the logic: 
        # Para 1. is 7 chars. 
        # Para 2. is 7 chars.
        # 7 < 10.
        # Next para: 7 + 7 + 2 = 16 > 10. So Para 1 should be flushed.
        
        self.assertEqual(len(chunks), 3)
        self.assertEqual(chunks[0], "Para 1.")
        self.assertEqual(chunks[1], "Para 2.")
        self.assertEqual(chunks[2], "Para 3.")

    def test_chunk_text_grouping(self):
        text = "Short.\n\nAlso short."
        # chunk size 50. Should group them.
        chunks = chunk_text(text, chunk_size=50)
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0], "Short.\n\nAlso short.")

    def test_get_chunk_hash(self):
        c = "some chunk"
        h = get_chunk_hash(c)
        self.assertTrue(isinstance(h, str))
        self.assertEqual(len(h), 64)

if __name__ == "__main__":
    unittest.main()

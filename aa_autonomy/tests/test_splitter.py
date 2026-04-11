# Created by the IDE assistant
import unittest
from src.splitter import split_items

class TestSplitter(unittest.TestCase):
    def test_split_items(self):
        # ... test cases
        self.assertEqual(split_items([]), {"human": [], "assist": [], "auto": []})

if __name__ == '__main__':
    unittest.main()

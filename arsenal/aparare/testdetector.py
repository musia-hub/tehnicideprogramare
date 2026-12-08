import os
import sys
import unittest
from collections import Counter

BAZA_DIR = os.path.dirname(os.path.abspath(__file__))
if BAZA_DIR not in sys.path:
    sys.path.insert(0, BAZA_DIR)

from detector import suspecti
from parseauth import pe_ip


class TestDetector(unittest.TestCase):
    def test_pragul_taie(self):
        esecuri = [{"user": "root", "ip": "a"}] * 13 + [{"user": "admin", "ip": "b"}] * 2
        c = pe_ip(esecuri)
        self.assertEqual(c, Counter({"a": 13, "b": 2}))
        self.assertEqual(suspecti(c, 10), [("a", 13)])

    def test_prag_invalid(self):
        with self.assertRaises(ValueError):
            suspecti({}, 0)


if __name__ == "__main__":
    unittest.main()
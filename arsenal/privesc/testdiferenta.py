import os
import sys
import unittest

BAZA_DIR = os.path.dirname(os.path.abspath(__file__))
if BAZA_DIR not in sys.path:
    sys.path.insert(0, BAZA_DIR)

from enumerare import GTFO, nume


class TestDiferenta(unittest.TestCase):
    def test_doar_ce_e_nou(self):
        acum = {"a", "b", "c"}
        baza = {"a", "b"}
        self.assertEqual(acum - baza, {"c"})

    def test_filtru_suid_periculoase_noi(self):
        baza = {"/usr/bin/passwd", "/bin/su"}
        acum = {"/usr/bin/passwd", "/bin/su", "/usr/bin/find", "/usr/bin/strace"}
        noi = acum - baza
        periculoase = [c for c in sorted(noi) if nume(c) in GTFO]
        self.assertEqual(periculoase, ["/usr/bin/find"])


if __name__ == "__main__":
    unittest.main()
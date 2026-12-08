import os
import sys
import unittest

BAZA_DIR = os.path.dirname(os.path.abspath(__file__))
if BAZA_DIR not in sys.path:
    sys.path.insert(0, BAZA_DIR)

from inventar import Proces


class TestInventar(unittest.TestCase):
    def test_proces_din_temp_e_suspect(self):
        proc = Proces(1, "x.exe", "ana", "C:\\Users\\ana\\AppData\\Local\\Temp\\x.exe")
        self.assertTrue(proc.e_suspect())

    def test_proces_din_windows_nu_e_suspect(self):
        proc = Proces(2, "svchost.exe", "SYSTEM", "C:\\Windows\\System32\\svchost.exe")
        self.assertFalse(proc.e_suspect())


if __name__ == "__main__":
    unittest.main()
# Teste pentru Lucrarea B. NU le modifica: ele descriu cum TREBUIE sa se poarte unealta.
# Ruleaza cu: pytest -q  (din folderul reparare/)
import os
import sys

BAZA_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(BAZA_DIR, "..", ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from arsenal.forensics.amprente import amprenta_fisier, scaneaza, tip

PROBE = os.path.abspath(os.path.join(BAZA_DIR, "..", "probe"))


def test_tip_din_magic():
    assert tip(b"\x89PNG") == "PNG"
    assert tip(b"text") == "necunoscut"


def test_amprenta_png():
    r = amprenta_fisier(os.path.join(PROBE, "imagine.png"))
    assert r["sha256"] == "ea3a9848da7e6c1d"


def test_scaneaza_toate():
    assert len(scaneaza(PROBE)) == 4

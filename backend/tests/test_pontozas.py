from app.ajanlas.algoritmus import pontszam
from tests.segedek import gy

INT = ("magas", "kozepes")  # elonyben: magas (+2), masodlagos: kozepes (+1)


def test_intenzitas_illeszkedes_pontjai():
    assert pontszam(gy(1, "has", "magas"), INT, {}, set())[0] == 2
    assert pontszam(gy(2, "has", "kozepes"), INT, {}, set())[0] == 1
    assert pontszam(gy(3, "has", "alacsony"), INT, {}, set())[0] == 0


def test_kedveltseg_szamit_es_korlatozott():
    g = gy(1, "has", "magas")
    assert pontszam(g, INT, {1: 2}, set())[0] == 4
    assert pontszam(g, INT, {1: -2}, set())[0] == 0
    assert pontszam(g, INT, {1: 10}, set())[0] == 2 + 3
    assert pontszam(g, INT, {1: -10}, set())[0] == 2 - 3


def test_ismetles_buntetese():
    assert pontszam(gy(1, "has", "magas"), INT, {}, {1})[0] == 1


def test_kezzel_szamolt_pelda_es_indoklas():
    g = gy(7, "has", "kozepes", nev="Hasprés")
    pont, szoveg = pontszam(g, INT, {7: 1}, {7})  # +1 (masodlagos) +1 (kedvelt) -1 (ismetles)
    assert pont == 1
    assert szoveg.startswith("R6: Hasprés: 1 pont")
    assert "intenzitás-illeszkedés +1" in szoveg
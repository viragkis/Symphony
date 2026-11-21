from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from app.ajanlas.tipusok import Edzesnap, Ok, TervElem


def test_ok_letrejon_ismert_szaballyal():
    ok = Ok("R2", "alacsony", "Menstruacios fazis: alacsony intenzitas.")
    assert ok.szabaly == "R2"


def test_ok_ismeretlen_szabalyra_hibat_dob():
    with pytest.raises(ValueError):
        Ok("R99", "x", "nem letezo szabaly")


def test_ok_nem_modosithato():
    ok = Ok("R2", "alacsony", "szoveg")
    with pytest.raises(FrozenInstanceError):
        ok.ertek = "magas"


def test_tervelem_okok_listai_nem_osztoznak():
    egyik = TervElem(1, 3, 12, 60)
    masik = TervElem(2, 3, 12, 60)
    egyik.okok.append(Ok("R6", "3", "szoveg"))
    assert masik.okok == []


def test_edzesnap_ervenyes_es_ervenytelen_tipus():
    nap = Edzesnap(date(2026, 11, 23), "pihenes", "lutealis")
    assert nap.elemek == []
    with pytest.raises(ValueError):
        Edzesnap(date(2026, 11, 23), "furcsa", "lutealis")
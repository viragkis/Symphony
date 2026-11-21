import itertools
from datetime import date, timedelta

from app.ajanlas.algoritmus import het_napjai
from app.ajanlas.szabalyok import EDZESNAP_JELEK, NAP_FELOSZTAS, NAP_TIPUSOK, UTEMEZES

KEZDO = date(2026, 11, 23)


def test_utemezes_szabaly_ervenyes():
    assert len(UTEMEZES) == 7
    assert set(UTEMEZES) <= set(NAP_TIPUSOK)
    assert UTEMEZES.count("edzes") == len(EDZESNAP_JELEK)
    assert set(EDZESNAP_JELEK) == set(NAP_FELOSZTAS)


def test_het_hetnapos_es_folyamatos():
    napok = het_napjai(KEZDO)
    assert len(napok) == 7
    for i, nap in enumerate(napok):
        assert nap.datum == KEZDO + timedelta(days=i)


def test_harom_edzesnap_es_sosem_szomszedos():
    napok = het_napjai(KEZDO)
    edzes = [i for i, nap in enumerate(napok) if nap.tipus == "edzes"]
    assert len(edzes) == 3
    for elozo, kovetkezo in itertools.pairwise(edzes):
        assert kovetkezo - elozo >= 2


def test_edzesnapok_jelei_sorrendben_a_tobbi_napnak_nincs_jele():
    napok = het_napjai(KEZDO)
    assert [n.jel for n in napok if n.tipus == "edzes"] == ["A", "B", "C"]
    assert all(n.jel is None for n in napok if n.tipus != "edzes")


def test_pihenonap_kozvetlenul_edzes_utan_van():
    # az R9 uzenet az elozo edzesnapra epit: minden pihenonap elott edzesnap all
    napok = het_napjai(KEZDO)
    for i, nap in enumerate(napok):
        if nap.tipus == "pihenes":
            assert napok[i - 1].tipus == "edzes"
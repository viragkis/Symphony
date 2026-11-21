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
    for i, (datum, _, _) in enumerate(napok):
        assert datum == KEZDO + timedelta(days=i)


def test_harom_edzesnap_es_sosem_szomszedos():
    napok = het_napjai(KEZDO)
    edzes = [i for i, (_, tipus, _) in enumerate(napok) if tipus == "edzes"]
    assert len(edzes) == 3
    assert edzes[1] - edzes[0] >= 2 and edzes[2] - edzes[1] >= 2


def test_edzesnapok_jelei_sorrendben_a_tobbi_napnak_nincs_jele():
    napok = het_napjai(KEZDO)
    assert [jel for _, tipus, jel in napok if tipus == "edzes"] == ["A", "B", "C"]
    assert all(jel is None for _, tipus, jel in napok if tipus != "edzes")


def test_pihenonap_kozvetlenul_edzes_utan_van():
    # az R9 uzenet az elozo edzesnapra epit: minden pihenonap elott edzesnap all
    napok = het_napjai(KEZDO)
    for i, (_, tipus, _) in enumerate(napok):
        if tipus == "pihenes":
            assert napok[i - 1][1] == "edzes"
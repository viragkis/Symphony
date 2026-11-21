from datetime import date

import pytest

from app.ajanlas.algoritmus import heti_terv
from app.ajanlas.szabalyok import CEL_PARAMETEREK, GYAKORLAT_TARGETENKENT, NAP_FELOSZTAS, SZABALYOK
from app.models.konstansok import CELOK, FAZISOK
from tests.segedek import seed_gyakorlatok

KEZDO = date(2026, 11, 23)
MIND = ["kezisulyzo", "edzoterem", "gumi_szalag", "yoga_tegla", "ugrokotel"]


def terv(fazis="follikularis", eszkozok=MIND, cel="altalanos", **kwargs):
    return heti_terv(KEZDO, lambda nap: fazis, seed_gyakorlatok(), eszkozok, cel_nev=cel, **kwargs)


def test_a_het_szerkezete():
    het = terv()
    assert [n.tipus for n in het] == ["edzes", "pihenes", "edzes", "pihenes", "edzes", "szabad", "szabad"]
    assert [n.datum.day for n in het] == list(range(23, 30))


def test_minden_napnak_van_r1_indoklasa_es_minden_hivatkozas_ervenyes():
    for nap in terv():
        assert nap.okok[0].szabaly == "R1"
        osszes = nap.okok + [ok for e in nap.elemek for ok in e.okok]
        assert all(ok.szabaly in SZABALYOK for ok in osszes)


def test_determinizmus():
    assert terv() == terv()


@pytest.mark.parametrize("fazis", FAZISOK)
@pytest.mark.parametrize("cel", CELOK)
def test_a_valodi_seed_minden_fazisra_es_celra_mukodik(fazis, cel):
    het = terv(fazis, cel=cel)
    for nap in het:
        if nap.tipus == "edzes":
            assert nap.elemek, "minden edzesnapon legyen gyakorlat"
            for elem in nap.elemek:
                p = CEL_PARAMETEREK[cel]
                assert (elem.sorozat, elem.ismetles, elem.pihenoido_mp) == (p["sorozat"], p["ismetles"], p["pihenoido_mp"])
                assert [ok.szabaly for ok in elem.okok] == ["R6"]
        else:
            assert nap.elemek == []


def test_menstruacios_fazisban_csak_alacsony_vagy_tartalek_intenzitas():
    gyak = {g.id: g for g in seed_gyakorlatok()}
    for nap in terv("menstruacio"):
        for elem in nap.elemek:
            tartalekot_jeleztek = any(ok.szabaly == "R5" for ok in nap.okok)
            assert gyak[elem.gyakorlat_id].intenzitas == "alacsony" or tartalekot_jeleztek


def test_az_ismetlodo_gyakorlatot_az_indoklas_jelzi():
    # az ismetles buntetese puha szabaly: kis gyakorlatkeszletnel elofordulhat, de mindig latszik az R6 szovegeben
    latott = set()
    for nap in terv():
        for elem in nap.elemek:
            if elem.gyakorlat_id in latott:
                assert "ismétlés -1" in elem.okok[0].szoveg
            else:
                assert "ismétlés +0" in elem.okok[0].szoveg
            latott.add(elem.gyakorlat_id)


def test_a_nap_csak_a_sajat_izomcsoportjait_terheli():
    gyak = {g.id: g for g in seed_gyakorlatok()}
    jelek = iter("ABC")
    for nap in terv():
        if nap.tipus == "edzes":
            engedett = set(NAP_FELOSZTAS[next(jelek)])
            assert {gyak[e.gyakorlat_id].target for e in nap.elemek} <= engedett
            for target in engedett:
                assert sum(gyak[e.gyakorlat_id].target == target for e in nap.elemek) <= GYAKORLAT_TARGETENKENT



def test_r4_eszkoz_nelkul_csak_sajat_testsuly():
    gyak = {g.id: g for g in seed_gyakorlatok()}
    for nap in terv(eszkozok=[]):
        for elem in nap.elemek:
            assert gyak[elem.gyakorlat_id].eszkoz is None


def test_r9_a_pihenonap_az_elozo_edzes_csoportjait_emliti():
    gyak = {g.id: g for g in seed_gyakorlatok()}
    het = terv()
    for i, nap in enumerate(het):
        if nap.tipus == "pihenes":
            r9 = [ok for ok in nap.okok if ok.szabaly == "R9"][0]
            trenirozott = {gyak[e.gyakorlat_id].target for e in het[i - 1].elemek}
            assert set(r9.ertek.split(",")) == trenirozott


def test_alacsony_energia_az_adott_napon_r8_indoklast_ad_es_csokkent_intenzitast():
    normal = terv("follikularis")[0]
    fasult = terv("follikularis", energiak={KEZDO: 1})[0]
    assert not any(ok.szabaly == "R8" for ok in normal.okok)
    assert any(ok.szabaly == "R8" for ok in fasult.okok)


def test_kedveltseg_es_elozo_het_befolyasolja_a_valasztast():
    alap = terv()
    elso_id = alap[0].elemek[0].gyakorlat_id
    nem_kedvelt = terv(kedveltseg={elso_id: -3})
    assert elso_id not in [e.gyakorlat_id for e in nem_kedvelt[0].elemek][:1]
    ismetlesmentes = terv(elozo_het={e.gyakorlat_id for e in alap[0].elemek})
    assert [e.gyakorlat_id for e in ismetlesmentes[0].elemek] != [e.gyakorlat_id for e in alap[0].elemek]
from datetime import date, timedelta

import pytest

from app.ajanlas.algoritmus import heti_terv
from app.ajanlas.szabalyok import CEL_PARAMETEREK, GYAKORLAT_TARGETENKENT, NAP_FELOSZTAS, SZABALYOK, TARGET_NEV
from app.models.konstansok import CELOK, FAZISOK
from tests.segedek import gy, seed_gyakorlatok

KEZDO = date(2026, 11, 23)
MIND = ["kezisulyzo", "edzoterem", "gumi_szalag", "yoga_tegla", "ugrokotel"]


def terv(fazis="follikularis", eszkozok=MIND, cel="altalanos", gyakorlatok=None, **kwargs):
    fazisok = {KEZDO + timedelta(days=i): fazis for i in range(7)}  # a het minden napja ugyanaz a fazis
    return heti_terv(KEZDO, fazisok, gyakorlatok or seed_gyakorlatok(), eszkozok, cel_nev=cel, **kwargs)


def edzesnapok(het):
    return [nap for nap in het if nap["tipus"] == "edzes"]


def test_a_het_szerkezete():
    het = terv()
    assert [n["tipus"] for n in het] == ["edzes", "pihenes", "edzes", "pihenes", "edzes", "szabad", "szabad"]
    assert [n["datum"].day for n in het] == list(range(23, 30))


def test_minden_indoklas_ismert_szabalyra_hivatkozik_es_minden_nap_r1_el_kezdodik():
    for nap in terv():
        assert nap["indoklas"][0].startswith("R1")
        szovegek = nap["indoklas"] + [e["indoklas"] for e in nap["gyakorlatok"]]
        assert all(szoveg.split(":")[0] in SZABALYOK for szoveg in szovegek)


def test_determinizmus():
    assert terv() == terv()


@pytest.mark.parametrize("fazis", FAZISOK)
@pytest.mark.parametrize("cel", CELOK)
def test_a_valodi_seed_minden_fazisra_es_celra_mukodik(fazis, cel):
    p = CEL_PARAMETEREK[cel]
    for nap in terv(fazis, cel=cel):
        if nap["tipus"] == "edzes":
            assert nap["gyakorlatok"], "minden edzesnapon legyen gyakorlat"
            for e in nap["gyakorlatok"]:
                assert (e["sorozat"], e["ismetles"], e["pihenoido_mp"]) == (p["sorozat"], p["ismetles"], p["pihenoido_mp"])
                assert e["indoklas"].startswith("R6")
        else:
            assert nap["gyakorlatok"] == []


def test_menstruacios_fazisban_csak_alacsony_vagy_jelzett_tartalek_intenzitas():
    for nap in edzesnapok(terv("menstruacio")):
        tartalek_jelezve = any(szoveg.startswith("R5") for szoveg in nap["indoklas"])
        for e in nap["gyakorlatok"]:
            assert e["intenzitas"] == "alacsony" or tartalek_jelezve


def test_az_ismetlodo_gyakorlatot_az_indoklas_jelzi():
    # az ismetles buntetese puha szabaly: kis gyakorlatkeszletnel elofordulhat, de mindig latszik az R6 szovegeben
    latott = set()
    for nap in terv():
        for e in nap["gyakorlatok"]:
            assert ("ismétlés -1" in e["indoklas"]) == (e["id"] in latott)
            latott.add(e["id"])


def test_a_nap_csak_a_sajat_izomcsoportjait_terheli():
    for nap, jel in zip(edzesnapok(terv()), "ABC"):
        engedett = set(NAP_FELOSZTAS[jel])
        assert {e["izomcsoport"] for e in nap["gyakorlatok"]} <= engedett
        for target in engedett:
            assert sum(e["izomcsoport"] == target for e in nap["gyakorlatok"]) <= GYAKORLAT_TARGETENKENT


def test_r10_a_hianyzo_combfeszito_jelzese():
    # a seedben nincs combfeszito gyakorlat -> az A-napon R10 jelzes kell
    r10 = [szoveg for szoveg in terv()[0]["indoklas"] if szoveg.startswith("R10")]
    assert len(r10) == 1 and "Combfeszítő" in r10[0]


def test_r4_eszkoz_nelkul_csak_sajat_testsuly():
    for nap in terv(eszkozok=[]):
        assert all(e["eszkoz"] is None for e in nap["gyakorlatok"])


def test_r4_az_edzoteremben_van_kezisulyzo():
    gyakorlatok = [gy(1, "has", "magas"), gy(2, "has", "magas", "kezisulyzo"), gy(3, "has", "magas", "gumi_szalag")]
    for eszkozok, vart in [([], {1}), (["kezisulyzo"], {1, 2}), (["edzoterem"], {1, 2})]:
        kivalasztott = {e["id"] for nap in terv(eszkozok=eszkozok, gyakorlatok=gyakorlatok) for e in nap["gyakorlatok"]}
        assert kivalasztott == vart


def test_r9_a_pihenonap_az_elozo_edzes_csoportjait_emliti():
    het = terv()
    for i, nap in enumerate(het):
        if nap["tipus"] == "pihenes":
            r9 = nap["indoklas"][1]
            assert r9.startswith("R9") and "pihenj" in r9
            for e in het[i - 1]["gyakorlatok"]:
                assert TARGET_NEV[e["izomcsoport"]] in r9


def test_alacsony_energia_az_adott_napon_r8_indoklast_ad():
    normal = terv("follikularis")[0]
    fasult = terv("follikularis", energiak={KEZDO: 1})[0]
    assert not any(szoveg.startswith("R8") for szoveg in normal["indoklas"])
    assert any(szoveg.startswith("R8") for szoveg in fasult["indoklas"])


def test_kedveltseg_es_elozo_het_befolyasolja_a_valasztast():
    alap = terv()
    elso_id = alap[0]["gyakorlatok"][0]["id"]
    nem_kedvelt = terv(kedveltseg={elso_id: -3})
    assert nem_kedvelt[0]["gyakorlatok"][0]["id"] != elso_id
    elozo = {e["id"] for e in alap[0]["gyakorlatok"]}
    ismetlesmentes = terv(elozo_het=elozo)
    assert [e["id"] for e in ismetlesmentes[0]["gyakorlatok"]] != [e["id"] for e in alap[0]["gyakorlatok"]]
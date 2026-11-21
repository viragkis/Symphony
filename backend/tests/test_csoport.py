from app.ajanlas.algoritmus import csoport_gyakorlatai
from app.ajanlas.szabalyok import GYAKORLAT_TARGETENKENT
from tests.segedek import gy


def azonositok(talalat):
    return [g.id for g, _ in talalat]


def test_a_legtobb_pontu_nyer_egyenlo_pontnal_az_id_dont():
    elerheto = [gy(5, "has", "magas"), gy(2, "has", "magas"), gy(9, "has", "kozepes"), gy(1, "has", "magas")]
    talalat, indoklas = csoport_gyakorlatai(elerheto, "has", ("magas", "kozepes"), {}, set())
    assert azonositok(talalat) == [1, 2][:GYAKORLAT_TARGETENKENT]
    assert indoklas == []


def test_kedveltseg_atrendezi_a_sorrendet():
    elerheto = [gy(1, "has", "magas"), gy(2, "has", "kozepes")]
    talalat, _ = csoport_gyakorlatai(elerheto, "has", ("magas", "kozepes"), {2: 3}, set())
    assert azonositok(talalat)[0] == 2  # 1 + 3 = 4 pont > 2 pont


def test_determinizmus():
    elerheto = [gy(i, "has", "magas") for i in range(1, 8)]
    elso = csoport_gyakorlatai(elerheto, "has", ("magas",), {}, set())
    masodik = csoport_gyakorlatai(list(reversed(elerheto)), "has", ("magas",), {}, set())
    assert azonositok(elso[0]) == azonositok(masodik[0])


def test_r5_helyettesites_indoklassal():
    talalat, indoklas = csoport_gyakorlatai([gy(1, "mell", "kozepes")], "mell", ("alacsony",), {}, set())
    assert azonositok(talalat) == [1]
    assert len(indoklas) == 1 and indoklas[0].startswith("R5: Mell:")


def test_r5_irany_elobb_alacsonyabb_aztan_magasabb():
    # nincs jelolt az engedett intenzitasban; alacsony es magas is van -> az alacsonyabb jon
    elerheto = [gy(1, "has", "alacsony"), gy(2, "has", "magas")]
    assert azonositok(csoport_gyakorlatai(elerheto, "has", ("kozepes",), {}, set())[0]) == [1]
    # csak magasabb van (lutealis: kozepes, alacsony) -> a magas jon
    assert azonositok(csoport_gyakorlatai([gy(2, "has", "magas")], "has", ("kozepes", "alacsony"), {}, set())[0]) == [2]
    # menstruacio: csak alacsony engedett, a kozepes a legkozelebbi
    elerheto = [gy(1, "has", "kozepes"), gy(2, "has", "magas")]
    assert azonositok(csoport_gyakorlatai(elerheto, "has", ("alacsony",), {}, set())[0]) == [1]


def test_r10_ha_nincs_gyakorlat_a_csoport_kimarad():
    talalat, indoklas = csoport_gyakorlatai([gy(1, "has", "magas")], "combfeszito", ("magas",), {}, set())
    assert talalat == []
    assert len(indoklas) == 1 and indoklas[0].startswith("R10: Combfeszítő")
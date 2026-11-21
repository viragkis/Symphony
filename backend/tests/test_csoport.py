from app.ajanlas.algoritmus import (
    csoport_valasztas,
    elerheto_gyakorlatok,
    pihenonap_uzenet,
    tartalek_intenzitasok,
)
from app.ajanlas.szabalyok import GYAKORLAT_TARGETENKENT
from tests.segedek import gy


def test_a_legtobb_pontu_nyer_egyenlo_pontnal_az_id_dont():
    elerheto = [gy(5, "has", "magas"), gy(2, "has", "magas"), gy(9, "has", "kozepes"), gy(1, "has", "magas")]
    talalat, okok = csoport_valasztas(elerheto, "has", ("magas", "kozepes"), {}, set())
    assert [g.id for g, _ in talalat] == [1, 2][:GYAKORLAT_TARGETENKENT]
    assert okok == []


def test_kedveltseg_atrendezi_a_sorrendet():
    elerheto = [gy(1, "has", "magas"), gy(2, "has", "kozepes")]
    talalat, _ = csoport_valasztas(elerheto, "has", ("magas", "kozepes"), {2: 3}, set())
    assert [g.id for g, _ in talalat][0] == 2  # 1 + 3 = 4 pont > 2 pont


def test_determinizmus():
    elerheto = [gy(i, "has", "magas") for i in range(1, 8)]
    elso = csoport_valasztas(elerheto, "has", ("magas",), {}, set())
    masodik = csoport_valasztas(list(reversed(elerheto)), "has", ("magas",), {}, set())
    assert [g.id for g, _ in elso[0]] == [g.id for g, _ in masodik[0]]


def test_r5_tartalek_alacsonyabb_szint_az_elso():
    assert tartalek_intenzitasok(("alacsony",)) == ["kozepes", "magas"]
    assert tartalek_intenzitasok(("magas", "kozepes")) == ["alacsony"]
    assert tartalek_intenzitasok(("kozepes", "alacsony")) == ["magas"]
    assert tartalek_intenzitasok(("kozepes",)) == ["alacsony", "magas"]


def test_r5_helyettesites_indoklassal():
    elerheto = [gy(1, "mell", "kozepes")]
    talalat, okok = csoport_valasztas(elerheto, "mell", ("alacsony",), {}, set())
    assert [g.id for g, _ in talalat] == [1]
    assert [ok.szabaly for ok in okok] == ["R5"] and okok[0].ertek == "kozepes"
    assert okok[0].szoveg.startswith("Mell:")


def test_r10_ha_nincs_gyakorlat_a_csoport_kimarad():
    talalat, okok = csoport_valasztas([gy(1, "has", "magas")], "combfeszito", ("magas",), {}, set())
    assert talalat == []
    assert [ok.szabaly for ok in okok] == ["R10"] and okok[0].ertek == "combfeszito"


def test_r4_eszkozszures():
    osszes = [gy(1, "has", "magas"), gy(2, "has", "magas", "kezisulyzo"), gy(3, "has", "magas", "gumi_szalag")]
    assert [g.id for g in elerheto_gyakorlatok(osszes, [])] == [1]
    assert [g.id for g in elerheto_gyakorlatok(osszes, ["kezisulyzo"])] == [1, 2]
    assert [g.id for g in elerheto_gyakorlatok(osszes, ["edzoterem"])] == [1, 2]  # az edzoteremben van kezisulyzo


def test_r9_uzenet_az_elozo_nap_csoportjait_emliti():
    ok = pihenonap_uzenet(["vall", "hat"])
    assert ok.szabaly == "R9"
    assert "váll" in ok.szoveg and "hát" in ok.szoveg and "pihenj" in ok.szoveg
    assert "pihenj" in pihenonap_uzenet([]).szoveg
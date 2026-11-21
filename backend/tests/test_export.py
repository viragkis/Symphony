import json

from tools.export_terv import main

ALAP = ["--ciklus-kezdet", "2026-11-10", "--kezdo", "2026-11-23", "--cel", "fogyas", "--eszkozok", "kezisulyzo,gumi_szalag"]


def futtat(tmp_path, *tovabbi, nev="terv.json"):
    kimenet = tmp_path / nev
    main([*ALAP, *tovabbi, "--kimenet", str(kimenet)])
    return kimenet


def test_egy_het_json_felepitese(tmp_path):
    adat = json.loads(futtat(tmp_path).read_text(encoding="utf-8"))
    assert len(adat["napok"]) == 7
    assert adat["bemenet"]["cel"] == "fogyas"
    edzesnap = adat["napok"][0]
    assert edzesnap["tipus"] == "edzes" and edzesnap["ciklus_nap"] == 14 and edzesnap["gyakorlatok"]
    assert {"nev", "izomcsoport", "intenzitas", "sorozat", "ismetles", "indoklas"} <= set(edzesnap["gyakorlatok"][0])


def test_markdown_is_keszul_es_olvashato(tmp_path):
    futtat(tmp_path)
    szoveg = (tmp_path / "terv.md").read_text(encoding="utf-8")
    assert "## 2026-11-23, hétfő – edzésnap" in szoveg
    assert "| Gyakorlat | Izomcsoport |" in szoveg
    assert "R9: Tegnap edzettél" in szoveg and "pihenőnap" in szoveg


def test_reprodukalhato(tmp_path):
    egyik = futtat(tmp_path, nev="a.json").read_text(encoding="utf-8")
    masik = futtat(tmp_path, nev="b.json").read_text(encoding="utf-8")
    assert egyik == masik


def test_a_het_atlephet_a_kovetkezo_ciklusba(tmp_path):
    ki = tmp_path / "t.json"
    main(["--ciklus-kezdet", "2026-11-10", "--kezdo", "2026-12-04", "--kimenet", str(ki)])
    napok = json.loads(ki.read_text(encoding="utf-8"))["napok"]
    assert [n["ciklus_nap"] for n in napok] == [25, 26, 27, 28, 1, 2, 3]


def test_alacsony_energia_r8_indoklast_ad(tmp_path):
    adat = json.loads(futtat(tmp_path, "--energia", "2026-11-23=1").read_text(encoding="utf-8"))
    assert any(szoveg.startswith("R8") for szoveg in adat["napok"][0]["indoklas"])
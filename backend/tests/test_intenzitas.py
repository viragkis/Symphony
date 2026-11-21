import pytest

from app.ajanlas.algoritmus import engedett_intenzitas
from app.ajanlas.szabalyok import ENERGIA_ALACSONY, FAZIS_INTENZITAS
from app.models.konstansok import FAZISOK


@pytest.mark.parametrize("fazis", FAZISOK)
def test_energia_nelkul_a_fazis_szabaly_jon(fazis):
    intenzitasok, okok = engedett_intenzitas(fazis, None)
    assert intenzitasok == FAZIS_INTENZITAS[fazis]
    assert [ok.szabaly for ok in okok] == ["R2"]


@pytest.mark.parametrize("fazis", FAZISOK)
def test_normal_energianal_nincs_korrekcio(fazis):
    intenzitasok, okok = engedett_intenzitas(fazis, ENERGIA_ALACSONY + 1)
    assert intenzitasok == FAZIS_INTENZITAS[fazis]
    assert [ok.szabaly for ok in okok] == ["R2"]


def test_alacsony_energia_egy_fokkal_csokkent():
    intenzitasok, okok = engedett_intenzitas("follikularis", 2)
    assert intenzitasok == ("kozepes", "alacsony")
    assert [ok.szabaly for ok in okok] == ["R2", "R8"]
    assert okok[1].ertek == "2"


def test_hatarertek_a_kuszobon_mar_csokkent():
    assert engedett_intenzitas("ovulacio", ENERGIA_ALACSONY)[0] == ("kozepes", "alacsony")
    assert engedett_intenzitas("ovulacio", ENERGIA_ALACSONY + 1)[0] == ("magas", "kozepes")


def test_csokkentes_utan_nem_lesz_ismetlodes():
    # lutealis: (kozepes, alacsony) -> (alacsony, alacsony) helyett csak (alacsony,)
    intenzitasok, _ = engedett_intenzitas("lutealis", 1)
    assert intenzitasok == ("alacsony",)


def test_ha_mar_alacsony_a_szint_nincs_r8_indoklas():
    intenzitasok, okok = engedett_intenzitas("menstruacio", 1)
    assert intenzitasok == ("alacsony",)
    assert [ok.szabaly for ok in okok] == ["R2"]


def test_indoklas_szovege_a_fazis_nevevel_kezdodik():
    _, okok = engedett_intenzitas("follikularis", None)
    assert okok[0].szoveg.startswith("Follikuláris fázis")
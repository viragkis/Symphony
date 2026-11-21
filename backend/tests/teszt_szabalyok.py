from app.ajanlas.szabalyok import CEL_PARAMETEREK, FAZIS_INTENZITAS, NAP_FELOSZTAS
from app.models.konstansok import CELOK, FAZISOK, INTENZITASOK, TARGETEK


def teszt_minden_fazishoz_van_szabaly():
    assert set(FAZIS_INTENZITAS) == set(FAZISOK)


def teszt_intenzitasok_ervenyesek_es_nem_ismetlodnek():
    for fazis, intenzitasok in FAZIS_INTENZITAS.items():
        assert 1 <= len(intenzitasok) <= 2, fazis
        assert set(intenzitasok) <= set(INTENZITASOK), fazis
        assert len(set(intenzitasok)) == len(intenzitasok), fazis


def teszt_felosztas_lefedi_az_osszes_izomcsoportot():
    benne = {t for csoportok in NAP_FELOSZTAS.values() for t in csoportok}
    assert benne == set(TARGETEK) - {"egesz_test"}


def teszt_minden_celhez_van_parameter():
    assert set(CEL_PARAMETEREK) >= set(CELOK)
    for cel in CELOK:
        assert {"sorozat", "ismetles", "pihenoido_mp"} <= set(CEL_PARAMETEREK[cel]), cel
#ciklus fazis megbecsulese - jelenleg egyszerubb verzio
#alapul veszi a kezdo datumot, korabbi ciklusok hosszat
from datetime import date

from app.models.ciklus import Ciklus
from app.models.konstansok import FAZISOK


def fazis_becsles(korabbiak : list[Ciklus], kezdes : date, nap : date)-> str:
    atlag_hossz_lista: list[int] = []
    for eddig in korabbiak:
        if eddig.hossz_nap is None or eddig.kezdo_datum == kezdes:
            continue
        
        atlag_hossz_lista.append(eddig.hossz_nap)

    if len(atlag_hossz_lista) == 0:
        atlagos_hossz = 28
    else:
        atlagos_hossz = sum(atlag_hossz_lista)/len(atlag_hossz_lista)

    if atlagos_hossz not in range(21,45): #torzitana az eredmenyeket, nem realisztikusak
        atlagos_hossz = 28
        
    #kutatasok szerint a kovetkezo menzesz kezdete elotti 16-14-edik napig tart az ovulacio
    becsult_ovulacio = round(atlagos_hossz) - 16

    #kiszamoljuk melyik nap vagyunk
    ciklus_nap = (nap - kezdes).days + 1

    if ciklus_nap <= 0:
        raise ValueError("kezdes elotti idopont")
    elif ciklus_nap in range(1, 7):
        fazis = FAZISOK[0] #menstruacios
    elif ciklus_nap in range(7, becsult_ovulacio):
        fazis = FAZISOK[1] #follikularis
    elif ciklus_nap in range(becsult_ovulacio, becsult_ovulacio+3):
        fazis = FAZISOK[2] #ovulacio
    elif ciklus_nap > (atlagos_hossz+7):
        raise ValueError("Lehetseges hogy elfelejtette felvinni a ciklus befejezeset")
    else:
        fazis = FAZISOK[3] #luteális

    return fazis #FazisBecsles.fazis
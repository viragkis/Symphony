#szabalyrendszer az edzestervhez
SZABALYOK = {
    "R1" : "heti utemezes",
    "R2" : "fazishoz kapcsolt intenzitas",
    "R3" : "heti izomcsoport felosztas",
    "R4" : "gyakorlatok szurese eszkozok alapjan",
    "R5" : "intenzitas helyettesitese masik intenzitassal",
    "R6" : "pontozas", #pont = intenzitás_illeszkedés (0...2) + kedveltség (−3...3) − ismétlés_büntetés (−1, ha az előző héten szerepelt)
    "R7" : "celbol generalt parameterek", #ezek módosulhatnak a fázis alapján is
    "R8" : "energia korrekcio", #ha a napi energiaszint alacsony -> csökken az intenzitás
    "R9" : "pihenonap", #ha az előző nap edzett, akkor a mai nap pihenő - szöveges javaslat
    "R10" : "hianyzo gyakorlat jelzese", #ha nincs az adott felteteleknek megfelelő csoport
}

#az első elem előnyben (+2), a második másodlagos (+1)
FAZIS_INTENZITAS = {
    "menstruacio":  ("alacsony",),
    "follikularis": ("magas", "kozepes"),   
    "ovulacio":     ("magas", "kozepes"),
    "lutealis":     ("kozepes", "alacsony"),
}

PONT_ELONY = 2
PONT_MASOD = 1

NAP_FELOSZTAS ={
    "A" : ()
}
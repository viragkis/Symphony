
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

NAP_TIPUSOK = ("edzes", "pihenes", "szabad")

#az első elem előnyben (+2), a második másodlagos (+1)
FAZIS_INTENZITAS = {
    "menstruacio":  ("alacsony",),
    "follikularis": ("magas", "kozepes"),   
    "ovulacio":     ("magas", "kozepes"),
    "lutealis":     ("kozepes", "alacsony"),
}

PONT_ELONY = 2
PONT_MASOD = 1
PONTOK = (PONT_ELONY, PONT_MASOD)

KEDVELTSEG_HATAR =3
ISMETLES_BUNTETES = 1

# hany gyakorlat jut egy izomcsoportra egy edzesen
GYAKORLAT_TARGETENKENT = 2

# R8: ennyi vagy ennel kisebb napi energiaszintnel (1-5 skala) csokken az intenzitas
ENERGIA_ALACSONY = 2

NAP_FELOSZTAS ={
    "A" : ("vall", "mell", "karok", "hat"),
    "B" : ("farizom", "combfeszito", "combhajlito", "vadli"),
    "C" : ("has", "farizom", "mell", "hat", "egesz_test"),
}

# R1: a het napjai sorban; edzes, pihenes, edzes, pihenes, edzes, majd ket szabad nap
UTEMEZES = ("edzes", "pihenes", "edzes", "pihenes", "edzes", "szabad", "szabad")

# az edzesnapok jelei sorrendben (a NAP_FELOSZTAS kulcsai)
EDZESNAP_JELEK = ("A", "B", "C")

ALAP_CEL = "altalanos"

#modosithato
CEL_PARAMETEREK = {
    "fogyas":       {"sorozat": 3, "ismetles": 15, "pihenoido_mp": 30},
    "tomegnoveles": {"sorozat": 3, "ismetles": 8,  "pihenoido_mp": 90},
    "altalanos":    {"sorozat": 3, "ismetles": 12, "pihenoido_mp": 60},
}


# megjelenitesi nevek az indoklasok szovegehez
FAZIS_NEV = {
    "menstruacio": "menstruációs",
    "follikularis": "follikuláris",
    "ovulacio": "ovulációs",
    "lutealis": "luteális",
}
INTENZITAS_NEV = {"alacsony": "alacsony", "kozepes": "közepes", "magas": "magas"}

TARGET_NEV = {
    "vall": "váll",
    "mell": "mell",
    "has": "has",
    "hat": "hát",
    "farizom": "farizom",
    "combfeszito": "combfeszítő",
    "combhajlito": "combhajlító",
    "vadli": "vádli",
    "karok": "karok",
    "egesz_test" : "egész test",
}
CEL_NEV = {"fogyas": "fogyás", "tomegnoveles": "tömegnövelés", "altalanos": "általános"}
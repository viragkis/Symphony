-- ============================================================
-- CycleSync adatbazis-terv (egyszerusitett valtozat)
-- 20 tabla, 7 logikai blokkban
-- Dialektus: PostgreSQL (SERIAL, NUMERIC, BOOLEAN tipusokkal)
--
-- Ez a valtozat 28-rol 20 tablara csokkent a korabbi teljesen
-- normalizalt modellhez kepest. A vagasok:
--   - allergia / felhasznalo_allergia  -> felhasznalo.allergiak mezo
--   - bevasarlo_lista                  -> osszevonva a bevasarlo_tetel-lel
--   - recept_cel                       -> recept.cel_id mezo (1 recept = 1 cel)
--   - ajanlas + visszajelzes           -> egy ajanlas_visszajelzes tabla
--   - tunet / naplo_tunet / visszajelzes_tunet -> szabad szoveges lista mezok
--
-- FONTOS: a gyogyszer_hatas tabla szandekosan MARADT kulon,
-- mert egy gyogyszernek tobb, sulyozott hormonalis hatasa is
-- lehet - ez adja a modell egyik legfontosabb normalizacios
-- erveleset (lasd a dolgozatban a "hova taroljuk a hatast" resz).
-- ============================================================


-- ============================================================
-- 1. BLOKK: Felhasznalo es celok
-- ============================================================

CREATE TABLE felhasznalo (
    id                  SERIAL PRIMARY KEY,
    nev                 VARCHAR(100) NOT NULL,
    email               VARCHAR(150) NOT NULL UNIQUE,
    jelszo_hash         VARCHAR(255) NOT NULL,
    szuletesi_datum     DATE,
    testsuly            NUMERIC(5,2),   -- kg
    magassag            NUMERIC(5,2),   -- cm
    allergiak           VARCHAR(200),   -- vesszovel elvalasztott lista, pl. 'laktoz,glutens'
    regisztracio_datum  DATE NOT NULL DEFAULT CURRENT_DATE
);

CREATE TABLE cel (
    id      SERIAL PRIMARY KEY,
    nev     VARCHAR(50) NOT NULL UNIQUE  -- pl. 'fogyas', 'tomegnoveles', 'karbantartas'
);

CREATE TABLE felhasznalo_cel (
    felhasznalo_id  INT NOT NULL REFERENCES felhasznalo(id) ON DELETE CASCADE,
    cel_id          INT NOT NULL REFERENCES cel(id) ON DELETE CASCADE,
    PRIMARY KEY (felhasznalo_id, cel_id)
);


-- ============================================================
-- 2. BLOKK: Ciklus es napi naplo
-- ============================================================

CREATE TABLE ciklus (
    id              SERIAL PRIMARY KEY,
    felhasznalo_id  INT NOT NULL REFERENCES felhasznalo(id) ON DELETE CASCADE,
    kezdo_datum     DATE NOT NULL,
    zaro_datum      DATE,               -- NULL, amig a kovetkezo ciklus el nem kezdodik
    hossz_nap       INT
);

CREATE TABLE fazis_becsles (
    id              SERIAL PRIMARY KEY,
    felhasznalo_id  INT NOT NULL REFERENCES felhasznalo(id) ON DELETE CASCADE,
    datum           DATE NOT NULL,
    fazis           VARCHAR(20) NOT NULL
                        CHECK (fazis IN ('menstruacio', 'follikularis', 'ovulacio', 'lutealis')),
    bizonyossag     NUMERIC(3,2) CHECK (bizonyossag BETWEEN 0 AND 1),
    UNIQUE (felhasznalo_id, datum)
);

CREATE TABLE napi_bejegyzes (
    id              SERIAL PRIMARY KEY,
    felhasznalo_id  INT NOT NULL REFERENCES felhasznalo(id) ON DELETE CASCADE,
    datum           DATE NOT NULL,
    hangulat        SMALLINT CHECK (hangulat BETWEEN 1 AND 5),
    energiaszint    SMALLINT CHECK (energiaszint BETWEEN 1 AND 5),
    tunetek         VARCHAR(200),   -- vesszovel elvalasztott lista, pl. 'puffadas,fejfajas'
    jegyzet         TEXT,
    UNIQUE (felhasznalo_id, datum)
);


-- ============================================================
-- 3. BLOKK: Gyogyszer es betegseg
-- ============================================================

CREATE TABLE gyogyszer (
    id          SERIAL PRIMARY KEY,
    nev         VARCHAR(100) NOT NULL,
    hatoanyag   VARCHAR(100)
);

CREATE TABLE gyogyszer_hatas (
    id              SERIAL PRIMARY KEY,
    gyogyszer_id    INT NOT NULL REFERENCES gyogyszer(id) ON DELETE CASCADE,
    hormon          VARCHAR(30) NOT NULL,   -- pl. 'osztrogen', 'progeszteron'
    irany           VARCHAR(10) NOT NULL CHECK (irany IN ('novel', 'csokkent')),
    suly            NUMERIC(3,2) CHECK (suly BETWEEN 0 AND 1)
);

CREATE TABLE felhasznalo_gyogyszer (
    id                  SERIAL PRIMARY KEY,
    felhasznalo_id      INT NOT NULL REFERENCES felhasznalo(id) ON DELETE CASCADE,
    gyogyszer_id        INT NOT NULL REFERENCES gyogyszer(id) ON DELETE RESTRICT,
    adagolas            VARCHAR(50),
    gyakorisag          VARCHAR(30),        -- pl. 'napi', 'heti'
    kezdo_datum         DATE NOT NULL,
    veg_datum           DATE,
    emlekezteto_ido     TIME
);

CREATE TABLE betegseg (
    id                  SERIAL PRIMARY KEY,
    felhasznalo_id      INT NOT NULL REFERENCES felhasznalo(id) ON DELETE CASCADE,
    nev                 VARCHAR(100) NOT NULL,
    diagnozis_datum     DATE
);


-- ============================================================
-- 4. BLOKK: Taplalkozas (alapanyag, huto, bevasarlas)
-- ============================================================

CREATE TABLE alapanyag (
    id                  SERIAL PRIMARY KEY,
    nev                 VARCHAR(100) NOT NULL UNIQUE,
    kcal_100g           NUMERIC(6,2),
    feherje_100g        NUMERIC(6,2),
    zsir_100g           NUMERIC(6,2),
    szenhidrat_100g     NUMERIC(6,2),
    alap_mertekegyseg   VARCHAR(10) NOT NULL DEFAULT 'g'
);

CREATE TABLE huto_keszlet (
    id              SERIAL PRIMARY KEY,
    felhasznalo_id  INT NOT NULL REFERENCES felhasznalo(id) ON DELETE CASCADE,
    alapanyag_id    INT NOT NULL REFERENCES alapanyag(id) ON DELETE RESTRICT,
    mennyiseg       NUMERIC(8,2) NOT NULL,
    mertekegyseg    VARCHAR(10) NOT NULL,
    lejarati_datum  DATE
);

-- Osszevonva a korabbi bevasarlo_lista + bevasarlo_tetel part:
-- egy sor = egy tetel, a lista "fejlec" adatai (letrehozas, statusz)
-- soronkent ismetlodnek - ez az ara az egyszerusitesnek.
CREATE TABLE bevasarlo_tetel (
    id                  SERIAL PRIMARY KEY,
    felhasznalo_id      INT NOT NULL REFERENCES felhasznalo(id) ON DELETE CASCADE,
    alapanyag_id        INT NOT NULL REFERENCES alapanyag(id) ON DELETE RESTRICT,
    mennyiseg           NUMERIC(8,2) NOT NULL,
    mertekegyseg        VARCHAR(10) NOT NULL,
    bejelolve           BOOLEAN NOT NULL DEFAULT FALSE,
    letrehozas_datum    DATE NOT NULL DEFAULT CURRENT_DATE,
    statusz             VARCHAR(20) NOT NULL DEFAULT 'nyitott'
                            CHECK (statusz IN ('nyitott', 'lezart'))
);


-- ============================================================
-- 5. BLOKK: Recept
-- ============================================================

CREATE TABLE recept (
    id                  SERIAL PRIMARY KEY,
    nev                 VARCHAR(150) NOT NULL,
    elkeszitesi_ido     INT,        -- perc
    leiras              TEXT,
    fazis               VARCHAR(20)
                            CHECK (fazis IN ('menstruacio', 'follikularis', 'ovulacio', 'lutealis')),
    cel_id              INT REFERENCES cel(id) ON DELETE SET NULL   -- 1 recept = 1 fo cel
);

CREATE TABLE recept_alapanyag (
    recept_id       INT NOT NULL REFERENCES recept(id) ON DELETE CASCADE,
    alapanyag_id    INT NOT NULL REFERENCES alapanyag(id) ON DELETE RESTRICT,
    mennyiseg       NUMERIC(8,2) NOT NULL,
    mertekegyseg    VARCHAR(10) NOT NULL,
    PRIMARY KEY (recept_id, alapanyag_id)
);


-- ============================================================
-- 6. BLOKK: Edzesterv
-- ============================================================
--majd kene egy olyan ami hasonlít a hevy-hez -> izomcsoportok kirajzolasa terheles szerint

CREATE TABLE gyakorlat (
    id          SERIAL PRIMARY KEY,
    nev         VARCHAR(100) NOT NULL,
    leiras      TEXT,
    eszkoz      VARCHAR(100),
    intenzitas  VARCHAR(20) NOT NULL CHECK (intenzitas IN ('alacsony', 'kozepes', 'magas')),
    target      VARCHAR(30) NOT NULL CHECK (target IN ('vall', 'mell', 'has', 'hat', 'farizom',
                                              'combfeszito', 'combhajlito', 'vadli',
                                              'karok', 'egesz_test'))
);

CREATE TABLE edzesterv (
    id                  SERIAL PRIMARY KEY,
    felhasznalo_id      INT NOT NULL REFERENCES felhasznalo(id) ON DELETE CASCADE,
    letrehozas_datum    DATE NOT NULL DEFAULT CURRENT_DATE,
    fazis               VARCHAR(20),
    cel_id              INT REFERENCES cel(id) ON DELETE SET NULL
);

CREATE TABLE edzesterv_gyakorlat (
    edzesterv_id    INT NOT NULL REFERENCES edzesterv(id) ON DELETE CASCADE,
    gyakorlat_id    INT NOT NULL REFERENCES gyakorlat(id) ON DELETE RESTRICT,
    sorrend         INT NOT NULL,
    sorozatok       INT,
    ismetlesek      INT,
    pihenoido_mp    INT,
    PRIMARY KEY (edzesterv_id, sorrend)
);


-- ============================================================
-- 7. BLOKK: Ajanlas/visszajelzes es partner-kapcsolat
-- ============================================================

-- Osszevonva a korabbi ajanlas + visszajelzes tablat: mindig
-- 1:1 par volt, igy egy sorban is elfer. A tunet-visszajelzes
-- (pl. puffadas) itt is szabad szoveges lista mezo lett.
CREATE TABLE ajanlas_visszajelzes (
    id                  SERIAL PRIMARY KEY,
    felhasznalo_id      INT NOT NULL REFERENCES felhasznalo(id) ON DELETE CASCADE,
    tipus               VARCHAR(20) NOT NULL CHECK (tipus IN ('recept', 'edzesterv')),
    elem_id             INT NOT NULL,   -- recept.id vagy edzesterv.id, tipus szerint (nem valodi FK)
    datum               DATE NOT NULL DEFAULT CURRENT_DATE,
    ertekeles           VARCHAR(20) CHECK (ertekeles IN ('tetszik', 'nem_tetszik')),
    tunet_visszajelzes  VARCHAR(200)    -- pl. 'puffadas,fejfajas'
);

CREATE TABLE partner_kapcsolat (
    id                      SERIAL PRIMARY KEY,
    felhasznalo_id          INT NOT NULL REFERENCES felhasznalo(id) ON DELETE CASCADE,
    partner_felhasznalo_id  INT NOT NULL REFERENCES felhasznalo(id) ON DELETE CASCADE,
    statusz                 VARCHAR(20) NOT NULL DEFAULT 'meghivott'
                                CHECK (statusz IN ('meghivott', 'elfogadott', 'elutasitva')),
    megosztott_adatkor      VARCHAR(200),   -- pl. 'fazis,tunetek,hangulat'
    letrehozas_datum        DATE NOT NULL DEFAULT CURRENT_DATE,
    CHECK (felhasznalo_id <> partner_felhasznalo_id)
);


-- ============================================================
-- Indexek a leggyakoribb lekerdezesekhez
-- ============================================================

CREATE INDEX idx_ciklus_felhasznalo        ON ciklus(felhasznalo_id);
CREATE INDEX idx_napi_bejegyzes_felh_dat   ON napi_bejegyzes(felhasznalo_id, datum);
CREATE INDEX idx_fazis_becsles_felh_dat    ON fazis_becsles(felhasznalo_id, datum);
CREATE INDEX idx_huto_keszlet_felhasznalo  ON huto_keszlet(felhasznalo_id);
CREATE INDEX idx_ajanlas_visszajelzes_felh ON ajanlas_visszajelzes(felhasznalo_id);
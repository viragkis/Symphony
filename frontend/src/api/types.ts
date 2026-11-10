//backend pydantic shema - typescript
//A Decimal mezok szovegkent erkeznek ("62.50"), datumok is szovegek
export interface Felhasznalo {
  id: number
  nev: string
  email: string
  szuletesi_datum: string | null
  testsuly: string | null
  magassag: string | null
  allergiak: string | null
  eszkozok: string | null
  regisztracio_datum: string
}

//FelhasznaloPublic
export interface RegisztraciosAdat {
  nev: string
  email: string
  jelszo: string
}

// A backend FazisReszletek semaja (GET /api/fazis)
export interface FazisReszletek {
  datum: string
  fazis: FazisKulcs
  ciklus_nap: number
  ciklus_hossz: number
  kovetkezo_fazis: FazisKulcs
  napok_a_kovetkezoig: number
  szakaszok : Szakasz[]
}
export interface Szakasz {
  fazis: FazisKulcs
  kezdo_nap: number
  hossz: number
}

export type FazisKulcs = 'menstruacio' | 'follikularis' | 'ovulacio' | 'lutealis'

// A backend napi bejegyzes semaja (/api/naplo)
export interface NapiBejegyzes {
  id: number
  datum: string
  hangulat: number | null
  energiaszint: number | null
  tunetek: string | null
  jegyzet: string | null
}

/** Amit a mentesnel kuldunk: az ures mezok null-lak lesznek. */
export interface NapiAdat {
  hangulat: number | null
  energiaszint: number | null
  tunetek: string | null
  jegyzet: string | null
}

// A backend RiportPublic semaja (GET /api/riport)
export interface Het {
  sorszam: number
  kezdet: string
  atlag_energia: number | null
  fazis: FazisKulcs | null
  bejegyzesek: number
}

export interface Tunet {
  nev: string
  db: number
}

export interface TervKovetes {
  generalt: number
  elvegzett: number
  szazalek: number | null
}

export interface Riport {
  tol: string
  ig: string
  hetek: Het[]
  atlag_ciklushossz: number | null
  ciklusok_szama: number
  tunetek: Tunet[]
  terv_kovetes: TervKovetes
}

// A backend ciklus-semaja (/api/ciklus)
export interface Ciklus {
  id: number
  kezdo_datum: string
  zaro_datum: string | null
  hossz_nap: number | null
  verzes_nap: number | null
}

export interface Cel {
  id: number
  nev: string
}

export type Ertekeles = 'tetszik' | 'nem_tetszik'

export interface EdzestervGyakorlat {
  sorrend: number
  gyakorlat_id: number
  nev: string
  leiras: string | null
  eszkoz: string | null
  intenzitas: string
  target: string
  sorozatok: number | null
  ismetlesek: number | null
  pihenoido_mp: number | null
  elvegzett: boolean
  ertekeles: Ertekeles | null
}

export interface Edzesterv {
  id: number
  letrehozas_datum: string
  fazis: FazisKulcs | null
  cel: string | null
  elvegzett: boolean // akkor igaz, ha minden gyakorlat elvegzett
  gyakorlatok: EdzestervGyakorlat[]
}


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
  regisztracio_datum: string
}

//FelhasznaloPublic
export interface RegisztraciosAdat {
  nev: string
  email: string
  jelszo: string
}
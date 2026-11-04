import { ref } from 'vue'
import { defineStore } from 'pinia'

import { api, ApiError, felhasznaloiUzenet } from '@/api/client'
import type { FazisReszletek } from '@/api/types'
import { maiDatum } from '@/utils/datum'

/** toltes: kerdezzuk a szervert; nincs_ciklus: meg nincs adat; lejart: a ciklus
 *  tul hosszu (valoszinuleg uj kezdodott); hiba: szerverhiba; kesz: van adat */
export type FazisAllapot = 'toltes' | 'nincs_ciklus' | 'lejart' | 'hiba' | 'kesz'

export const useFazisStore = defineStore('fazis', () => {
  const allapot = ref<FazisAllapot>('toltes')
  const adat = ref<FazisReszletek | null>(null)
  const uzenet = ref('')

  async function betoltes() {
    allapot.value = 'toltes'
    try {
      // a datumot mi kuldjuk (helyi ido), nem a szerver "ma"-ja
      adat.value = await api.get<FazisReszletek>(`/api/fazis?datum=${maiDatum()}`)
      allapot.value = 'kesz'
    } catch (hiba) {
      adat.value = null
      if (hiba instanceof ApiError && hiba.status === 404) {
        allapot.value = 'nincs_ciklus'
      } else if (hiba instanceof ApiError && hiba.status === 422) {
        allapot.value = 'lejart'
      } else {
        allapot.value = 'hiba'
        uzenet.value = felhasznaloiUzenet(hiba)
      }
    }
  }

  /** Uj ciklus kezdetenek mentese, majd a fazis ujratoltese. */
  async function ciklusKezdete(kezdoDatum: string) {
    await api.post('/api/ciklus', { kezdo_datum: kezdoDatum })
    await betoltes()
  }

  return { allapot, adat, uzenet, betoltes, ciklusKezdete }
})
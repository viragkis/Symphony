import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import { api, ApiError } from '@/api/client'
import type { Edzesterv, Ertekeles } from '@/api/types'
import { maiDatum } from '@/utils/datum'

/** toltes: kerdezzuk a szervert; nincs_ciklus: meg nincs ciklus-adat; lejart: a ciklus
 *  tul regi (valoszinuleg uj kezdodott); nincs_gyakorlat: a fazishoz es az eszkozokhoz nincs
 *  gyakorlat; hiba: szerverhiba; kesz: van edzes */
export type EdzestervAllapot =
  | 'toltes'
  | 'nincs_ciklus'
  | 'lejart'
  | 'nincs_gyakorlat'
  | 'hiba'
  | 'kesz'

export const useEdzestervStore = defineStore('edzesterv', () => {
  const allapot = ref<EdzestervAllapot>('toltes')
  const adat = ref<Edzesterv | null>(null)
  const mentesHiba = ref(false)
  const uzenet = ref('') // 409 eseten a szerver szovege (pihenonap / szabad nap / nincs gyakorlat)

  async function betoltes() {
    allapot.value = 'toltes'
    mentesHiba.value = false
    try {
      // ha maira meg nincs terv, a szerver osszealitja; a datumot mi kuldjuk (helyi ido)
      adat.value = await api.get<Edzesterv>(`/api/edzesterv/mai?datum=${maiDatum()}`)
      allapot.value = 'kesz'
    } catch (hiba) {
      adat.value = null
      const statusz = hiba instanceof ApiError ? hiba.status : 0
      if (statusz === 404) allapot.value = 'nincs_ciklus'
      else if (statusz === 422) allapot.value = 'lejart'
      else if (statusz === 409) {
        allapot.value = 'nincs_gyakorlat'
        uzenet.value = hiba instanceof ApiError ? hiba.message : ''
      }
      else allapot.value = 'hiba'
    }
  }

  const elvegzettDarab = computed(() => adat.value?.gyakorlatok.filter((g) => g.elvegzett).length ?? 0)
  /** a terv akkor kesz, ha minden gyakorlata elvegzett */
  const kesz = computed(
    () => !!adat.value && adat.value.gyakorlatok.length > 0 && elvegzettDarab.value === adat.value.gyakorlatok.length,
  )

  /** Egy gyakorlat elvegzettnek jeloles / visszavonas. A jelolonegyzet azonnal atvalt, ha a
   *  mentes nem sikerul, visszaallitjuk.  */
  async function gyakorlatJeloles(sorrend: number, elvegzett: boolean) {
    const terv = adat.value
    const gyakorlat = terv?.gyakorlatok.find((g) => g.sorrend === sorrend)
    if (!terv || !gyakorlat) return
    const elozo = gyakorlat.elvegzett
    mentesHiba.value = false
    gyakorlat.elvegzett = elvegzett
    try {
      await api.patch(`/api/edzesterv/${terv.id}/gyakorlatok/${sorrend}`, { elvegzett })
    } catch {
      gyakorlat.elvegzett = elozo
      mentesHiba.value = true
    }
  }

    /** Tetszik / nem tetszik visszajelzes. Ugyanazt ujra megnyomva torlodik. Azonnal valt,
   *  hiba eseten visszaall. A KOVETKEZO tervek osszeallitasat befolyasolja, a maira nincs hatassal. */
  async function gyakorlatErtekeles(sorrend: number, ertek: Ertekeles) {
    const terv = adat.value
    const gyakorlat = terv?.gyakorlatok.find((g) => g.sorrend === sorrend)
    if (!terv || !gyakorlat) return
    const elozo = gyakorlat.ertekeles
    const uj = elozo === ertek ? null : ertek
    mentesHiba.value = false
    gyakorlat.ertekeles = uj
    try {
      await api.patch(`/api/edzesterv/${terv.id}/gyakorlatok/${sorrend}`, { ertekeles: uj })
    } catch {
      gyakorlat.ertekeles = elozo
      mentesHiba.value = true
    }
  }

  return { allapot, adat, mentesHiba, uzenet,elvegzettDarab, kesz, betoltes, gyakorlatJeloles, gyakorlatErtekeles }
})
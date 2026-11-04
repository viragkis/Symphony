import { ref } from 'vue'
import { defineStore } from 'pinia'

import { api } from '@/api/client'
import type { NapiAdat, NapiBejegyzes } from '@/api/types'
import { maiDatum } from '@/utils/datum'

export const useNaploStore = defineStore('naplo', () => {
  const bejegyzes = ref<NapiBejegyzes | null>(null)

  /** A mai bejegyzes lekerdezese (a lista legfeljebb egy elemu). */
  async function betoltes() {
    const ma = maiDatum()
    const lista = await api.get<NapiBejegyzes[]>('/api/naplo?tol=${ma}&ig=${ma}')
    bejegyzes.value = lista[0] ?? null
  }

  /** Van mar mai bejegyzes -> modositjuk (PATCH), nincs -> ujat hozunk letre (POST). */
  async function mentes(adat: NapiAdat) {
    if (bejegyzes.value) {
      bejegyzes.value = await api.patch<NapiBejegyzes>('/api/naplo/${bejegyzes.value.id}', adat)
    } else {
      bejegyzes.value = await api.post<NapiBejegyzes>('/api/naplo', { ...adat, datum: maiDatum() })
    }
  }

  return { bejegyzes, betoltes, mentes }
})
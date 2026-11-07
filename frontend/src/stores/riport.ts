import { ref } from 'vue'
import { defineStore } from 'pinia'

import { api } from '@/api/client'
import type { Riport } from '@/api/types'
import { maiDatum } from '@/utils/datum'

export type RiportAllapot = 'toltes' | 'kesz' | 'hiba'

export const useRiportStore = defineStore('riport', () => {
  const allapot = ref<RiportAllapot>('toltes')
  const adat = ref<Riport | null>(null)

  async function betoltes() {
    allapot.value = 'toltes'
    try {
        adat.value = await api.get<Riport>(`/api/riport?ig=${maiDatum()}`)
        allapot.value = 'kesz'
    } catch {
        adat.value = null
        allapot.value = 'hiba'
    }
  }

  return { allapot, adat, betoltes }
})
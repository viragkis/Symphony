import { ref } from 'vue'
import { defineStore } from 'pinia'

import { api } from '@/api/client'
import type { Ciklus } from '@/api/types'

export const useCiklusokStore = defineStore('ciklusok', () => {
  // a legfrissebb ciklus elol
  const lista = ref<Ciklus[]>([])

  async function betoltes() {
    const adat = await api.get<Ciklus[]>('/api/ciklus')
    lista.value = [...adat].sort((a, b) => b.kezdo_datum.localeCompare(a.kezdo_datum))
  }

  // a szerver a szomszedos ciklusok hosszat is ujraszamolja, ezert mentes utan
  // az egesz listat ujra lekerdezzuk
  async function letrehozas(kezdoDatum: string, verzesNap : number | null) {
    await api.post('/api/ciklus', { kezdo_datum: kezdoDatum, verzes_nap : verzesNap })
    await betoltes()
  }

  async function modositas(id: number, kezdoDatum: string, verzesNap : number | null) {
    await api.patch(`/api/ciklus/${id}`, { kezdo_datum: kezdoDatum, verzes_nap : verzesNap })
    await betoltes()
  }

  async function torles(id: number) {
    await api.delete(`/api/ciklus/${id}`)
    await betoltes()
  }

  return { lista, betoltes, letrehozas, modositas, torles }
})
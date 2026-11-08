<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'

import { api } from '@/api/client'
import type { Cel } from '@/api/types'
import { useAuthStore } from '@/stores/auth'
import { CEL_INFO, ESZKOZOK } from '@/utils/profil'

const auth = useAuthStore()

// a celok a CEL_INFO sorrendjeben jelennek meg (nem abc-sorrendben)
const SORREND = Object.keys(CEL_INFO)

const celok = ref<Cel[]>([])
const valasztottCel = ref<number | null>(null)
const eszkozok = ref<string[]>([])

const betoltve = ref(false)
const betoltesHiba = ref(false)
const kuldes = ref(false)
const uzenet = ref('')
const hiba = ref('')

onMounted(async () => {
  try {
    const [osszes, sajat] = await Promise.all([
      api.get<Cel[]>('/api/celok'),
      api.get<Cel[]>('/api/auth/me/celok'),
    ])
    celok.value = [...osszes].sort((a, b) => SORREND.indexOf(a.nev) - SORREND.indexOf(b.nev))
    valasztottCel.value = sajat[0]?.id ?? null
    eszkozok.value = (auth.user?.eszkozok ?? '').split(',').filter(Boolean)
  } catch {
    betoltesHiba.value = true
  }
  betoltve.value = true
})

async function mentes() {
  kuldes.value = true
  uzenet.value = ''
  hiba.value = ''
  try {
    await auth.eszkozokMentese(eszkozok.value.length ? eszkozok.value.join(',') : null)
    await api.put('/api/auth/me/celok', {
      cel_idk: valasztottCel.value === null ? [] : [valasztottCel.value],
    })
    uzenet.value = 'Elmentve'
  } catch {
    hiba.value = 'Nem sikerült menteni, próbáld újra'
  } finally {
    kuldes.value = false
  }
}
</script>

<template>
  <section class="oldal">
    <header>
      <RouterLink to="/" class="vissza">‹ Vissza</RouterLink>
      <h1>Profil</h1>
      <p class="oldal__szoveg">
        Ezek alapján állítjuk össze a mozgásterved: milyen eszközöd van, és mi a célod.
      </p>
    </header>

    <p v-if="!betoltve" class="oldal__szoveg">Betöltés…</p>
    <p v-else-if="betoltesHiba" class="oldal__szoveg">A profil most nem tölthető be.</p>

    <form v-else class="urlap" novalidate @submit.prevent="mentes">
      <fieldset class="kartya csoport">
        <legend>Célom</legend>
        <label
          v-for="c in celok"
          :key="c.id"
          class="valasztas"
          :class="{ 'valasztas--aktiv': valasztottCel === c.id }"
        >
          <input v-model="valasztottCel" class="valasztas__input" type="radio" name="cel" :value="c.id" />
          <span class="valasztas__nev">{{ CEL_INFO[c.nev]?.nev ?? c.nev }}</span>
          <span v-if="CEL_INFO[c.nev]" class="valasztas__leiras">{{ CEL_INFO[c.nev]?.leiras }}</span>
        </label>
      </fieldset>

      <fieldset class="kartya csoport">
        <legend>Eszközeim</legend>
        <label
          v-for="e in ESZKOZOK"
          :key="e.kulcs"
          class="valasztas"
          :class="{ 'valasztas--aktiv': eszkozok.includes(e.kulcs) }"
        >
          <input v-model="eszkozok" class="valasztas__input" type="checkbox" :value="e.kulcs" />
          <span class="valasztas__nev">{{ e.nev }}</span>
        </label>
        <p class="oldal__szoveg">
          Ha egyiket sem jelölöd be, csak saját testsúllyal végezhető gyakorlatokat ajánlunk.
        </p>
      </fieldset>

      <p v-if="hiba" class="hiba" role="alert">{{ hiba }}</p>
      <p v-if="uzenet" class="siker" role="status">{{ uzenet }}</p>

      <button class="gomb" type="submit" :disabled="kuldes">
        {{ kuldes ? 'Mentés…' : 'Mentés' }}
      </button>
    </form>
  </section>
</template>

<style scoped>
.oldal {
  display: grid;
  gap: 20px;
}
.vissza {
  display: inline-block;
  margin-bottom: 12px;
}
.oldal__szoveg {
  margin-top: 8px;
  color: var(--c-muted);
}
.urlap {
  display: grid;
  gap: 16px;
}
.csoport {
  display: grid;
  gap: 10px;
  margin: 0;
  border: 0;
}
.csoport legend {
  float: left; /* a legend a fieldset grid-jen belul maradjon */
  width: 100%;
  margin-bottom: 10px;
  padding: 0;
  font-family: var(--font-display);
  font-size: 20px;
  font-weight: 600;
}
.valasztas {
  position: relative;
  display: grid;
  gap: 2px;
  padding: 14px 16px 14px 48px;
  border: 1.5px solid var(--c-line);
  border-radius: var(--radius-control);
  cursor: pointer;
}
.valasztas--aktiv {
  border-color: var(--c-primary);
  background: var(--c-blush);
}
.valasztas:has(.valasztas__input:focus-visible) {
  outline: 3px solid color-mix(in srgb, var(--c-primary) 45%, white);
  outline-offset: 2px;
}
.valasztas__input {
  position: absolute;
  top: 16px;
  left: 16px;
  width: 20px;
  height: 20px;
  margin: 0;
  accent-color: var(--c-primary);
}
.valasztas__nev {
  font-weight: 700;
}
.valasztas__leiras {
  color: var(--c-muted);
  font-size: 14px;
}
.hiba {
  color: var(--c-error);
  font-size: 14px;
}
.siker {
  color: var(--c-primary);
  font-size: 14px;
  font-weight: 600;
}
</style>
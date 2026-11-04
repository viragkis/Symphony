<script setup lang="ts">
import { ref, watch } from 'vue'

import { ApiError, felhasznaloiUzenet } from '@/api/client'
import ErtekSkala from '@/components/ErtekSkala.vue'
import { useNaploStore } from '@/stores/naplo'

const TUNETEK = [
  'Fejfájás',
  'Hasgörcs',
  'Puffadás',
  'Fáradtság',
  'Hátfájás',
  'Hangulatingadozás',
  'Étvágyváltozás',
  'Pattanás',
  'Édesség-vágy'
]

const naplo = useNaploStore()

const hangulat = ref<number | null>(null)
const energia = ref<number | null>(null)
const kivalasztott = ref<string[]>([])
const jegyzet = ref('')

const hiba = ref('')
const elmentve = ref(false)
const kuldes = ref(false)

// a mar elmentett mai bejegyzes betoltese az urlapba
watch(
  () => naplo.bejegyzes,
  (b) => {
    hangulat.value = b?.hangulat ?? null
    energia.value = b?.energiaszint ?? null
    kivalasztott.value = b?.tunetek ? b.tunetek.split(', ').filter(Boolean) : []
    jegyzet.value = b?.jegyzet ?? ''
  },
  { immediate: true },
)

function tunetValtas(tunet: string) {
  elmentve.value = false
  kivalasztott.value = kivalasztott.value.includes(tunet)
    ? kivalasztott.value.filter((t) => t !== tunet)
    : [...kivalasztott.value, tunet]
}

async function mentes() {
  hiba.value = ''
  const szoveg = jegyzet.value.trim()
  if (hangulat.value === null && energia.value === null && !kivalasztott.value.length && !szoveg) {
    hiba.value = 'Adj meg legalább egy dolgot a mentéshez'
    return
  }
  kuldes.value = true
  try {
    await naplo.mentes({
      hangulat: hangulat.value,
      energiaszint: energia.value,
      tunetek: kivalasztott.value.length ? kivalasztott.value.join(', ') : null,
      jegyzet: szoveg || null,
    })
    elmentve.value = true
  } catch (e) {
    hiba.value =
      e instanceof ApiError && e.status === 409
        ? 'Mára már van bejegyzésed, frissítsd az oldalt'
        : felhasznaloiUzenet(e)
  } finally {
    kuldes.value = false
  }
}
</script>

<template>
  <form class="kartya urlap" novalidate @submit.prevent="mentes" @input="elmentve = false">
    <h2>Hogy érzed magad ma?</h2>

    <ErtekSkala v-model="hangulat" felirat="Hangulat" also="Rossz" felso="Kiváló" />
    <ErtekSkala v-model="energia" felirat="Energiaszint" also="Fáradt" felso="Energikus" />

    <div class="tunetek">
      <p class="tunetek__felirat">Tünetek</p>
      <div class="tunetek__lista">
        <button
          v-for="t in TUNETEK"
          :key="t"
          type="button"
          class="tunet"
          :class="{ 'tunet--aktiv': kivalasztott.includes(t) }"
          :aria-pressed="kivalasztott.includes(t)"
          @click="tunetValtas(t)"
        >
          {{ t }}
        </button>
      </div>
    </div>

    <label class="jegyzet">
      <span class="jegyzet__felirat">Jegyzet</span>
      <textarea v-model="jegyzet" class="jegyzet__mezo" rows="3" maxlength="500"></textarea>
    </label>

    <p v-if="hiba" class="urlap__hiba" role="alert">{{ hiba }}</p>
    <p v-else-if="elmentve" class="urlap__siker" role="status">Elmentve ✓</p>

    <button class="gomb" type="submit" :disabled="kuldes">
      {{ kuldes ? 'Mentés…' : naplo.bejegyzes ? 'Frissítés' : 'Mentés' }}
    </button>
  </form>
</template>

<style scoped>
.urlap {
  display: grid;
  gap: 20px;
}
.tunetek__felirat,
.jegyzet__felirat {
  font-size: 14px;
  font-weight: 600;
}
.tunetek {
  display: grid;
  gap: 8px;
}
.tunetek__lista {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.tunet {
  min-height: 40px;
  padding: 0 14px;
  border: 1.5px solid var(--c-line);
  border-radius: 999px;
  background: var(--c-bg);
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
}
.tunet--aktiv {
  border-color: var(--c-primary);
  background: var(--c-blush);
  color: var(--c-primary);
}
.jegyzet {
  display: grid;
  gap: 6px;
}
.jegyzet__mezo {
  padding: 12px 16px;
  border: 1.5px solid var(--c-line);
  border-radius: var(--radius-control);
  background: var(--c-bg);
  resize: vertical;
}
.jegyzet__mezo:focus {
  border-color: var(--c-primary);
  outline: none;
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--c-primary) 20%, transparent);
}
.urlap__hiba {
  padding: 12px 14px;
  border-radius: 12px;
  background: var(--c-error-bg);
  color: var(--c-error);
  font-size: 14px;
}
.urlap__siker {
  color: var(--c-primary);
  font-size: 14px;
  font-weight: 700;
}
</style>
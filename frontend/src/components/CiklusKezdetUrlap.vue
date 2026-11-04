<script setup lang="ts">
import { ref } from 'vue'

import { ApiError } from '@/api/client'
import TextField from '@/components/TextField.vue'
import { useFazisStore } from '@/stores/fazis'
import { maiDatum } from '@/utils/datum'

defineProps<{ cim: string; szoveg: string }>()

const fazis = useFazisStore()
const datum = ref(maiDatum())
const hiba = ref('')
const kuldes = ref(false)

async function mentes() {
  hiba.value = ''
  if (!datum.value) {
    hiba.value = 'Válaszd ki a dátumot'
    return
  }
  if (datum.value > maiDatum()) {
    hiba.value = 'A dátum nem lehet a jövőben'
    return
  }
  kuldes.value = true
  try {
    await fazis.ciklusKezdete(datum.value)
  } catch (e) {
    hiba.value =
      e instanceof ApiError && e.status === 422
        ? 'Ellenőrizd a megadott dátumot'
        : 'Nem sikerült menteni, próbáld újra'
  } finally {
    kuldes.value = false
  }
}
</script>

<template>
  <form class="kartya urlap" novalidate @submit.prevent="mentes">
    <h2>{{ cim }}</h2>
    <p class="urlap__szoveg">{{ szoveg }}</p>
    <TextField v-model="datum" felirat="Első nap" type="date" />
    <p v-if="hiba" class="urlap__hiba" role="alert">{{ hiba }}</p>
    <button class="gomb" type="submit" :disabled="kuldes">
      {{ kuldes ? 'Mentés…' : 'Mentés' }}
    </button>
  </form>
</template>

<style scoped>
.urlap {
  display: grid;
  gap: 16px;
}
.urlap__szoveg {
  color: var(--c-muted);
}
.urlap__hiba {
  padding: 12px 14px;
  border-radius: 12px;
  background: var(--c-error-bg);
  color: var(--c-error);
  font-size: 14px;
}
</style>
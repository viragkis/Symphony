<script setup lang="ts">
import { computed } from 'vue'

import type { Szakasz } from '@/api/types'
import { FAZIS_INFO } from '@/utils/fazisok'

const props = defineProps<{
  szakaszok: Szakasz[]
  nap: number
}>()

const SUGAR = 88
const KORFOGAT = 2 * Math.PI * SUGAR
const KOZ = 3 // a szakaszok kozotti res (px, a 200-as nezetben)

const osszes = computed(() => props.szakaszok.reduce((osszeg, sz) => osszeg + sz.hossz, 0))

// minden szakasz egy kor-iv: a "dasharray" a lathato hossz, a "dashoffset" a kezdopont, nem oszt 0val
const ivek = computed(() =>
  osszes.value === 0
    ? []
    : props.szakaszok.map((sz) => ({
        kulcs: sz.fazis,
        szin: FAZIS_INFO[sz.fazis].szin,
        hossz: Math.max((sz.hossz / osszes.value) * KORFOGAT - KOZ, 0),
        eltolas: -((sz.kezdo_nap - 1) / osszes.value) * KORFOGAT,
      })),
)

// a jelolo a mai nap kozepen all; a gyurut ugy forgatjuk, hogy a jelolo mindig felul legyen
const arany = computed(() => Math.min(Math.max((props.nap - 0.5) / osszes.value, 0), 1))
const forgatas = computed(() => `rotate(${-90 - arany.value * 360}deg)`)
</script>

<template>
  <div class="gyuru">
    <svg
      viewBox="0 0 200 200"
      class="gyuru__svg"
      :style="{ transform: forgatas }"
      aria-hidden="true"
    >
      <circle class="gyuru__sin" cx="100" cy="100" :r="SUGAR" />
      <circle
        v-for="iv in ivek"
        :key="iv.kulcs"
        class="gyuru__iv"
        cx="100"
        cy="100"
        :r="SUGAR"
        :stroke="iv.szin"
        :stroke-dasharray="`${iv.hossz} ${KORFOGAT}`"
        :stroke-dashoffset="iv.eltolas"
      />
    </svg>
    <span v-if="osszes > 0" class="gyuru__jelolo" aria-hidden="true"></span>
    <div class="gyuru__kozep">
      <slot />
    </div>
  </div>
</template>

<style scoped>
.gyuru {
  position: relative;
  width: min(100%, 320px);
  margin: 0 auto;
}
.gyuru__svg {
  display: block;
  width: 100%;
  transition: transform 0.7s ease;
}
.gyuru__iv {
  fill: none;
  stroke-width: 14;
}
.gyuru__sin {
  fill: none;
  stroke-width: 14;
}
.gyuru__sin {
  stroke: var(--c-line);
}
.gyuru__jelolo {
  position: absolute;
  top: 6%;
  left: 50%;
  width: 22px;
  height: 22px;
  transform: translate(-50%, -50%);
  border: 5px solid var(--c-primary);
  border-radius: 50%;
  background: #fff;
  box-shadow: 0 2px 8px rgb(70 25 87 / 25%);
}
.gyuru__kozep {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
}
</style>
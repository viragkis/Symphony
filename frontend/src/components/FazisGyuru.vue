<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  nap: number
  hossz: number
  szin: string
}>()

const SUGAR = 88
const KORFOGAT = 2 * Math.PI * SUGAR

// a kitoltott resz aranya; ha a ciklus kesik (nap > hossz), a gyuru tele marad
const aranyBeallitva = computed(() => Math.min(Math.max(props.nap / props.hossz, 0), 1))
const kitoltes = computed(() => `${aranyBeallitva.value * KORFOGAT} ${KORFOGAT}`)
</script>

<template>
  <div class="gyuru" role="img" :aria-label="`A ciklus ${nap}. napja, ${hossz} napból`">
    <svg viewBox="0 0 200 200" class="gyuru__svg" aria-hidden="true">
      <circle class="gyuru__sin" cx="100" cy="100" :r="SUGAR" />
      <circle
        class="gyuru__ertek"
        cx="100"
        cy="100"
        :r="SUGAR"
        :stroke="szin"
        :stroke-dasharray="kitoltes"
      />
    </svg>
    <div class="gyuru__kozep">
      <span class="gyuru__felirat">Ciklus napja</span>
      <span class="gyuru__nap">{{ nap }}</span>
      <span class="gyuru__hossz">{{ hossz }} napból</span>
    </div>
  </div>
</template>

<style scoped>
.gyuru {
  position: relative;
  width: 220px;
  margin: 0 auto;
}
.gyuru__svg {
  display: block;
  width: 100%;
  transform: rotate(-90deg);
}
.gyuru__sin,
.gyuru__ertek {
  fill: none;
  stroke-width: 14;
}
.gyuru__sin {
  stroke: var(--c-line);
}
.gyuru__ertek {
  stroke-linecap: round;
  transition: stroke-dasharray 0.6s ease;
}
.gyuru__kozep {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}
.gyuru__felirat,
.gyuru__hossz {
  color: var(--c-muted);
  font-size: 13px;
  font-weight: 600;
}
.gyuru__nap {
  font-family: var(--font-display);
  font-size: 64px;
  font-weight: 600;
  line-height: 1;
}
</style>
<script setup lang="ts">
import { computed } from 'vue'

import type { Het } from '@/api/types'
import { FAZIS_INFO } from '@/utils/fazisok'

const props = defineProps<{ hetek: Het[] }>()

const LEGNAGYOBB = 5 // az energiaszint 1-5 kozotti

const oszlopok = computed(() =>
  props.hetek.map((h) => {
    const atlag = h.atlag_energia
    const fazis = h.fazis ? FAZIS_INFO[h.fazis].nev : null
    return {
      sorszam: h.sorszam,
      // az oszlop magassaga a tartomany szazaleka (nincs adat -> nincs oszlop)
      magassag: atlag === null ? 0 : (atlag / LEGNAGYOBB) * 100,
      // minden oszlop a het uralkodo fazisanak szinet kapja
      szin: h.fazis ? FAZIS_INFO[h.fazis].szin : 'var(--c-line)',
      leiras:
        atlag === null
          ? `${h.sorszam}. hét: nincs adat`
          : `${h.sorszam}. hét: energiaszint ${atlag}${fazis ? `, ${fazis}` : ''}`,
    }
  }),
)
</script>

<template>
  <ol class="diagram">
    <li v-for="o in oszlopok" :key="o.sorszam" class="het" :title="o.leiras">
        <div class="het__sav">
            <div class="het__oszlop" :style="{ height: `${o.magassag}%`, background: o.szin }"></div>
        </div>
        <span class="het__felirat" aria-hidden="true">{{ o.sorszam }}.h</span>
        <span class="csak-olvaso">{{ o.leiras }}</span>
    </li>
  </ol>
</template>

<style scoped>
.diagram {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 12px;
  height: 180px;
  margin: 0;
  padding: 0;
  list-style: none;
}
.het {
  display: grid;
  grid-template-rows: 1fr auto;
  gap: 10px;
  min-width: 0;
}
.het__sav {
  display: flex;
  align-items: flex-end;
  justify-content: center;
}
.het__oszlop {
  width: 100%;
  max-width: 38px;
  border-radius: 10px;
  transition: height 0.6s ease;
}
.het__felirat {
  color: var(--c-muted);
  font-size: 12px;
  font-weight: 600;
  text-align: center;
}
/* kepernyoolvasonak szant szoveg, amely vizualisan nem latszik */
.csak-olvaso {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
}
</style>
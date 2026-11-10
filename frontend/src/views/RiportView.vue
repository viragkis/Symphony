<script setup lang="ts">
import { computed, onMounted } from 'vue'

import HetiEnergiaDiagram from '@/components/HetiEnergiaDiagram.vue'
import { useRiportStore } from '@/stores/riport'

const riport = useRiportStore()

const honap = (() => {
  const nev = new Date().toLocaleDateString('hu-HU', { month: 'long' })
  return nev.charAt(0).toUpperCase() + nev.slice(1)
})()

const alcim = computed(() => {
  const n = riport.adat?.ciklusok_szama ?? 0
  return n > 0 ? `${honap} — ${n}. ciklus a Symphony-val` : honap
})

// a diagram csak akkor mutat ertelmes adatot, ha legalabb egy hétről van bejegyzés
const vanAdat = computed(() => riport.adat?.hetek.some((h) => h.atlag_energia !== null) ?? false)

const ciklushossz = computed(() => {
  const h = riport.adat?.atlag_ciklushossz
  return h == null ? '–' : h.toLocaleString('hu-HU', { minimumFractionDigits: 1 })
})
// a tervbe kerult gyakorlatok hany szazalekat pipalta ki (utolso 30 nap)
const tervKovetes = computed(() => {
  const sz = riport.adat?.terv_kovetes.szazalek
  return sz == null ? '–' : `${sz}%`
})

onMounted(() => riport.betoltes())
</script>

<template>
    <section class="oldal">
        <header>
            <h1>Havi áttekintés</h1>
            <p class="oldal__alcim">{{ alcim }}</p>
        </header>
        <p v-if="riport.allapot === 'toltes'" class="oldal__uzenet">Betöltés…</p>

        <div v-else-if="riport.allapot === 'hiba'" class="kartya">
            <p>A riport most nem tölthető be.</p>
            <button class="gomb gomb--silent" type="button" @click="riport.betoltes()">
            Újrapróbálom
            </button>
        </div>

        <template v-else-if="riport.adat">
            <article class="kartya">
                <div class="kartya__fej">
                    <h2>Energiaszint / hét</h2>
                    <span class="kartya__jegyzet">{{ riport.adat.hetek.length }} hét</span>
                </div>
                <HetiEnergiaDiagram v-if="vanAdat" :hetek="riport.adat.hetek" />
                <p v-else class="oldal__uzenet">
                    Még nincs elég adat. Töltsd ki a napi bejegyzést a Kezdőlapon, és itt megjelenik az
                    energiaszinted alakulása.
                </p>
            </article>

            <div class="szamok">
                <div class="kartya szam">
                    <span class="szam__ertek">{{ ciklushossz }}</span>
                    <span class="szam__felirat">Átlag ciklushossz</span>
                </div>
                <div class="kartya szam">
                    <span class="szam__ertek">{{ tervKovetes }}</span>
                    <span class="szam__felirat">Terv-követés</span>
                </div>
            </div>

            <article class="kartya">
                <h2 class="kartya__cim">Leggyakoribb tünetek</h2>
                <ul v-if="riport.adat.tunetek.length" class="tunetek">
                    <li v-for="t in riport.adat.tunetek" :key="t.nev" class="tunet">{{ t.nev }}</li>
                </ul>
                <p v-else class="oldal__uzenet">Az elmúlt 30 napban még nem rögzítettél tünetet.</p>
            </article>
        </template>
    </section>
</template>

<style scoped>
.oldal {
  display: grid;
  gap: 20px;
}
.oldal__alcim {
  margin-top: 4px;
  color: var(--c-muted);
  font-weight: 600;
}
.oldal__uzenet {
  color: var(--c-muted);
}
.kartya__fej {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: 16px;
}
.kartya__fej h2,
.kartya__cim {
  font-family: var(--font-body);
  font-size: 16px;
  font-weight: 700;
}
.kartya__cim {
  margin-bottom: 14px;
}
.kartya__jegyzet {
  color: var(--c-muted);
  font-size: 14px;
  font-weight: 600;
}
.szamok {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}
.szam {
  display: grid;
  gap: 6px;
}
.szam__ertek {
  font-family: var(--font-display);
  font-size: 34px;
  font-weight: 600;
  line-height: 1;
}
.szam__felirat {
  color: var(--c-muted);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.05em;
  text-transform: uppercase;
}
.tunetek {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin: 0;
  padding: 0;
  list-style: none;
}
.tunet {
  padding: 8px 16px;
  border-radius: 999px;
  background: var(--c-blush);
  color: var(--c-primary);
  font-size: 14px;
  font-weight: 700;
}
</style>
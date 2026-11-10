<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { RouterLink } from 'vue-router'

import { useEdzestervStore } from '@/stores/edzesterv'
import { useFazisStore } from '@/stores/fazis'
import { FAZIS_MOZGAS, gyakorlatIkon } from '@/utils/edzes'
import { FAZIS_INFO } from '@/utils/fazisok'

const edzes = useEdzestervStore()
const fazis = useFazisStore()

onMounted(() => {
  edzes.betoltes()
  fazis.betoltes() // a ciklus hanyadik napja van ma (a cimkehez)
})

const fazisKulcs = computed(() => edzes.adat?.fazis ?? null)
const mozgas = computed(() => (fazisKulcs.value ? FAZIS_MOZGAS[fazisKulcs.value] : null))
const nap = computed(() =>
  fazis.adat && fazis.adat.fazis === fazisKulcs.value ? fazis.adat.ciklus_nap : null,
)

function valtas(sorrend: number, esemeny: Event) {
  edzes.gyakorlatJeloles(sorrend, (esemeny.target as HTMLInputElement).checked)
}
</script>

<template>
  <section class="oldal">
    <header class="fej">
      <p v-if="fazisKulcs" class="cimke">
        <span class="cimke__pont" :style="{ borderColor: FAZIS_INFO[fazisKulcs].szin }"></span>
        {{ FAZIS_INFO[fazisKulcs].nev }}<template v-if="nap"> · {{ nap }}. nap</template>
      </p>
      <h1>Mai mozgás terved</h1>
      <p v-if="mozgas" class="fej__alcim">{{ mozgas.alcim }}</p>
    </header>

    <p v-if="edzes.allapot === 'toltes'" class="uzenet-szoveg">Betöltés…</p>

    <div v-else-if="edzes.allapot === 'nincs_ciklus'" class="kartya uzenet">
      <p>Az edzésterv a ciklusod fázisához igazodik. Add meg, mikor kezdődött a menstruációd.</p>
      <RouterLink to="/ciklusok">Ciklusaim</RouterLink>
    </div>

    <div v-else-if="edzes.allapot === 'lejart'" class="kartya uzenet">
      <p>Úgy tűnik, új ciklus kezdődhetett. Add meg az első napját, és összeállítjuk a tervet.</p>
      <RouterLink to="/ciklusok">Ciklusaim</RouterLink>
    </div>

    <div v-else-if="edzes.allapot === 'nincs_gyakorlat'" class="kartya uzenet">
      <p>A mai fázishoz és az eszközeidhez most nincs illő gyakorlat. Az eszközeidet a profilodban állíthatod.</p>
      <RouterLink to="/profil">Profil</RouterLink>
    </div>

    <div v-else-if="edzes.allapot === 'hiba'" class="kartya uzenet">
      <p>Az edzésterv most nem tölthető be.</p>
      <button class="gomb gomb--csendes" type="button" @click="edzes.betoltes()">Újra</button>
    </div>

    <template v-else-if="edzes.adat && mozgas">
      <div class="kartya intenzitas">
        <div class="intenzitas__fej">
          <span class="intenzitas__cim">Intenzitás</span>
          <span class="intenzitas__ertek">{{ mozgas.intenzitas }}</span>
        </div>
        <div class="intenzitas__sav" aria-hidden="true">
          <span
            v-for="i in 5"
            :key="i"
            class="intenzitas__szakasz"
            :class="{ 'intenzitas__szakasz--aktiv': i <= mozgas.szint }"
          ></span>
        </div>
        <p class="sr-only">Intenzitás: {{ mozgas.intenzitas }}, {{ mozgas.szint }} az 5-ből</p>
      </div>

      <ul class="kartya lista">
        <li v-for="g in edzes.adat.gyakorlatok" :key="g.sorrend">
          <label class="sor">
            <span class="sor__ikon" aria-hidden="true">
              <svg viewBox="0 0 24 24" width="22" height="22">
                <path
                  :d="gyakorlatIkon(g.target)"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="1.8"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                />
              </svg>
            </span>
            <span class="sor__szoveg">
              <span class="sor__nev">{{ g.nev }}</span>
              <span v-if="g.sorozatok && g.ismetlesek" class="sor__meta">
                {{ g.sorozatok }} kör × {{ g.ismetlesek }} ismétlés
                <span v-if="g.pihenoido_mp" class="sor__pihenes">· {{ g.pihenoido_mp }} mp pihenő</span>
              </span>
            </span>
            <input
              class="sor__input"
              type="checkbox"
              :checked="g.elvegzett"
              @change="valtas(g.sorrend, $event)"
            />
            <span class="sor__pipa" aria-hidden="true">
              <svg viewBox="0 0 24 24" width="16" height="16">
                <path
                  d="M5 12.5l4.5 4.5L19 7.5"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2.6"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                />
              </svg>
            </span>
          </label>
          <div class="ertek" role="group" :aria-label="`${g.nev}: tetszik-e?`">
            <button class="ertek__gomb" type="button" :aria-pressed="g.ertekeles === 'tetszik'" @click="edzes.gyakorlatErtekeles(g.sorrend, 'tetszik')">
              <svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true">
                <path d="M7 11v9H4v-9h3zm0 0l4-8c1.5 0 2.5 1 2.5 2.5V9h5.2a1.8 1.8 0 011.8 2.1l-1.1 6.5A2.5 2.5 0 0117.9 20H7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />
              </svg>
              Tetszik
            </button>
            <button class="ertek__gomb" type="button" :aria-pressed="g.ertekeles === 'nem_tetszik'" @click="edzes.gyakorlatErtekeles(g.sorrend, 'nem_tetszik')">
              <svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true">
                <path d="M7 13V4H4v9h3zm0 0l4 8c1.5 0 2.5-1 2.5-2.5V15h5.2a1.8 1.8 0 001.8-2.1l-1.1-6.5A2.5 2.5 0 0017.9 4H7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />
              </svg>
              Nem tetszik
            </button>
          </div>
        </li>
      </ul>

      <p class="sugo">A visszajelzésed alapján a következő tervekben többet kapsz abból, ami tetszik.</p>
      <p v-if="edzes.kesz" class="kesz" role="status">Szép munka, a mai edzésed kész!</p>
      <p v-if="edzes.mentesHiba" class="hiba" role="alert">Nem sikerült menteni, próbáld újra.</p>

      <div class="kartya tipp">
        <span class="tipp__ikon" aria-hidden="true">
          <svg viewBox="0 0 24 24" width="22" height="22">
            <path
              d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5L18 18M18 6l-2.5 2.5M8.5 15.5L6 18"
              fill="none"
              stroke="currentColor"
              stroke-width="1.8"
              stroke-linecap="round"
            />
          </svg>
        </span>
        <p>{{ mozgas.tipp }}</p>
      </div>
    </template>
  </section>
</template>

<style scoped>
.oldal {
  display: grid;
  gap: 16px;
}
.fej {
  display: grid;
  gap: 6px;
  justify-items: start;
}
.cimke {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  padding: 6px 12px;
  border-radius: 999px;
  background: var(--c-blush);
  color: var(--c-primary);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}
.cimke__pont {
  width: 10px;
  height: 10px;
  border: 2px solid var(--c-primary);
  border-radius: 50%;
}
.fej__alcim,
.uzenet-szoveg {
  color: var(--c-muted);
}
.uzenet {
  display: grid;
  gap: 12px;
  color: var(--c-muted);
}

/* intenzitas */
.intenzitas {
  display: grid;
  gap: 12px;
}
.intenzitas__fej {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
}
.intenzitas__cim {
  font-weight: 700;
}
.intenzitas__ertek {
  color: var(--c-primary);
  font-weight: 700;
}
.intenzitas__sav {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 6px;
}
.intenzitas__szakasz {
  height: 6px;
  border-radius: 999px;
  background: var(--c-line);
}
.intenzitas__szakasz--aktiv {
  background: var(--c-primary);
}

/* gyakorlatok */
.lista {
  margin: 0;
  padding: 4px 20px;
  list-style: none;
}
.lista li + li {
  border-top: 1px solid var(--c-line);
}
.sor {
  position: relative;
  display: grid;
  grid-template-columns: auto 1fr auto;
  align-items: center;
  gap: 14px;
  padding: 16px 0 10px;
  cursor: pointer;
}
.sor__ikon {
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  border-radius: 14px;
  background: var(--c-blush);
  color: var(--c-primary);
}
.sor__szoveg {
  display: grid;
  gap: 2px;
}
.sor__nev {
  font-weight: 700;
}
.sor__nev::first-letter {
  text-transform: uppercase; /* csak az elso betu nagy */
}
.sor__meta {
  color: var(--c-muted);
  font-size: 14px;
}
.sor__pihenes {
  white-space: nowrap; /* a "30 mp pihenő" egyben marad, ha tores van */
}
.sor__input {
  position: absolute;
  right: 0;
  width: 28px;
  height: 28px;
  margin: 0;
  opacity: 0;
  cursor: pointer;
}
.sor__pipa {
  display: grid;
  place-items: center;
  width: 28px;
  height: 28px;
  border: 1.5px solid var(--c-line);
  border-radius: 50%;
  color: transparent;
  transition:
    background 0.15s,
    border-color 0.15s;
}
.sor__input:checked + .sor__pipa {
  border-color: var(--c-primary);
  background: var(--c-primary);
  color: #fff;
}
.sor:has(.sor__input:focus-visible) .sor__pipa {
  outline: 3px solid color-mix(in srgb, var(--c-primary) 45%, white);
  outline-offset: 2px;
}
/* tetszik / nem tetszik: a gyakorlat szovege alatt, az ikon szelessegevel behuzva */
.ertek {
  display: flex;
  gap: 8px;
  padding: 0 0 14px 58px;
}
.ertek__gomb {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border: 1.5px solid var(--c-line);
  border-radius: 999px;
  background: transparent;
  color: var(--c-muted);
  font: inherit;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.15s, border-color 0.15s, color 0.15s;
}
.ertek__gomb[aria-pressed='true'] {
  border-color: var(--c-primary);
  background: var(--c-blush);
  color: var(--c-primary);
}
.ertek__gomb:focus-visible {
  outline: 3px solid color-mix(in srgb, var(--c-primary) 45%, white);
  outline-offset: 2px;
}
.sugo {
  color: var(--c-muted);
  font-size: 13px;
  text-align: center;
}

.kesz {
  color: var(--c-primary);
  font-weight: 700;
  text-align: center;
}
.hiba {
  color: var(--c-error);
  font-size: 14px;
}

/* tipp */
.tipp {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  color: var(--c-muted);
}
.tipp__ikon {
  display: grid;
  flex: none;
  place-items: center;
  width: 44px;
  height: 44px;
  border-radius: 14px;
  background: var(--c-blush);
  color: var(--c-primary);
}
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
}
</style>
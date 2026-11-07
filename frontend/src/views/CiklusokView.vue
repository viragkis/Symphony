<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'

import { ApiError } from '@/api/client'
import TextField from '@/components/TextField.vue'
import { useCiklusokStore } from '@/stores/ciklusok'
import { datumSzoveg, maiDatum } from '@/utils/datum'

const ciklusok = useCiklusokStore()

const betoltve = ref(false)
const betoltesHiba = ref(false)

const ujDatum = ref(maiDatum())
const ujHiba = ref('')
const ujKuldes = ref(false)

// egyszerre egy sor lehet szerkesztes vagy torles-megerosites alatt
const szerkesztettId = ref<number | null>(null)
const szerkesztettDatum = ref('')
const szerkesztesHiba = ref('')
const torlesId = ref<number | null>(null)

onMounted(async () => {
  try {
    await ciklusok.betoltes()
  } catch {
    betoltesHiba.value = true
  }
  betoltve.value = true
})

function hibaUzenet(e: unknown): string {
  if (e instanceof ApiError && e.status === 409) return 'Erre a napra már van rögzített ciklus'
  if (e instanceof ApiError && e.status === 422) return 'Ellenőrizd a megadott dátumot'
  return 'Nem sikerült menteni, próbáld újra'
}

function datumEllenorzes(datum: string): string {
  if (!datum) return 'Válaszd ki a dátumot'
  if (datum > maiDatum()) return 'A dátum nem lehet a jövőben'
  return ''
}

async function felvetel() {
  ujHiba.value = datumEllenorzes(ujDatum.value)
  if (ujHiba.value) return
  ujKuldes.value = true
  try {
    await ciklusok.letrehozas(ujDatum.value)
    ujDatum.value = maiDatum()
  } catch (e) {
    ujHiba.value = hibaUzenet(e)
  } finally {
    ujKuldes.value = false
  }
}

function szerkesztesInditas(id: number, datum: string) {
  torlesId.value = null
  szerkesztettId.value = id
  szerkesztettDatum.value = datum
  szerkesztesHiba.value = ''
}

async function szerkesztesMentes() {
  if (szerkesztettId.value === null) return
  szerkesztesHiba.value = datumEllenorzes(szerkesztettDatum.value)
  if (szerkesztesHiba.value) return
  try {
    await ciklusok.modositas(szerkesztettId.value, szerkesztettDatum.value)
    szerkesztettId.value = null
  } catch (e) {
    szerkesztesHiba.value = hibaUzenet(e)
  }
}

async function torlesVegrehajtas(id: number) {
  try {
    await ciklusok.torles(id)
  } catch {
    // a lista marad, a felhasznalo ujra probalhatja
  }
  torlesId.value = null
}
</script>

<template>
  <section class="oldal">
    <header>
      <RouterLink to="/" class="vissza">‹ Vissza</RouterLink>
      <h1>Ciklusaim</h1>
      <p class="oldal__szoveg">
        Itt rögzítheted, mikor kezdődött a menstruációd, akár visszamenőleg is. Minél több ciklust
        adsz meg, annál pontosabb a becslés.
      </p>
    </header>

    <form class="kartya urlap" novalidate @submit.prevent="felvetel">
      <h2>Új ciklus kezdete</h2>
      <TextField v-model="ujDatum" felirat="Első nap" type="date" :hiba="ujHiba" />
      <button class="gomb" type="submit" :disabled="ujKuldes">
        {{ ujKuldes ? 'Mentés…' : 'Hozzáadás' }}
      </button>
    </form>

    <p v-if="!betoltve" class="oldal__szoveg">Betöltés…</p>
    <p v-else-if="betoltesHiba" class="oldal__szoveg">A ciklusok most nem tölthetők be.</p>

    <ul v-else-if="ciklusok.lista.length" class="lista">
      <li v-for="c in ciklusok.lista" :key="c.id" class="kartya ciklus">
        <template v-if="szerkesztettId === c.id">
          <TextField
            v-model="szerkesztettDatum"
            felirat="Első nap"
            type="date"
            :hiba="szerkesztesHiba"
          />
          <div class="gombsor">
            <button class="gomb" type="button" @click="szerkesztesMentes">Mentés</button>
            <button class="gomb gomb--csendes" type="button" @click="szerkesztettId = null">
              Mégse
            </button>
          </div>
        </template>

        <template v-else>
          <div class="ciklus__fej">
            <p class="ciklus__datum">
              {{ datumSzoveg(c.kezdo_datum) }}
              <template v-if="c.zaro_datum"> – {{ datumSzoveg(c.zaro_datum) }}</template>
            </p>
            <div class="ciklus__also">
              <p class="ciklus__jegyzet">
                {{ c.hossz_nap ? `${c.hossz_nap} napos ciklus` : 'Folyamatban' }}
              </p>
              <div class="ciklus__muveletek">
                <button
                  class="szoveggomb"
                  type="button"
                  @click="szerkesztesInditas(c.id, c.kezdo_datum)"
                >
                  Szerkesztés
                </button>
                <button
                  class="szoveggomb szoveggomb--veszely"
                  type="button"
                  @click="torlesId = c.id"
                >
                  Törlés
                </button>
              </div>
            </div>
          </div>

          <div v-if="torlesId === c.id" class="megerosites" role="alert">
            <p>Biztosan törlöd ezt a ciklust?</p>
            <div class="gombsor">
              <button class="gomb gomb--veszely" type="button" @click="torlesVegrehajtas(c.id)">
                Törlés
              </button>
              <button class="gomb gomb--csendes" type="button" @click="torlesId = null">
                Mégse
              </button>
            </div>
          </div>
        </template>
      </li>
    </ul>

    <p v-else class="oldal__szoveg">Még nincs rögzített ciklusod.</p>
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
.lista {
  display: grid;
  gap: 12px;
  margin: 0;
  padding: 0;
  list-style: none;
}
.ciklus {
  display: grid;
  gap: 14px;
}
.ciklus__fej {
  display: grid;
  gap: 4px;
}
.ciklus__also {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
.ciklus__datum {
  font-family: var(--font-display);
  font-size: 20px;
  font-weight: 600;
}
.ciklus__jegyzet {
  color: var(--c-muted);
  font-size: 14px;
}
.ciklus__muveletek {
  display: flex;
  gap: 4px;
}
.szoveggomb {
  min-height: 36px;
  padding: 0 10px;
  border: 0;
  border-radius: 10px;
  background: transparent;
  color: var(--c-primary);
  font-size: 14px;
  font-weight: 700;
  cursor: pointer;
}
.szoveggomb:hover {
  background: var(--c-blush);
}
.szoveggomb--veszely {
  color: var(--c-error);
}
.megerosites {
  display: grid;
  gap: 12px;
  padding: 14px;
  border-radius: 14px;
  background: var(--c-error-bg);
}
.gombsor {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}
.gomb--veszely {
  background: var(--c-error);
}
.gomb--veszely:hover:not(:disabled) {
  background: #8f1f19;
}
</style>
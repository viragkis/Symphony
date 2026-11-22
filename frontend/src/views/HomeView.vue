<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'

import CiklusKezdetUrlap from '@/components/CiklusKezdetUrlap.vue'
import FazisGyuru from '@/components/FazisGyuru.vue'
import NapiBejegyzesKartya from '@/components/NapiBejegyzesKartya.vue'
import { useAuthStore } from '@/stores/auth'
import { useFazisStore } from '@/stores/fazis'
import { useNaploStore } from '@/stores/naplo'
import { FAZIS_INFO, FAZIS_SORREND } from '@/utils/fazisok'
import { useEdzestervStore } from '@/stores/edzesterv'
import { FAZIS_MOZGAS } from '@/utils/edzes'

const auth = useAuthStore()
const fazis = useFazisStore()
const naplo = useNaploStore()
const router = useRouter()
const edzes = useEdzestervStore()

const menuNyitva = ref(false)
const monogram = computed(() => (auth.user?.nev ?? '?').trim().charAt(0).toUpperCase())
const info = computed(() => (fazis.adat ? FAZIS_INFO[fazis.adat.fazis] : null))

const edzesKartya = computed(() => {
  const terv = edzes.adat
  if (edzes.allapot === 'kesz' && terv) {
    const osszes = terv.gyakorlatok.length
    let alcim = 'Mai edzésed'
    if (edzes.kesz) alcim = 'Kész — szép munka!'
    else if (edzes.elvegzettDarab > 0) alcim = `${edzes.elvegzettDarab} / ${osszes} kész`
    else if (terv.fazis) alcim = `${FAZIS_MOZGAS[terv.fazis].intenzitas} intenzitás`
    return { cim: `${osszes} gyakorlat`, alcim }
  }
  if (edzes.allapot === 'toltes') return { cim: 'Mai edzés', alcim: 'Betöltés…' }
  if (edzes.allapot === 'nincs_gyakorlat') {
    // a szerver 409-es szovege: vagy pihenonap / szabad nap, vagy tenyleg nincs gyakorlat
    const nincsGyakorlat = edzes.uzenet.startsWith('Nincs')
    return { cim: 'Mai edzés', alcim: nincsGyakorlat ? 'Nincs illő gyakorlat' : 'Ma nincs edzés, pihenj' }
  }S
  if (edzes.allapot === 'hiba') return { cim: 'Mai edzés', alcim: 'Most nem érhető el' }
  return { cim: 'Mai edzés', alcim: 'Megnyitás' }
})

onMounted(() => {
  fazis.betoltes()
  edzes.betoltes()
  // ha a napi bejegyzes nem toltheto be, az urlap ures marad; ez nem blokkolja az oldalt
  naplo.betoltes().catch(() => {})
})

async function kilepes() {
  await auth.kijelentkezes()
  await router.push({ name: 'bejelentkezes' })
}
</script>

<template>
  <section class="oldal">
    <header class="fej">
      <div>
        <p class="fej__koszon">Szia</p>
        <h1>{{ auth.user?.nev }} <span aria-hidden="true"></span></h1>
      </div>
      <div class="fiok">
        <button
          type="button"
          class="avatar"
          aria-label="Fiók menü"
          :aria-expanded="menuNyitva"
          @click="menuNyitva = !menuNyitva"
        >
          {{ monogram }}
        </button>
        <div v-if="menuNyitva" class="fiok__menu kartya">
          <RouterLink class="fiok__link" to="/profil">Profil</RouterLink>
          <RouterLink class="fiok__link" to="/ciklusok">Ciklusaim</RouterLink>
          <button class="gomb gomb--silent" type="button" @click="kilepes">Kijelentkezés</button>
        </div>
      </div>
    </header>

    <p v-if="fazis.allapot === 'toltes'" class="oldal__toltes">Betöltés…</p>

    <CiklusKezdetUrlap
      v-else-if="fazis.allapot === 'nincs_ciklus'"
      cim="Kezdjük az elejéről"
      szoveg="Mikor kezdődött az utolsó menstruációd? Ebből becsüljük meg, hol tartasz a ciklusodban."
    />

    <CiklusKezdetUrlap
      v-else-if="fazis.allapot === 'lejart'"
      cim="Új ciklus kezdődött?"
      szoveg="Úgy tűnik, a legutóbbi ciklusod már régen elkezdődött. Add meg az új ciklusod első napját."
    />

    <div v-else-if="fazis.allapot === 'hiba'" class="kartya">
      <p>{{ fazis.uzenet }}</p>
      <button class="gomb gomb--silent" type="button" @click="fazis.betoltes()">
        Újrapróbálom
      </button>
    </div>

    <template v-else-if="fazis.adat && info">
      <div class="gyuru-blokk">
        <FazisGyuru :szakaszok="fazis.adat.szakaszok ?? []" :nap="fazis.adat.ciklus_nap">
          <span class="kozep__nap">{{ fazis.adat.ciklus_nap }}</span>
          <span class="kozep__hossz">{{ fazis.adat.ciklus_hossz }} napos ciklus</span>
          <span class="kozep__fazis">{{ info.nev }}</span>
        </FazisGyuru>

        <ul class="jelmagyarazat">
          <li v-for="k in FAZIS_SORREND" :key="k" class="jelmagyarazat__elem">
            <span class="jelmagyarazat__pont" :style="{ background: FAZIS_INFO[k].szin }"></span>
            {{ FAZIS_INFO[k].rovid }}
          </li>
        </ul>
        <RouterLink class="ciklus-link" to="/ciklusok">Megjött a menstruációm</RouterLink>
      </div>

      <div class="kartyak">
        <RouterLink to="/mozgas" class="kartya mini">
          <span class="mini__ikon" aria-hidden="true">
            <svg viewBox="0 0 24 24" width="22" height="22">
              <path
                d="M6 8v8M18 8v8M3 10v4M21 10v4M6 12h12"
                fill="none"
                stroke="currentColor"
                stroke-width="1.8"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
            </svg>
          </span>
          <span class="mini__cim">{{ edzesKartya.cim }}</span>
          <span class="mini__alcim">{{ edzesKartya.alcim }}</span>
        </RouterLink>
      </div>

      <article class="kartya tipp">
        <span class="tipp__ikon" aria-hidden="true">
          <svg viewBox="0 0 24 24" width="22" height="22">
            <path
              d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8zM19 16l.8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8z"
              fill="none"
              stroke="currentColor"
              stroke-width="1.6"
              stroke-linejoin="round"
            />
          </svg>
        </span>
        <p>
          <strong>{{ info.tipp.cim }}</strong> {{ info.tipp.szoveg }}
        </p>
      </article>

      <NapiBejegyzesKartya />
    </template>
  </section>
</template>

<style scoped>
.oldal {
  display: grid;
  gap: 20px;
}
.fej {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
}
.fej__koszon {
  color: var(--c-muted);
  font-weight: 600;
}
.fiok {
  position: relative;
}
.avatar {
  width: 48px;
  height: 48px;
  border: 0;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--c-lilac), var(--c-primary));
  color: #fff;
  font-family: var(--font-display);
  font-size: 20px;
  font-weight: 600;
  cursor: pointer;
}
.fiok__menu {
  position: absolute;
  right: 0;
  top: 56px;
  z-index: 5;
  width: 190px;
  padding: 8px;
}
.fiok__menu {
  display: grid;
  gap: 4px;
}
.fiok__link {
  display: flex;
  align-items: center;
  min-height: 44px;
  padding: 0 12px;
  border-radius: 12px;
}
.fiok__link:hover {
  background: var(--c-blush);
  text-decoration: none;
}
.ciklus-link {
  justify-self: center;
  padding: 10px 18px;
  border-radius: 999px;
  background: var(--c-blush);
  font-size: 14px;
}
.oldal__toltes {
  color: var(--c-muted);
}
.gyuru-blokk {
  display: grid;
  gap: 20px;
  padding-top: 8px;
}
.kozep__nap {
  font-family: var(--font-display);
  font-size: 72px;
  font-weight: 600;
  line-height: 1;
}
.kozep__hossz {
  margin-top: 4px;
  color: var(--c-muted);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}
.kozep__fazis {
  margin-top: 6px;
  color: var(--c-primary);
  font-family: var(--font-display);
  font-size: 20px;
  font-style: italic;
  font-weight: 600;
}
.jelmagyarazat {
  display: flex;
  justify-content: space-between;
  margin: 0;
  padding: 0;
  list-style: none;
}
.jelmagyarazat__elem {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  color: var(--c-muted);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}
.jelmagyarazat__pont {
  width: 10px;
  height: 10px;
  border-radius: 50%;
}
.kartyak {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 12px;
}
.mini {
  display: grid;
  align-content: start;
  gap: 4px;
  color: inherit;
}
.mini:hover {
  text-decoration: none;
}
.mini__ikon {
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  margin-bottom: 12px;
  border-radius: 14px;
  background: var(--c-blush);
  color: var(--c-primary);
}
.mini__cim {
  font-weight: 700;
}
.mini__alcim {
  color: var(--c-muted);
  font-size: 14px;
}
.tipp {
  display: flex;
  gap: 16px;
  align-items: flex-start;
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
.tipp strong {
  color: var(--c-primary);
}
</style>
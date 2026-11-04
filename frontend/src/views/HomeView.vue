<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'

import CiklusKezdetUrlap from '@/components/CiklusKezdetUrlap.vue'
import FazisGyuru from '@/components/FazisGyuru.vue'
import { useAuthStore } from '@/stores/auth'
import { useFazisStore } from '@/stores/fazis'
import { FAZIS_INFO, kovetkezoSzoveg } from '@/utils/fazisok'
import NapiBejegyzesKartya from '@/components/NapiBejegyzesKartya.vue'
import { useNaploStore } from '@/stores/naplo'

const auth = useAuthStore()
const fazis = useFazisStore()
const router = useRouter()
const naplo = useNaploStore()

const ma = new Date().toLocaleDateString('hu-HU', {
  weekday: 'long',
  month: 'long',
  day: 'numeric',
})

const info = computed(() => (fazis.adat ? FAZIS_INFO[fazis.adat.fazis] : null))

onMounted(() => {
  fazis.betoltes()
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
    <header>
      <p class="oldal__datum">{{ ma }}</p>
      <h1>Szia, {{ auth.user?.nev }}!</h1>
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
      <button class="gomb gomb--csendes" type="button" @click="fazis.betoltes()">
        Újrapróbálom
      </button>
    </div>

    <article v-else-if="fazis.adat && info" class="kartya fazis">
      <FazisGyuru :nap="fazis.adat.ciklus_nap" :hossz="fazis.adat.ciklus_hossz" :szin="info.szin" />
      <h2 class="fazis__nev">{{ info.nev }}</h2>
      <p class="fazis__leiras">{{ info.leiras }}</p>
      <p class="fazis__kovetkezo">
        {{ kovetkezoSzoveg(fazis.adat.kovetkezo_fazis, fazis.adat.napok_a_kovetkezoig) }}
      </p>
    </article>
    <NapiBejegyzesKartya v-if="fazis.allapot === 'kesz'" />

    <button class="gomb gomb--csendes" type="button" @click="kilepes">Kijelentkezés</button>
  </section>
</template>

<style scoped>
.oldal {
  display: grid;
  gap: 20px;
}
.oldal__datum {
  color: var(--c-muted);
  font-size: 14px;
  font-weight: 600;
}
.oldal__datum::first-letter {
  text-transform: uppercase;
}
.oldal__toltes {
  color: var(--c-muted);
}
.fazis {
  display: grid;
  gap: 8px;
  justify-items: center;
  text-align: center;
  padding: 28px 20px;
}
.fazis__nev {
  margin-top: 12px;
}
.fazis__leiras {
  color: var(--c-muted);
}
.fazis__kovetkezo {
  margin-top: 8px;
  padding: 6px 14px;
  border-radius: 999px;
  background: var(--c-blush);
  color: var(--c-primary);
  font-size: 13px;
  font-weight: 700;
}
</style>
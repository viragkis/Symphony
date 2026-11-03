<script setup lang="ts">
import { reactive, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'

import { ApiError, felhasznaloiUzenet } from '@/api/client'
import AuthForm from '@/components/AuthForm.vue'
import TextField from '@/components/TextField.vue'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()

const adat = reactive({ nev: '', email: '', jelszo: '' })
const mezoHibak = ref<Record<string, string>>({})
const hiba = ref('')
const kuldes = ref(false)

function ellenorzes(): Record<string, string> {
  const h: Record<string, string> = {}
  if (!adat.nev.trim()) h.nev = 'Add meg a neved'
  if (!/^\S+@\S+\.\S+$/.test(adat.email.trim())) h.email = 'Érvénytelen e-mail cím'
  if (adat.jelszo.length < 8) h.jelszo = 'Legalább 8 karakter kell'
  return h
}

async function regisztracio() {
  hiba.value = ''
  mezoHibak.value = ellenorzes()
  if (Object.keys(mezoHibak.value).length) return

  kuldes.value = true
  try {
    await auth.regisztracio({
      nev: adat.nev.trim(),
      email: adat.email.trim(),
      jelszo: adat.jelszo,
    })
    await router.push('/')
  } catch (e) {
    if (e instanceof ApiError && e.status === 422 && Object.keys(e.mezok).length) {
      mezoHibak.value = e.mezok
    } else if (e instanceof ApiError && e.status === 409) {
      mezoHibak.value = { email: felhasznaloiUzenet(e) }
    } else {
      hiba.value = felhasznaloiUzenet(e)
    }
  } finally {
    kuldes.value = false
  }
}
</script>

<template>
    <AuthForm cim="Készítsd el a fiókod" alcim="Pár adat, és kezdhetjük.">
        <form class="urlap" novalidate @submit.prevent="regisztracio">
            <TextField v-model="adat.nev" felirat="Név" autocomplete="name" :hiba="mezoHibak.nev" />
            <TextField v-model="adat.email" felirat="E-mail" type="email" autocomplete="email" :hiba="mezoHibak.email" />
            <TextField v-model="adat.jelszo" felirat="Jelszó" type="password" autocomplete="new-password" :hiba="mezoHibak.jelszo" />
            <p v-if="hiba" class="urlap__hiba" role="alert">{{ hiba }}</p>
            <button class="gomb" type="submit" :disabled="kuldes">{{ kuldes ? 'Létrehozás…' : 'Regisztráció' }}</button>
        </form>
        <template #lab>
            Már van fiókod? <RouterLink :to="{ name: '/bejelentkezes' }">Bejelentkezés</RouterLink>
        </template>
    </AuthForm>
</template>

<style scoped>
    .urlap
    {
        display: grid;
        gap: 16px;
    }
    
    .urlap-hiba
    {
        padding: 12px 14px;
        border-radius: 12px;
        background: var(--c-error-bg);
        color: var(--c-error);
        font-size: 14px;
    }
</style>
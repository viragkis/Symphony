<script setup lang="ts">
import { ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'

import { felhasznaloiUzenet } from '@/api/client'
import AuthForm from '@/components/AuthForm.vue'
import TextField from '@/components/TextField.vue'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

const email = ref('')
const jelszo = ref('')
const hiba = ref('')
const kuldes = ref(false)

async function bejelentkezes() {
  hiba.value = ''
  if (!email.value.trim() || !jelszo.value) {
    hiba.value = 'Add meg az e-mail címed és a jelszavad'
    return
  }
  kuldes.value = true
  try {
    await auth.bejelentkezes(email.value.trim(), jelszo.value)
    const vissza = typeof route.query.vissza === 'string' ? route.query.vissza : '/'
    // csak a sajat oldalunkra iranyitunk vissza
    await router.push(vissza.startsWith('/') && !vissza.startsWith('//') ? vissza : '/')
  } catch (e) {
    hiba.value = felhasznaloiUzenet(e)
  } finally {
    kuldes.value = false
  }
}
</script>
<template>
    <AuthForm cim="Üdv újra!" alcim="Jelentkezz be a folytatáshoz.">
        <form class="urlap" novalidate @submit.prevent="bejelentkezes">
            <TextField v-model="email" felirat="E-mail" type="email" autocomplete="email" />
            <TextField v-model="jelszo" felirat="Jelszó" type="password" autocomplete="current-password"/>
            <p v-if="hiba" class="urlap_hiba" role="alert">{{ hiba }}</p>
            <button class="gomb" type="submit" :disabled="kuldes">{{ kuldes ? 'Belépés...' : 'Bejelentkezés' }}</button>
        </form>
        <template #lab>
            Még nincs fiókod? <RouterLink :to="{ name: '/regisztracio' }">Regisztráció</RouterLink>
        </template>
    </AuthForm>
</template>

<style scoped>
    .urlap
    {
        display: grid;
        gap: 16px;
    }

    .urlap_hiba
    {
        padding: 12px 14px;
        border-radius: 12px;
        background: var(--c-error-bg);
        color: var(--c-error);
        font-size: 14px;
    }
</style>
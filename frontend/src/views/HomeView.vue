<script setup lang="ts">
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'

const auth = useAuthStore()
const router = useRouter()

async function kilepes() {
  await auth.kijelentkezes()
  await router.push({ name: '/bejelentkezes' })
}
</script>

<template>
    <section class="oldal">
        <h1>Szia, {{ auth.user?.nev }}!</h1>
        <div class="kartya">
            <p>Ide kerül majd a ciklusod mai állapota és a mai mozgásterved.</p>
        </div>
        <button class="gomb gomb--silent" type="button" @click="kilepes">Kijelentkezés</button>
    </section>
</template>

<style scoped>
    .oldal
    {
        display: grid;
        gap: 20px;
    }
</style>
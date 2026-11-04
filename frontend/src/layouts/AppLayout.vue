<script setup lang="ts">
import { RouterView } from 'vue-router'
//alsonavigacios oldalak kerete
import BottomNav from '@/components/BottomNav.vue'
</script>

<template>
    <main class="tartalom">
        <RouterView />
    </main>
    <BottomNav />
</template>

<style scoped>
    .tartalom
    {
        padding : 24px 20px calc(var(--nav-height) + 24px)
    }
</style>
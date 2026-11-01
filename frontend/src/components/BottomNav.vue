<script setup lang="ts">
import { RouterLink } from 'vue-router'

const fulek = 
[
    { to: '/', felirat: 'Kezdőlap', ikon: 'M3 11l9-8 9 8v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z' },
    { to: '/mozgas', felirat: 'Mozgás', ikon: 'M6 8v8M18 8v8M3 10v4M21 10v4M6 12h12' },
    { to: '/riport', felirat: 'Riport', ikon: 'M5 20V10M12 20V4M19 20v-7' },
    //kesobb a huto es a recept is ikonok
]

</script>
<template>
    <nav class="nav" aria-label="Fő navigáció">
        <RouterLink v-for="f in fulek" :key="f.to" :to="f.to" class="nav_ful">
            <svg view-box="0 0 24 24" width="24" height="24" aria-hidden="true">
                <path :d="f.ikon" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            <span>{{f.felirat}}</span>
        </RouterLink>
    </nav>
</template>

<style scoped>
    .nav
    {
        position: fixed;
        bottom: 0;
        left: 50%;
        transform: translateX(-50%);
        width: 100%;
        max-width: var(--shell-width);
        height: var(--nav-height);
        padding-bottom: env(safe-area-inset-bottom);
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        background: var(--c-card);
        border-top: 1px solid var(--c-line);
    }

    .nav_ful
    {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 4px;
        color: var(--c-inactive);
        font-size: 12px;
        font-weight: 600;
    }

    .nav_ful:hover
    {
        text-decoration: none;
    }
    
    .nav_ful.router-link-exact-active
    {
        color: var(--c-primary);
    }
</style>
<script setup lang="ts">
import { useRoute } from 'vue-router'

const route = useRoute()
</script>

<template>
    <section class="oldal">
        <h1>{{ route.meta.cim }}</h1>
        <div class="kartya hamarosan">
            <p>{{ route.meta.leiras }}</p>
            <p class="hamarosan_cimke">Hamarosan</p>
        </div>
    </section>
</template>

<style scoped>
    .oldal
    {
        display: grid;
        gap: 20px;
    }

    .hamarosan
    {
        display: grid;
        gap: 12px;
        color: var(--c-muted);
    }

    .hamarosan_cimke
    {
        justify-self: start;
        padding: 4px 12px;
        border-radius: 999px;
        background: var(--c-blush);
        color: var(--c-primary);
        font-size: 13px;
        font-weight: 700;
    }
</style>
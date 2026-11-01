<script setup lang="ts">
defineProps<{ 
    felirat: string 
    type?: string
    autocomplete?: string
    hiba?: string
}>()

const modell = defineModel<string>({ required: true })
</script>

<template>
    <label class="mezo">
        <span class="mezo_felirat">{{ felirat }}</span>
        <input v-model="modell" class="mezo_input" :class="{'mezo_input-hiba' : hiba}" :type="type ?? 'text'" :autocomplete="autocomplete" :aria-invalid="hiba ? 'true' : undefined" />
        <span v-if="hiba" class="mezo_hiba" role="alert">{{ hiba }}</span>
    </label>
</template>

<style scoped>
    .mezo
    {
        display: grid;
        gap: 6px;
    }

    .mezo_felirat
    {
        font-size: 14px;
        font-weight: 600;
    }

    .mezo_input
    {
        min-height: 52px;
        padding: 0 16px;
        border: 1.5px solid var(--c-line);
        border-radius: var(--radius-control);
        background: var(--c-bg);
    }

    .mezo_input:focus
    {
        border-color: var(--c-primary);
        outline: none;
        box-shadow: 0 0 0 3px color-mix(in srgb, var(--c-primary) 20%, transparent);
    }

    .mezo_input-hiba
    {
        border-color: var(--c-error);
    }

    .mezo-hiba
    {
        color: var(--c-error);
        font-size: 13px;
    }
</style>
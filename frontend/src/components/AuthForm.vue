<script setup lang="ts">
defineProps<{ cim: string; alcim: string }>()
</script>

<template>
    <main class="auth">
        <header class="auth_header">
            <p class="auth_logo">Symphony</p>
            <h1>{{ cim }}</h1>
            <p class="auth-alcim">{{ alcim }}</p>
        </header>

        <div class="kartya">
            <slot />
        </div>
        <p class="auth_lab"><slot name="lab" /></p>
    </main>
</template>

<style scoped>
    .auth
    {
        display: grid;
        gap: 24px;
        padding: 56px 20px 32px;
    }

    .auth_logo
    {
        margin-bottom: 20px;
        font-family: var(--font-display);
        font-size: 20px;
        font-weight: 600;
        color: var(--c-primary);
    }

    .auth_alcim
    {
        margin-top: 8px;
        color: var(--c-muted);
    }

    .auth_lab
    {
        text-align: center;
        color: var(--c-muted);
    }
</style>
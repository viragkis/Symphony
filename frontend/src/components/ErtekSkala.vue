<script setup lang="ts">
defineProps<{
  felirat: string
  also: string
  felso: string
}>()

const modell = defineModel<number | null>({ required: true })
const ertekek = [1, 2, 3, 4, 5]
</script>

<template>
  <div class="skala">
    <p class="skala__felirat">{{ felirat }}</p>
    <div class="skala__gombok" role="radiogroup" :aria-label="felirat">
      <button
        v-for="e in ertekek"
        :key="e"
        type="button"
        role="radio"
        class="skala__gomb"
        :class="{ 'skala__gomb--aktiv': modell === e }"
        :aria-checked="modell === e"
        @click="modell = modell === e ? null : e"
      >
        {{ e }}
      </button>
    </div>
    <div class="skala__vegek" aria-hidden="true">
      <span>{{ also }}</span>
      <span>{{ felso }}</span>
    </div>
  </div>
</template>

<style scoped>
.skala {
  display: grid;
  gap: 8px;
}
.skala__felirat {
  font-size: 14px;
  font-weight: 600;
}
.skala__gombok {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 8px;
}
.skala__gomb {
  min-height: 48px;
  border: 1.5px solid var(--c-line);
  border-radius: var(--radius-control);
  background: var(--c-bg);
  font-weight: 700;
  cursor: pointer;
}
.skala__gomb--aktiv {
  border-color: var(--c-primary);
  background: var(--c-primary);
  color: #fff;
}
.skala__vegek {
  display: flex;
  justify-content: space-between;
  color: var(--c-muted);
  font-size: 12px;
}
</style>
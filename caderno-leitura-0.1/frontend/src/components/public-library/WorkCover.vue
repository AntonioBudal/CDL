<script setup lang="ts">
import { ref, watch } from 'vue'

/** Capa gerada pelo servidor (spec 134). Decorativa: título e autor já estão em texto ao lado. */
const props = withDefaults(defineProps<{ cover: string; size?: 240 | 600 }>(), { size: 240 })
const failed = ref(false)
watch(() => props.cover, () => { failed.value = false })
</script>

<template>
  <img
    v-if="cover && !failed" class="publib-cover" :src="`${cover}-${size}.webp`" alt="" :width="size" :height="size * 1.5"
    :loading="size === 240 ? 'lazy' : 'eager'" decoding="async" @error="failed = true"
  />
</template>

<style scoped>
.publib-cover {
  display: block;
  width: 100%;
  height: auto;
  aspect-ratio: 2 / 3;
  border-radius: 2px 5px 5px 2px;
  outline: 1px solid color-mix(in srgb, var(--color-text) 18%, transparent);
  outline-offset: -1px;
  box-shadow: 0 6px 16px rgb(0 0 0 / 22%);
}
</style>

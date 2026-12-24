<script setup lang="ts">
/** Painel "Exibição" do leitor (spec 135, FR-010). */
import { computed } from 'vue'
import type { ReaderSettings } from '../../composables/useReaderSettings'
import type { FitMode } from '../../utils/readerLayout'
import Drawer from '../ui/Drawer.vue'

const props = defineProps<{ open: boolean; settings: ReaderSettings; zoom: number; canSpread: boolean }>()
const emit = defineEmits<{ close: []; mode: [mode: FitMode]; change: [change: Partial<ReaderSettings>] }>()

const MODES: { value: FitMode; label: string; help: string }[] = [
  { value: 'largura', label: 'Largura', help: 'Rolagem contínua, com o texto num tamanho confortável.' },
  { value: 'pagina', label: 'Página inteira', help: 'Uma página por vez, inteira na tela.' },
  { value: 'duas', label: 'Duas páginas', help: 'O livro aberto, com duas páginas lado a lado.' },
]
const checked = (event: Event) => (event.target as HTMLInputElement).checked
const percent = computed(() => Math.round(props.zoom * 100))
</script>

<template>
  <Drawer :open="open" title="Exibição" width="380px" @close="emit('close')">
    <fieldset class="publib-display">
      <legend>Ajuste da página</legend>
      <label v-for="mode in MODES" :key="mode.value" class="publib-option">
        <input
          type="radio" name="publib-mode" :value="mode.value" :checked="settings.mode === mode.value"
          :disabled="mode.value === 'duas' && !canSpread" @change="emit('mode', mode.value)"
        />
        <span>
          <strong>{{ mode.label }}</strong>
          <small>{{ mode.value === 'duas' && !canSpread ? 'Precisa de uma tela mais larga.' : mode.help }}</small>
        </span>
      </label>
      <p v-if="zoom > 0" class="publib-zoomed">
        Zoom manual de {{ percent }}%.
        <button type="button" @click="emit('mode', settings.mode)">Voltar ao ajuste</button>
      </p>
    </fieldset>
    <fieldset class="publib-display">
      <legend>Leitura</legend>
      <label class="publib-option">
        <input type="checkbox" :checked="settings.crop" @change="emit('change', { crop: checked($event) })" />
        <span><strong>Cortar margens</strong><small>Esconde as bordas vazias. O PDF baixado não muda.</small></span>
      </label>
      <label class="publib-option">
        <input type="checkbox" :checked="settings.tap" @change="emit('change', { tap: checked($event) })" />
        <span><strong>Tocar para avançar</strong><small>Toque na parte de baixo para avançar e no alto para voltar.</small></span>
      </label>
    </fieldset>
    <p class="publib-keys">No teclado: espaço avança uma tela, Shift + espaço volta, e as setas passam a página.</p>
  </Drawer>
</template>

<style scoped>
.publib-display {
  margin: 0 0 1.25rem;
  padding: 0;
  border: 0;
}

.publib-display legend {
  padding: 0;
  margin-bottom: 0.25rem;
  font-weight: 600;
}

.publib-option {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  min-height: 44px;
  padding-block: 0.6rem;
  margin: 0;
  font-weight: 400;
  cursor: pointer;
}

.publib-option:has(input:disabled) {
  cursor: default;
  opacity: 0.65;
}

.publib-option input {
  flex: none;
  width: 1.25rem;
  height: 1.25rem;
  min-height: 0;
  margin: 0.1rem 0 0;
}

.publib-option strong,
.publib-option small {
  display: block;
}

.publib-option small,
.publib-keys {
  color: var(--color-muted);
  font-size: 0.875rem;
}

.publib-zoomed {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.75rem;
  margin: 0.5rem 0 0;
}

.publib-zoomed button {
  min-height: 44px;
}
</style>

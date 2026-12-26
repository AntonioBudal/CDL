<script setup lang="ts">
/** Painel "Exibição" do leitor: páginas do PDF (spec 135, FR-010) ou letra e fundo do texto (spec 136, FR-005). */
import { computed } from 'vue'
import { MAX_LETTER, MIN_LETTER, REMINDER_PAGES, type Reminders, type ReaderSettings, type ReaderView } from '../../composables/useReaderSettings'
import type { FitMode } from '../../utils/readerLayout'
import Drawer from '../ui/Drawer.vue'

const props = defineProps<{
  open: boolean; settings: ReaderSettings; zoom: number; canSpread: boolean; view: ReaderView; hasText: boolean
  /** Lembretes de anotação (spec 138), só para quem está logado. `hasChapters` nulo: ainda não se sabe. */
  signedIn: boolean; hasChapters: boolean | null; remindersOff: boolean
}>()
const emit = defineEmits<{ close: []; mode: [mode: FitMode]; change: [change: Partial<ReaderSettings>]; view: [view: ReaderView]; remind: [] }>()

const MODES: { value: FitMode; label: string; help: string }[] = [
  { value: 'largura', label: 'Largura', help: 'Rolagem contínua, com o texto num tamanho confortável.' },
  { value: 'pagina', label: 'Página inteira', help: 'Uma página por vez, inteira na tela.' },
  { value: 'duas', label: 'Duas páginas', help: 'O livro aberto, com duas páginas lado a lado.' },
]
const VIEWS: { value: ReaderView; label: string; help: string }[] = [
  { value: 'texto', label: 'Texto', help: 'O texto se ajusta à tela, na letra que você escolher.' },
  { value: 'pdf', label: 'PDF', help: 'As páginas como no arquivo para baixar.' },
]
const TEXT_CHOICES = [
  { key: 'font', legend: 'Letra', options: [['serifa', 'Com serifa'], ['sem-serifa', 'Sem serifa']] },
  { key: 'spacing', legend: 'Espaço entre linhas', options: [['justo', 'Justo'], ['normal', 'Normal'], ['amplo', 'Amplo']] },
  { key: 'column', legend: 'Largura do texto', options: [['estreita', 'Estreita'], ['media', 'Média'], ['larga', 'Larga']] },
  { key: 'paper', legend: 'Fundo', options: [['claro', 'Claro'], ['sepia', 'Sépia'], ['escuro', 'Escuro']] },
] as const
const REMINDERS: { value: Reminders; label: string; help: string }[] = [
  { value: 'desligados', label: 'Desligados', help: 'Nenhum convite durante a leitura.' },
  { value: 'capitulo', label: 'No fim de cada capítulo', help: 'Um convite discreto quando você termina um capítulo.' },
  { value: 'paginas', label: 'A cada tantas páginas', help: 'Um convite depois das páginas que você escolher.' },
]
const noChapters = computed(() => props.hasChapters === false)
/** Sem capítulos, vale a opção por páginas (US1). */
const reminders = computed<Reminders>(() => (noChapters.value && props.settings.reminders === 'capitulo' ? 'paginas' : props.settings.reminders))
const checked = (event: Event) => (event.target as HTMLInputElement).checked
const percent = computed(() => Math.round(props.zoom * 100))
</script>

<template>
  <Drawer :open="open" title="Exibição" width="380px" @close="emit('close')">
    <fieldset v-if="hasText" class="publib-display">
      <legend>Ler em</legend>
      <label v-for="item in VIEWS" :key="item.value" class="publib-option">
        <input type="radio" name="publib-view" :value="item.value" :checked="view === item.value" @change="emit('view', item.value)" />
        <span><strong>{{ item.label }}</strong><small>{{ item.help }}</small></span>
      </label>
    </fieldset>
    <template v-if="view === 'texto'">
      <div class="publib-display">
        <label class="publib-size" for="publib-letter"><strong>Tamanho da letra</strong> <span>{{ settings.letter }}</span></label>
        <input
          id="publib-letter" class="publib-range" type="range" :min="MIN_LETTER" :max="MAX_LETTER" step="1" :value="settings.letter"
          @input="emit('change', { letter: Number(($event.target as HTMLInputElement).value) })"
        />
      </div>
      <fieldset v-for="choice in TEXT_CHOICES" :key="choice.key" class="publib-display">
        <legend>{{ choice.legend }}</legend>
        <div class="publib-segments">
          <label v-for="[value, name] in choice.options" :key="value">
            <input type="radio" :name="`publib-${choice.key}`" :value="value" :checked="settings[choice.key] === value" @change="emit('change', { [choice.key]: value })" />
            <span>{{ name }}</span>
          </label>
        </div>
      </fieldset>
    </template>
    <fieldset v-else class="publib-display">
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
      <label v-if="view === 'pdf'" class="publib-option">
        <input type="checkbox" :checked="settings.crop" @change="emit('change', { crop: checked($event) })" />
        <span><strong>Cortar margens</strong><small>Esconde as bordas vazias. O PDF baixado não muda.</small></span>
      </label>
      <label class="publib-option">
        <input type="checkbox" :checked="settings.tap" @change="emit('change', { tap: checked($event) })" />
        <span><strong>Tocar para avançar</strong><small>Toque na parte de baixo para avançar e no alto para voltar.</small></span>
      </label>
    </fieldset>
    <fieldset v-if="signedIn" class="publib-display">
      <legend>Lembretes de anotação</legend>
      <label v-for="item in REMINDERS" :key="item.value" class="publib-option">
        <input
          type="radio" name="publib-reminders" :value="item.value" :checked="reminders === item.value" :disabled="item.value === 'capitulo' && noChapters"
          @change="emit('change', { reminders: item.value })"
        />
        <span>
          <strong>{{ item.label }}</strong>
          <small>{{ item.value === 'capitulo' && noChapters ? 'Este livro não tem capítulos reconhecidos.' : item.help }}</small>
        </span>
      </label>
      <div v-if="reminders === 'paginas'" class="publib-segments" role="radiogroup" aria-label="Páginas entre os convites">
        <label v-for="count in REMINDER_PAGES" :key="count">
          <input type="radio" name="publib-every" :value="count" :checked="settings.every === count" @change="emit('change', { every: count })" />
          <span>{{ count }}</span>
        </label>
      </div>
      <p v-if="remindersOff && reminders !== 'desligados'" class="publib-zoomed">
        Desligados neste livro.
        <button type="button" @click="emit('remind')">Ligar de novo</button>
      </p>
    </fieldset>
    <p class="publib-keys">No teclado: espaço avança uma tela, Shift + espaço volta{{ view === 'pdf' ? ', e as setas passam a página' : ', e as teclas + e − mudam a letra' }}.</p>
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

.publib-size {
  display: flex;
  justify-content: space-between;
  margin: 0;
}

.publib-range {
  width: 100%;
  min-height: 44px;
  margin: 0;
  padding: 0;
}

.publib-segments {
  display: flex;
  gap: 0.4rem;
}

.publib-segments label {
  position: relative;
  flex: 1;
  margin: 0;
  font-weight: 500;
}

.publib-segments input {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  min-height: 0;
  margin: 0;
  opacity: 0;
  cursor: pointer;
}

.publib-segments span {
  display: grid;
  place-items: center;
  min-height: 44px;
  padding-inline: 0.4rem;
  border: 1px solid var(--color-border);
  border-radius: 8px;
  text-align: center;
}

.publib-segments input:checked + span {
  border-color: var(--color-text);
  box-shadow: inset 0 0 0 1px var(--color-text);
  font-weight: 700;
}

.publib-segments input:focus-visible + span {
  outline: 2px solid currentColor;
  outline-offset: 2px;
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

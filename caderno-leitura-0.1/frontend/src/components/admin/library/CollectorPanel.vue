<script setup lang="ts">
/** Coletor semanal (spec 131, US5): andamento, configuração, simulação e assuntos sem correspondência. */
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { libraryAdminApi } from '../../../api/publicLibrary'
import { errorMessage } from '../../../services/api'
import type { AdminTerm, CollectorSettings, CollectorState } from '../../../types/publicLibrary'
import { groupName, languageRows, runDate, weightsTotal } from '../../../utils/libraryCollector'
import { plural } from '../../../utils/libraryFormat'
import SubjectQueue from './SubjectQueue.vue'

defineProps<{ terms: AdminTerm[] }>()
const emit = defineEmits<{ changed: []; review: [] }>()

const POLL = 5000
const state = ref<CollectorState | null>(null)
const form = ref<CollectorSettings | null>(null)
const newLanguage = ref('')
const busy = ref(false)
const error = ref('')
const notice = ref('')
let timer: ReturnType<typeof setTimeout> | undefined
let waitingSince = 0

const rows = computed(() => (state.value ? languageRows(state.value.goals, state.value.week_published) : []))
const published = computed(() => rows.value.reduce((sum, r) => sum + r.done, 0))
const simulation = computed(() => state.value?.simulation ?? null)
const chosen = computed(() => simulation.value?.report.escolhidos ?? [])

function apply(next: CollectorState, keepForm = false) {
  state.value = next
  if (!keepForm || !form.value) form.value = structuredClone(next.settings)
}

async function run(action: () => Promise<unknown>, done: string) {
  busy.value = true
  error.value = notice.value = ''
  try {
    const result = await action()
    if (result && typeof result === 'object' && 'settings' in result) apply(result as CollectorState)
    notice.value = done
    return true
  } catch (err) {
    error.value = errorMessage(err)
    return false
  } finally {
    busy.value = false
  }
}

const load = () => run(() => libraryAdminApi.collector(), '')

function save() {
  void run(() => libraryAdminApi.saveCollector(form.value!), 'Configuração salva.').then((ok) => { if (ok) emit('changed') })
}

function addLanguage() {
  const code = newLanguage.value.trim().toLowerCase()
  if (!/^[a-z]{2,3}$/.test(code) || !form.value || code in form.value.weights) return
  form.value.weights = { ...form.value.weights, [code]: 5 }
  newLanguage.value = ''
}

async function simulate() {
  const previous = simulation.value?.started_at
  if (!await run(() => libraryAdminApi.simulateCollector(), 'A simulação começou. Leva cerca de um minuto; na primeira vez da semana, alguns minutos.')) return
  waitingSince = Date.now()
  const check = async () => {
    try {
      apply(await libraryAdminApi.collector(), true)
    } catch {
      // A próxima tentativa resolve; o erro de verdade aparece ao abrir a tela de novo.
    }
    const current = simulation.value
    if (current && current.started_at !== previous && !current.running) notice.value = current.outcome
    else if (Date.now() - waitingSince < 20 * 60_000) timer = setTimeout(check, POLL)
  }
  timer = setTimeout(check, POLL)
}

onMounted(load)
onUnmounted(() => clearTimeout(timer))
</script>

<template>
  <section aria-labelledby="adlib-collector-title">
    <div class="adlib-row"><h2 id="adlib-collector-title" class="adlib-grow">Coletor semanal</h2></div>
    <p v-if="error" class="notice error" role="alert">{{ error }}</p>
    <p v-if="notice" class="notice" role="status">{{ notice }}</p>

    <template v-if="state && form">
      <p v-if="state.blocked" class="notice error" role="alert">
        A fonte está parada. {{ state.blocked_reason }}
        <button type="button" class="secondary" :disabled="busy" @click="run(() => libraryAdminApi.unblockCollector(), 'Fonte religada.')">Religar a fonte</button>
      </p>
      <p v-else-if="state.not_before" class="notice">A fonte pediu para esperar até {{ runDate(state.not_before) }}.</p>

      <div class="panel adlib-status">
        <p>
          <strong>{{ state.settings.weekly_enabled ? 'Coleta semanal ligada' : 'Coleta semanal desligada' }}.</strong>
          Nesta semana: {{ published }} de {{ plural(state.settings.weekly_goal, 'livro publicado', 'livros publicados') }}.
        </p>
        <ul class="adcol-langs">
          <li v-for="row in rows" :key="row.code">
            <span>{{ row.name }}</span>
            <progress :value="row.done" :max="Math.max(1, row.goal)" :aria-label="`${row.name}: ${row.done} de ${row.goal}`" />
            <span>{{ row.done }} de {{ row.goal }}</span>
          </li>
        </ul>
        <p>
          Desde o começo: {{ plural(state.total_stages.publicada ?? 0, 'publicado', 'publicados') }},
          {{ state.total_stages.conferencia ?? 0 }} em conferência, {{ plural(state.total_stages.recusada ?? 0, 'recusado', 'recusados') }},
          {{ plural(state.total_stages.falhou ?? 0, 'falha', 'falhas') }}.
        </p>
        <button v-if="state.total_stages.conferencia" type="button" class="secondary" @click="emit('review')">Ver livros em conferência</button>
        <p v-if="state.last_run">
          Última coleta: {{ runDate(state.last_run.started_at) }}. {{ state.last_run.running ? 'Rodando agora.' : state.last_run.outcome }}
        </p>
        <details v-if="state.problems.length">
          <summary>Recusados e falhas mais recentes</summary>
          <ul><li v-for="(p, i) in state.problems" :key="i"><strong>{{ p.title }}</strong>: {{ p.reason }}</li></ul>
        </details>
      </div>

      <form class="adlib-form" @submit.prevent="save">
        <label class="adlib-check adlib-full"><input v-model="form.weekly_enabled" type="checkbox" /> Coletar livros toda semana</label>
        <div class="adlib-full">
          <label class="adlib-check"><input v-model="form.auto_publish" type="checkbox" /> Publicar sozinho os livros sem nenhuma dúvida</label>
          <p class="field-hint">
            Desligado, todo livro novo espera a sua aprovação.
            <template v-if="state.waiting_approval && !state.settings.auto_publish">
              Ao ligar e salvar, {{ plural(state.waiting_approval, 'livro que só espera isso é publicado', 'livros que só esperam isso são publicados') }}.
            </template>
          </p>
        </div>
        <div class="field"><label for="adcol-goal">Meta de livros por semana</label><input id="adcol-goal" v-model.number="form.weekly_goal" type="number" min="1" max="1000" required /></div>
        <div class="field">
          <label for="adcol-review">Livros com dúvida de direitos por semana</label>
          <input id="adcol-review" v-model.number="form.review_quota" type="number" min="0" max="100" required />
        </div>
        <div class="field"><label for="adcol-start">Começa às (hora)</label><input id="adcol-start" v-model.number="form.start_hour" type="number" min="0" max="23" required /></div>
        <div class="field"><label for="adcol-end">Termina às (hora)</label><input id="adcol-end" v-model.number="form.end_hour" type="number" min="1" max="24" required /></div>
        <div class="field"><label for="adcol-pause">Pausa entre downloads (segundos)</label><input id="adcol-pause" v-model.number="form.pause_seconds" type="number" min="5" max="600" required /></div>
        <div class="field"><label for="adcol-memory">Memória livre para começar (MB)</label><input id="adcol-memory" v-model.number="form.min_free_memory_mb" type="number" min="256" max="65536" required /></div>

        <fieldset class="adlib-full adlib-people">
          <legend>Peso de cada língua</legend>
          <p class="field-hint">Quanto maior o peso, mais livros da semana vão para a língua. Se faltar livro numa, as vagas passam para as outras.</p>
          <div class="adlib-person">
            <div v-for="(_, code) in form.weights" :key="code" class="field">
              <label :for="`adcol-w-${code}`">{{ groupName(String(code)) }}</label>
              <input :id="`adcol-w-${code}`" v-model.number="form.weights[code]" type="number" min="0" max="1000" required />
            </div>
          </div>
          <div class="adlib-row">
            <label class="visually-hidden" for="adcol-new">Código da nova língua</label>
            <input id="adcol-new" v-model="newLanguage" class="adcol-code" maxlength="3" placeholder="Código, como ru" @keydown.enter.prevent="addLanguage" />
            <button type="button" class="secondary" @click="addLanguage">Acrescentar língua</button>
          </div>
        </fieldset>
        <div class="adlib-full adlib-row">
          <button type="submit" class="primary" :disabled="busy || weightsTotal(form.weights) <= 0">Salvar configuração</button>
          <button type="button" class="secondary" :disabled="busy || simulation?.running" @click="simulate">Simular a semana</button>
        </div>
      </form>

      <div v-if="simulation" class="adlib-status">
        <h3>Última simulação</h3>
        <p>{{ runDate(simulation.started_at) }}. {{ simulation.running ? 'Rodando agora.' : simulation.outcome }}</p>
        <template v-if="chosen.length">
          <p>Entrariam: {{ Object.entries(simulation.report.escolhidos_por_lingua ?? {}).map(([c, n]) => `${groupName(c)} ${n}`).join(', ') }}.</p>
          <details>
            <summary>Ver os {{ chosen.length }} livros</summary>
            <ul>
              <li v-for="b in chosen" :key="b.codigo" :lang="b.lingua"><strong>{{ b.titulo }}</strong>{{ b.autor ? `, ${b.autor}` : '' }}{{ b.conferir ? ' (para conferir)' : '' }}</li>
            </ul>
          </details>
        </template>
      </div>

      <SubjectQueue :terms="terms" @changed="emit('changed'); load()" />
    </template>
  </section>
</template>

<style scoped>
.adcol-langs {
  list-style: none;
  margin: 0 0 1rem;
  padding: 0;
  display: grid;
  gap: 0.35rem;
}

.adcol-langs li {
  display: grid;
  grid-template-columns: minmax(5.5rem, 8rem) minmax(3rem, 1fr) auto;
  align-items: center;
  gap: 0.75rem;
}

.adcol-langs progress {
  width: 100%;
  height: 0.6rem;
  appearance: none;
  border: 1px solid var(--color-border);
  border-radius: 999px;
  background: transparent;
  overflow: hidden;
}

.adcol-langs progress::-webkit-progress-bar {
  background: transparent;
}

.adcol-langs progress::-webkit-progress-value {
  background: var(--color-accent);
}

.adcol-langs progress::-moz-progress-bar {
  background: var(--color-accent);
}

.adcol-code {
  width: 11rem;
}

summary {
  min-height: 44px;
  display: flex;
  align-items: center;
  cursor: pointer;
  color: var(--color-link);
}

details li {
  margin-bottom: 0.35rem;
  overflow-wrap: anywhere;
}
</style>

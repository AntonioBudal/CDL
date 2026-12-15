<script setup lang="ts">
import { uiLocale } from '../i18n/format.ts'
/**
 * F0.12.01 (spec 114): "Evolução das versões" — tela escondida (sem menu; só um botão no fim do Sobre), pública como
 * o Sobre e fora dos buscadores. Conteúdo do projeto, nunca do acervo.
 */
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import { VERSION_HISTORY, type RoadmapEntry } from '../data/versionHistory'
import { READING_HISTORY, type ReadingEntry } from '../data/readingHistory'
import { appVersion, parseSemver, roadmapOf } from '../utils/appVersion'

const current = appVersion()
const semver = parseSemver(current)
const currentRoadmap = roadmapOf(current)
const stage = computed(() => {
  const pre = semver?.prerelease ?? ''
  const match = /^alpha\.(\d+)$/.exec(pre)
  return match ? Number(match[1]) : null
})

function formatDate(iso: string): string {
  const [y, m, d] = iso.split('-').map(Number)
  return new Date(y!, (m ?? 1) - 1, d ?? 1).toLocaleDateString(uiLocale(), { day: 'numeric', month: 'short', year: 'numeric' })
}

function period(entry: RoadmapEntry): string {
  if (entry.status === 'in_progress') return `desde ${formatDate(entry.started)}`
  if (entry.closed) return `${formatDate(entry.started)} a ${formatDate(entry.closed)}`
  return `iniciado em ${formatDate(entry.started)}`
}

/** F0.12.x (spec 129): "Leitura 0.6" — fase da leitura de manuscritos, numerada à parte da versão do app. */
function readingNumber(entry: ReadingEntry): string {
  const parsed = parseSemver(entry.version)
  return parsed ? `Leitura ${parsed.major}.${parsed.minor}` : entry.version
}

const READING_STATUS: Record<ReadingEntry['status'], string> = {
  closed: 'Fechado',
  in_progress: 'Em andamento',
  planned: 'Planejado',
}

function readingPeriod(entry: ReadingEntry): string {
  if (!entry.started) return 'ainda sem data'
  if (entry.status === 'in_progress') return `desde ${formatDate(entry.started)}`
  return entry.closed ? `${formatDate(entry.started)} a ${formatDate(entry.closed)}` : `iniciado em ${formatDate(entry.started)}`
}

function stepsLabel(entry: ReadingEntry): string {
  if (!entry.steps) return ''
  return `${entry.steps.filter((s) => s.done).length} de ${entry.steps.length} passos entregues`
}

function featuresLabel(entry: RoadmapEntry): string {
  if (entry.featureCount === null) return ''
  if (entry.status === 'in_progress' && entry.features) {
    const done = entry.features.filter((f) => f.done).length
    return `${done} de ${entry.featureCount} features entregues`
  }
  return `${entry.featureCount} features`
}
</script>

<template>
  <section class="versions-view wrap" aria-labelledby="versions-heading">
    <RouterLink to="/sobre" class="versions-back">← Sobre o Leitorum</RouterLink>
    <header class="page-header">
      <p class="eyebrow">Bastidores</p>
      <h1 id="versions-heading">Evolução das versões</h1>
      <p class="versions-lead">
        Versão atual: <strong>v{{ current }}</strong>.
      </p>
      <p class="versions-muted">
        A numeração segue o <strong>Versionamento Semântico</strong>. O <code>0.</code> na frente diz que o Leitorum
        ainda não chegou à 1.0: ele ainda muda bastante de uma versão para outra. O segundo número
        (<code>{{ currentRoadmap || '0.12' }}</code>) é o roadmap, um conjunto de features planejadas juntas. O
        terceiro sobe com o que entra depois que o roadmap fecha.
        <template v-if="stage !== null">
          O final <code>alpha.{{ stage }}</code> conta quantas features desse roadmap já foram entregues; quando todas
          estiverem prontas e testadas, a versão vira <code>{{ currentRoadmap }}.0</code>.
        </template>
      </p>
    </header>

    <ol class="versions-timeline">
      <li v-for="entry in VERSION_HISTORY" :key="entry.roadmap">
        <article class="versions-entry" :class="{ 'is-current': entry.status === 'in_progress' }" :aria-labelledby="`v-${entry.roadmap}`">
          <header class="versions-entry-head">
            <h2 :id="`v-${entry.roadmap}`" class="versions-entry-title">
              <span class="versions-number">{{ entry.version }}</span>
              <span>{{ entry.title }}</span>
            </h2>
            <span class="versions-status">{{ entry.status === 'in_progress' ? 'Em andamento' : 'Fechado' }}</span>
          </header>
          <p class="versions-muted">
            {{ period(entry) }}<template v-if="featuresLabel(entry)"> · {{ featuresLabel(entry) }}</template>
          </p>
          <ul class="versions-highlights">
            <li v-for="item in entry.highlights" :key="item">{{ item }}</li>
          </ul>
          <ul v-if="entry.features" class="versions-features" aria-label="Features deste roadmap">
            <li v-for="feature in entry.features" :key="feature.id" :class="{ done: feature.done }">
              <span class="versions-feature-mark">{{ feature.done ? 'Entregue' : 'A fazer' }}</span>
              <span>{{ feature.id }} · {{ feature.title }}</span>
            </li>
          </ul>
          <div v-if="entry.patches?.length" class="versions-patches">
            <h3 class="versions-patches-title">Atualizações depois do fecho</h3>
            <div v-for="patch in [...entry.patches].reverse()" :key="patch.version" class="versions-patch">
              <p class="versions-muted"><strong class="versions-number">{{ patch.version }}</strong> · {{ formatDate(patch.date) }}</p>
              <ul class="versions-highlights">
                <li v-for="item in patch.highlights" :key="item">{{ item }}</li>
              </ul>
            </div>
          </div>
        </article>
      </li>
    </ol>

    <section class="versions-reading" aria-labelledby="reading-heading">
      <header class="page-header">
        <h2 id="reading-heading" class="versions-section-title">Leitura de manuscritos</h2>
        <p class="versions-muted">
          A digitalização lê fotos de páginas escritas à mão. O motor dessa leitura tem uma numeração própria,
          separada da versão do Leitorum: cada <strong>Leitura 0.N</strong> é uma fase do trabalho, do primeiro teste
          ao que está planejado. Os erros são medidos em bases públicas: redações em português (BRESSAY) e inglês
          fotografado (GNHK), sempre em páginas que os leitores nunca viram no treino.
        </p>
      </header>
      <ol class="versions-timeline">
        <li v-for="entry in READING_HISTORY" :key="entry.version">
          <article
            class="versions-entry"
            :class="{ 'is-current': entry.status === 'in_progress', 'is-planned': entry.status === 'planned' }"
            :aria-labelledby="`r-${entry.version}`"
          >
            <header class="versions-entry-head">
              <h3 :id="`r-${entry.version}`" class="versions-entry-title">
                <span class="versions-number">{{ readingNumber(entry) }}</span>
                <span>{{ entry.title }}</span>
              </h3>
              <span class="versions-status">{{ READING_STATUS[entry.status] }}</span>
            </header>
            <p class="versions-muted">
              {{ readingPeriod(entry) }}<template v-if="stepsLabel(entry)"> · {{ stepsLabel(entry) }}</template>
            </p>
            <ul class="versions-highlights">
              <li v-for="item in entry.highlights" :key="item">{{ item }}</li>
            </ul>
            <ul v-if="entry.steps" class="versions-features" aria-label="Passos desta fase">
              <li v-for="step in entry.steps" :key="step.title" :class="{ done: step.done }">
                <span class="versions-feature-mark">{{ step.done ? 'Entregue' : 'A fazer' }}</span>
                <span>{{ step.title }}</span>
              </li>
            </ul>
          </article>
        </li>
      </ol>
    </section>
  </section>
</template>

<style scoped>
.versions-view {
  max-width: 48rem;
  margin: 0 auto;
  padding-block: 1.5rem 3rem;
  display: flex;
  flex-direction: column;
  gap: 1rem;
  min-width: 0;
}
.versions-back {
  color: var(--color-link);
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  align-self: flex-start;
}
.versions-lead {
  font-size: 1.05rem;
  margin: 0.25rem 0;
}
.versions-muted {
  color: var(--color-muted);
  margin: 0.25rem 0;
}
.versions-timeline {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 0.75rem;
  border-left: 2px solid var(--color-border);
}
.versions-entry {
  margin-left: 1rem;
  padding: 0.75rem 1rem;
  border: 1px solid var(--color-border);
  border-radius: 8px;
  background: var(--color-surface);
  color: var(--color-text);
  min-width: 0;
  overflow-wrap: anywhere;
}
.versions-entry.is-current {
  border-color: var(--color-border-strong);
}
.versions-entry-head {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 0.25rem 0.75rem;
}
.versions-entry-title {
  margin: 0;
  font-size: 1.05rem;
  display: flex;
  flex-wrap: wrap;
  gap: 0.25rem 0.6rem;
}
.versions-number {
  font-variant-numeric: tabular-nums;
}
.versions-status {
  font-size: 0.8rem;
  font-weight: 600;
  padding: 0 0.6rem;
  border-radius: 999px;
  background: var(--color-selected-bg);
  color: var(--color-selected-text);
}
.versions-highlights {
  margin: 0.4rem 0 0;
  padding-left: 1.2rem;
}
.versions-features {
  list-style: none;
  margin: 0.6rem 0 0;
  padding: 0;
  display: grid;
  gap: 0.25rem;
  font-size: 0.92rem;
}
.versions-features li {
  display: flex;
  flex-wrap: wrap;
  gap: 0.25rem 0.5rem;
}
.versions-feature-mark {
  font-weight: 600;
  color: var(--color-muted);
  min-width: 5.5rem;
}
.versions-features li.done .versions-feature-mark {
  color: var(--color-text);
}
.versions-patches {
  margin-top: 0.75rem;
  padding-top: 0.5rem;
  border-top: 1px solid var(--color-border);
}
.versions-patches-title {
  margin: 0;
  font-size: 0.95rem;
}
.versions-reading {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  margin-top: 1.5rem;
  min-width: 0;
}
.versions-section-title {
  margin: 0;
}
.versions-entry.is-planned {
  border-style: dashed;
  background: transparent;
}
</style>

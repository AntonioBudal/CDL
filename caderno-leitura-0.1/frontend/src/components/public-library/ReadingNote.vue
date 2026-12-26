<script setup lang="ts">
/**
 * Janela de anotação do leitor (spec 138, US2 e US3). Livro e capítulo dos estudos só nascem ao salvar, e o servidor é quem os acha:
 * daqui vai só a posição do capítulo.
 */
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { libraryStudyApi } from '../../api/publicLibrary'
import { useAuth } from '../../composables/useAuth'
import { useInboxCount } from '../../composables/useInboxCount'
import type { NoteAnchor } from '../../composables/useReadingNotes'
import { api, ApiError, errorMessage } from '../../services/api'
import { SECTION_LABELS } from '../../types'
import { clearNoteDrafts, emptySections, hasDraft, hasSections, readNoteDraft, writeNoteDraft, type NotePath } from '../../utils/readingNoteDraft'
import type { ReadingChapter } from '../../utils/readingPosition'
import Drawer from '../ui/Drawer.vue'

const props = defineProps<{
  open: boolean; workId: number; title: string; language: string; chapters: readonly ReadingChapter[]
  /** Capítulo proposto e os que ficaram para depois. */
  target: NoteAnchor; pending: readonly string[]
  /** Páginas lidas do capítulo escolhido. */
  location: (anchor: NoteAnchor) => string
  /** Onde a pessoa está: "Página 12" ou "31% do livro". */
  source: string
}>()
const emit = defineEmits<{ close: []; saved: [anchor: NoteAnchor] }>()

const PATHS: { value: NotePath; label: string }[] = [
  { value: 'pensamento', label: 'Pensamento rápido' },
  { value: 'texto', label: 'Texto nas 4 seções' },
  { value: 'foto', label: 'Foto do papel' },
]
const PATH_KEY = 'leitorum_caminho_anotacao'

const auth = useAuth()
const { increment } = useInboxCount()
const route = useRoute()
const router = useRouter()
const user = computed(() => auth.user.value?.id ?? '')
const path = ref<NotePath>('pensamento')
const anchor = ref<NoteAnchor>(null)
const thought = ref('')
const sections = ref(emptySections())
const busy = ref(false)
const error = ref('')
const expired = ref(false)
const camera = ref<'verificando' | 'pronta' | 'ausente'>('verificando')
const form = ref<HTMLFormElement | null>(null)
let closed = false

const first = computed(() => {
  const wanted = new Set([props.target, ...props.pending])
  return props.chapters.filter((c) => wanted.has(c.anchor))
})
const others = computed(() => props.chapters.filter((c) => !first.value.includes(c)))
const canSave = computed(() => !busy.value && (path.value === 'pensamento' ? thought.value.trim() !== '' : hasSections(sections.value)))
const photoLink = computed(() => ({ path: '/digitalizar', query: { obra: String(props.workId), ...(anchor.value ? { capitulo: anchor.value } : {}) } }))

function lastPath(): NotePath {
  try {
    const saved = window.localStorage.getItem(PATH_KEY)
    return PATHS.find((p) => p.value === saved)?.value ?? 'pensamento'
  } catch {
    return 'pensamento'
  }
}

function choose(next: NotePath) {
  path.value = next
  error.value = ''
  try {
    window.localStorage.setItem(PATH_KEY, next)
  } catch {
    // bloqueado: a janela abre sempre no pensamento rápido
  }
  if (next !== 'foto') focusField()
}

/** Depois da gaveta, que põe o foco no primeiro campo dela. */
const focusField = () => setTimeout(() => form.value?.querySelector('textarea')?.focus(), 0)

watch(() => props.open, async (isOpen) => {
  if (!isOpen) return
  const draft = readNoteDraft(user.value, props.workId)
  const kept = hasDraft(draft)
  thought.value = draft.thought
  sections.value = draft.sections
  path.value = kept ? draft.path : lastPath()
  // Um texto já começado continua no capítulo dele.
  anchor.value = kept && props.chapters.some((c) => c.anchor === draft.anchor) ? draft.anchor : props.target
  error.value = ''
  expired.value = false
  await nextTick()
  if (path.value !== 'foto') focusField()
  if (camera.value === 'pronta') return
  try {
    camera.value = (await api.getDigitizeStatus()).available ? 'pronta' : 'ausente'
  } catch {
    camera.value = 'ausente'
  }
}, { immediate: true })

function keep() {
  if (!user.value || !props.open) return
  writeNoteDraft({ user: user.value, work: props.workId, anchor: anchor.value, path: path.value, thought: thought.value, sections: sections.value })
}
watch([thought, sections, anchor, path], keep, { deep: true })

async function save() {
  if (path.value === 'foto' || !canSave.value) return
  busy.value = true
  error.value = ''
  expired.value = false
  const kind = path.value
  const where = anchor.value
  let sent = false
  try {
    const { book_id, chapter_id } = await libraryStudyApi.chapter(props.workId, where)
    sent = true
    if (kind === 'pensamento') {
      await api.createInboxCapture({ content: thought.value.trim(), source_hint: props.source, book_id, chapter_id })
      increment()
      thought.value = ''
    } else {
      await api.createStudy({ chapter_id, title: null, location: props.location(where), source_response: '', notes: '', ...sections.value })
      sections.value = emptySections()
    }
    if (!thought.value.trim() && !hasSections(sections.value)) clearNoteDrafts(props.workId)
    else keep()
    if (!closed) emit('saved', where)
  } catch (err) {
    expired.value = err instanceof ApiError && err.status === 401
    error.value = expired.value ? 'Sua sessão terminou. Entre de novo para salvar. O texto fica guardado nesta aba.'
      : sent && err instanceof ApiError && err.status === 0
        ? 'Não foi possível confirmar o salvamento. O texto continua aqui. Confira nos seus estudos antes de salvar de novo.'
        : `${errorMessage(err)} O texto continua aqui.`
  } finally {
    busy.value = false
  }
}

async function signIn() {
  keep()
  await auth.checkAuth(true)
  await router.push({ path: '/login', query: { redirect: route.fullPath } })
}

function onKey(event: KeyboardEvent) {
  if (props.open && (event.ctrlKey || event.metaKey) && event.key === 'Enter') {
    event.preventDefault()
    void save()
  }
}

onMounted(() => document.addEventListener('keydown', onKey))
onBeforeUnmount(() => {
  closed = true
  document.removeEventListener('keydown', onKey)
})
</script>

<template>
  <Drawer :open="open" title="Anotar" width="560px" @close="emit('close')">
    <form ref="form" class="publib-note" @submit.prevent="save">
      <p class="publib-note-book" :lang="language">{{ title }}</p>
      <div v-if="chapters.length" class="publib-note-field">
        <label for="publib-note-chapter">Capítulo</label>
        <select id="publib-note-chapter" v-model="anchor" :lang="language" :disabled="busy">
          <optgroup v-if="first.length > 1" label="Para anotar">
            <option v-for="c in first" :key="c.anchor" :value="c.anchor">{{ c.title }}</option>
          </optgroup>
          <template v-else>
            <option v-for="c in first" :key="c.anchor" :value="c.anchor">{{ c.title }}</option>
          </template>
          <optgroup v-if="others.length" label="Outros capítulos">
            <option v-for="c in others" :key="c.anchor" :value="c.anchor">{{ c.title }}</option>
          </optgroup>
        </select>
      </div>
      <p v-else class="publib-note-help">Este livro não tem capítulos reconhecidos. A anotação vai para “Anotações de leitura”.</p>

      <fieldset class="publib-note-paths" :disabled="busy">
        <legend>Como anotar</legend>
        <label v-for="item in PATHS" :key="item.value">
          <input type="radio" name="publib-note-path" :value="item.value" :checked="path === item.value" @change="choose(item.value)" />
          <span>{{ item.label }}</span>
        </label>
      </fieldset>

      <div v-if="path === 'pensamento'" class="publib-note-field">
        <label for="publib-note-thought">O que ficou deste trecho?</label>
        <textarea id="publib-note-thought" v-model="thought" rows="6" maxlength="20000" :disabled="busy" />
        <p class="publib-note-help">Vai para a caixa de entrada e para a bandeja do capítulo. Fonte: {{ source }}.</p>
      </div>
      <template v-else-if="path === 'texto'">
        <div v-for="section in SECTION_LABELS" :key="section.key" class="publib-note-field">
          <label :for="`publib-note-${section.key}`">{{ section.label }}</label>
          <textarea :id="`publib-note-${section.key}`" v-model="sections[section.key]" rows="3" :disabled="busy" />
        </div>
        <p class="publib-note-help">Preencha ao menos uma. Vira um estudo em rascunho neste capítulo.</p>
      </template>
      <div v-else class="publib-note-field">
        <p>Fotografe a página do seu caderno. O Leitorum lê o texto, você confere e salva no capítulo escolhido. Depois, volta para o livro.</p>
        <p v-if="camera === 'ausente'" class="notice" role="status">A leitura de fotos não está disponível nesta instalação. Use um dos outros caminhos.</p>
        <RouterLink v-else :to="photoLink" class="button primary" @click="emit('close')">Abrir “Digitalizar caderno”</RouterLink>
      </div>

      <div v-if="error" class="notice error" role="alert">
        <p>{{ error }}</p>
        <button v-if="expired" type="button" @click="signIn">Entrar de novo</button>
      </div>
      <div v-if="path !== 'foto'" class="publib-note-actions">
        <button type="submit" class="primary" :disabled="!canSave">{{ busy ? 'Salvando…' : 'Salvar' }}</button>
        <button type="button" class="quiet" :disabled="busy" @click="emit('close')">Voltar à leitura</button>
      </div>
    </form>
  </Drawer>
</template>

<style scoped>
.publib-note {
  display: grid;
  gap: 1rem;
}

.publib-note p {
  margin: 0;
}

.publib-note-book {
  font-weight: 600;
  overflow-wrap: anywhere;
}

.publib-note-field {
  display: grid;
  gap: 0.35rem;
  min-width: 0;
}

.publib-note-field label,
.publib-note-paths legend {
  margin: 0;
  padding: 0;
  font-weight: 600;
}

.publib-note-field select,
.publib-note-field textarea {
  width: 100%;
  min-width: 0;
  min-height: 44px;
  font-size: 1rem;
}

.publib-note-field textarea {
  resize: vertical;
}

.publib-note-help {
  color: var(--color-muted);
  font-size: 0.875rem;
}

.publib-note-paths {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
  margin: 0;
  padding: 0;
  border: 0;
}

.publib-note-paths legend {
  margin-bottom: 0.35rem;
}

.publib-note-paths label {
  position: relative;
  flex: 1 1 9.5rem;
  margin: 0;
  font-weight: 500;
  font-size: 0.9375rem;
}

.publib-note-paths input {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  min-height: 0;
  margin: 0;
  opacity: 0;
  cursor: pointer;
}

.publib-note-paths span {
  display: grid;
  place-items: center;
  height: 100%;
  min-height: 44px;
  padding-inline: 0.35rem;
  border: 1px solid var(--color-border);
  border-radius: 8px;
  text-align: center;
}

.publib-note-paths input:checked + span {
  border-color: var(--color-text);
  box-shadow: inset 0 0 0 1px var(--color-text);
  font-weight: 700;
}

.publib-note-paths input:focus-visible + span {
  outline: 2px solid currentColor;
  outline-offset: 2px;
}

.publib-note-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.publib-note :is(button, .button) {
  min-height: 44px;
}
</style>

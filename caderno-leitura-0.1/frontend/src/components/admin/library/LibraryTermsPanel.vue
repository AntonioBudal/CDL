<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { libraryAdminApi } from '../../../api/publicLibrary'
import { errorMessage } from '../../../services/api'
import type { AdminTerm, TermKind } from '../../../types/publicLibrary'
import { FILTER_LABELS } from '../../../utils/libraryFilters'
import { normalizeText, splitNames } from '../../../utils/libraryAdmin'
import { plural } from '../../../utils/libraryFormat'
import TermPicker from './TermPicker.vue'

const props = defineProps<{ terms: AdminTerm[] }>()
const emit = defineEmits<{ changed: [] }>()

const KINDS: TermKind[] = ['tema', 'categoria', 'epoca', 'lugar', 'genero']
const TREE: TermKind[] = ['categoria', 'epoca', 'lugar']
const kind = ref<TermKind>('tema')
const query = ref('')
const editing = ref<AdminTerm | 'new' | null>(null)
const form = reactive({ pt: '', en: '', synPt: '', synEn: '', parent: [] as number[], related: [] as number[], active: true })
const mergeTarget = ref<number[]>([])
const error = ref('')
const notice = ref('')
const busy = ref(false)

const current = computed(() => (editing.value && editing.value !== 'new' ? editing.value : null))
const shown = computed(() => {
  const needle = normalizeText(query.value)
  return props.terms.filter((t) => t.kind === kind.value && (!needle ||
    [...Object.values(t.names), ...Object.values(t.synonyms).flat()].some((n) => normalizeText(n).includes(needle))))
})
const sameKind = computed(() => props.terms.filter((t) => t.kind === kind.value && t.id !== current.value?.id))
const themes = computed(() => props.terms.filter((t) => t.kind === 'tema' && t.id !== current.value?.id))

function edit(term: AdminTerm | 'new') {
  const t = term === 'new' ? null : term
  editing.value = term
  Object.assign(form, {
    pt: t?.names.pt ?? '', en: t?.names.en ?? '', synPt: (t?.synonyms.pt ?? []).join('; '), synEn: (t?.synonyms.en ?? []).join('; '),
    parent: t?.parent_id ? [t.parent_id] : [], related: [...(t?.related_ids ?? [])], active: t?.is_active ?? true,
  })
  mergeTarget.value = []
  error.value = notice.value = ''
}

async function run(action: () => Promise<AdminTerm>, done: (term: AdminTerm) => string) {
  busy.value = true
  error.value = ''
  try {
    const term = await action()
    editing.value = null
    notice.value = done(term)
    emit('changed')
  } catch (err) {
    error.value = errorMessage(err)
  } finally {
    busy.value = false
  }
}

function save() {
  const old = current.value
  // Outras línguas que a tela não mostra são mantidas como estão.
  const names: Record<string, string> = { ...old?.names, pt: form.pt.trim() }
  if (form.en.trim()) names.en = form.en.trim()
  else delete names.en
  const payload = {
    names, synonyms: { ...old?.synonyms, pt: splitNames(form.synPt), en: splitNames(form.synEn) },
    parent_id: form.parent[0] ?? null, related_ids: form.related,
  }
  void run(
    () => (old ? libraryAdminApi.updateTerm(old.id, { ...payload, is_active: form.active }) : libraryAdminApi.createTerm({ ...payload, kind: kind.value })),
    (t) => `“${t.label}” salvo.`)
}

function merge() {
  const target = mergeTarget.value[0]
  if (current.value && target) void run(() => libraryAdminApi.mergeTerm(current.value!.id, target), (t) => `Livros e sinônimos passados para “${t.label}”.`)
}
</script>

<template>
  <section aria-labelledby="adlib-terms-title">
    <div class="adlib-row">
      <h2 id="adlib-terms-title" class="adlib-grow">{{ editing ? (current ? current.label : 'Novo termo') : 'Vocabulário' }}</h2>
      <button v-if="editing" type="button" class="secondary" @click="editing = null">Voltar para a lista</button>
      <button v-else type="button" class="primary" @click="edit('new')">Novo termo</button>
    </div>
    <p v-if="error" class="notice error" role="alert">{{ error }}</p>
    <p v-if="notice && !editing" class="notice" role="status">{{ notice }}</p>

    <div v-if="!editing || editing === 'new'" class="field">
      <label for="adlib-kind">Tipo</label>
      <select id="adlib-kind" v-model="kind" class="adlib-auto"><option v-for="k in KINDS" :key="k" :value="k">{{ FILTER_LABELS[k] }}</option></select>
    </div>

    <template v-if="!editing">
      <div class="field"><label for="adlib-term-search">Buscar por nome ou sinônimo</label><input id="adlib-term-search" v-model="query" type="search" /></div>
      <ul class="adlib-list">
        <li v-for="term in shown" :key="term.id">
          <button type="button" class="quiet adlib-item" @click="edit(term)">
            <strong>{{ term.label }}{{ term.is_active ? '' : ' (desligado)' }}</strong>
            <span>{{ [plural(term.count, 'livro', 'livros'), ...Object.values(term.synonyms).flat()].join(' · ') }}</span>
          </button>
        </li>
      </ul>
    </template>

    <form v-else class="adlib-form" @submit.prevent="save">
      <div class="field"><label for="adlib-pt">Nome em português</label><input id="adlib-pt" v-model="form.pt" required maxlength="120" /></div>
      <div class="field"><label for="adlib-en">Nome em inglês</label><input id="adlib-en" v-model="form.en" maxlength="120" /></div>
      <div class="field"><label for="adlib-syn-pt">Sinônimos em português, separados por ponto e vírgula</label><textarea id="adlib-syn-pt" v-model="form.synPt" rows="2" /></div>
      <div class="field"><label for="adlib-syn-en">Sinônimos em inglês, separados por ponto e vírgula</label><textarea id="adlib-syn-en" v-model="form.synEn" rows="2" /></div>
      <TermPicker v-if="TREE.includes(kind)" v-model="form.parent" class="adlib-full" :terms="sameKind" input-id="adlib-parent" label="Fica dentro de" single />
      <TermPicker v-if="kind === 'tema'" v-model="form.related" class="adlib-full" :terms="themes" input-id="adlib-related" label="Temas próximos" />
      <label v-if="current" class="adlib-check adlib-full"><input v-model="form.active" type="checkbox" /> Mostrar na biblioteca</label>
      <div class="adlib-full"><button type="submit" class="primary" :disabled="busy">Salvar termo</button></div>
      <div v-if="current" class="panel adlib-full">
        <TermPicker v-model="mergeTarget" :terms="sameKind" input-id="adlib-merge" label="Juntar em outro termo" single />
        <p class="field-hint">Os livros e sinônimos passam para o outro termo, e o endereço antigo leva a ele. Não dá para desfazer.</p>
        <button type="button" class="secondary" :disabled="busy || !mergeTarget.length" @click="merge">Juntar</button>
      </div>
    </form>
  </section>
</template>

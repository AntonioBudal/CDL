<script setup lang="ts">
import { onMounted, reactive, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'
import { libraryAdminApi } from '../../../api/publicLibrary'
import { errorMessage } from '../../../services/api'
import type { AdminTerm, AdminWork, AdminWorkRow, PersonRole, WorkInput, WorkStatus } from '../../../types/publicLibrary'
import { emptyPerson, emptyWork, parseYear, STATUS_LABELS, workToInput } from '../../../utils/libraryAdmin'
import { fileSize, plural } from '../../../utils/libraryFormat'
import TermPicker from './TermPicker.vue'

const props = defineProps<{ terms: AdminTerm[]; initialStatus?: WorkStatus | '' }>()
const emit = defineEmits<{ changed: [] }>()

const ROLES: Record<PersonRole, string> = {
  autor: 'Autor', tradutor: 'Tradutor', organizador: 'Organizador', ilustrador: 'Ilustrador', prefaciador: 'Prefaciador',
}
const LICENSES: Record<string, string> = {
  '': 'Nenhuma (domínio público)', cc0: 'CC0', 'cc-by': 'CC BY', 'cc-by-sa': 'CC BY-SA', 'cc-by-nd': 'CC BY-ND',
  'cc-by-nc': 'CC BY-NC', 'cc-by-nc-sa': 'CC BY-NC-SA', 'cc-by-nc-nd': 'CC BY-NC-ND', reservados: 'Todos os direitos reservados',
}

const list = ref<AdminWorkRow[]>([])
const total = ref(0)
const query = reactive({ estado: props.initialStatus ?? '', q: '', pagina: 1 })
const current = ref<AdminWork | null>(null)
const form = ref<WorkInput | null>(null)
const busy = ref(false)
const error = ref('')
const notice = ref('')
const justification = ref('')
const withdrawReason = ref('')
let typing: ReturnType<typeof setTimeout> | undefined

async function loadList() {
  try {
    const result = await libraryAdminApi.works(query)
    list.value = result.items
    total.value = result.total
  } catch (err) {
    error.value = errorMessage(err)
  }
}

async function run(action: () => Promise<AdminWork>, done: string) {
  busy.value = true
  error.value = ''
  notice.value = ''
  try {
    show(await action())
    notice.value = done
  } catch (err) {
    error.value = errorMessage(err)
    if (current.value) await libraryAdminApi.work(current.value.id).then((w) => { current.value = w }, () => undefined)
  } finally {
    busy.value = false
    void loadList()
    emit('changed')
  }
}

function show(work: AdminWork) {
  current.value = work
  form.value = workToInput(work)
}

function startNew() {
  current.value = null
  form.value = emptyWork()
  error.value = notice.value = ''
}

function open(id: number) {
  void run(() => libraryAdminApi.work(id), '')
}

function close() {
  current.value = form.value = null
  error.value = notice.value = ''
}

function save() {
  const payload = { ...form.value!, people: form.value!.people.filter((p) => p.name.trim() || p.is_anonymous).map((p) => ({ ...p, name: p.name.trim() || 'Anônimo' })) }
  const id = current.value?.id
  void run(() => (id ? libraryAdminApi.updateWork(id, payload) : libraryAdminApi.createWork(payload)), 'Ficha salva.')
}

function upload(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  const id = current.value?.id
  input.value = ''
  if (file && id) void run(() => libraryAdminApi.uploadFile(id, file), 'PDF recebido.')
}

function publish() {
  const id = current.value!.id
  void run(() => libraryAdminApi.publish(id, justification.value), 'Livro publicado.').then(() => { justification.value = '' })
}

function withdraw() {
  const id = current.value!.id
  void run(() => libraryAdminApi.withdraw(id, withdrawReason.value), 'Livro retirado. O coletor não o traz de volta.').then(() => { withdrawReason.value = '' })
}

watch(() => query.estado, () => { query.pagina = 1; void loadList() })
function onSearch() {
  clearTimeout(typing)
  typing = setTimeout(() => { query.pagina = 1; void loadList() }, 300)
}
function turn(step: number) {
  query.pagina += step
  void loadList()
}
onMounted(loadList)
</script>

<template>
  <section aria-labelledby="adlib-works-title">
    <div class="adlib-row">
      <h2 id="adlib-works-title" class="adlib-grow">{{ form ? (current ? current.title : 'Novo livro') : 'Livros' }}</h2>
      <button v-if="form" type="button" class="secondary" @click="close">Voltar para a lista</button>
      <button v-else type="button" class="primary" @click="startNew">Novo livro</button>
    </div>
    <p v-if="error" class="notice error" role="alert">{{ error }}</p>
    <p v-if="notice" class="notice" role="status">{{ notice }}</p>

    <template v-if="!form">
      <div class="adlib-row">
        <label class="visually-hidden" for="adlib-search">Buscar livro pelo título</label>
        <input id="adlib-search" v-model="query.q" class="adlib-grow" type="search" placeholder="Título" @input="onSearch" />
        <label class="visually-hidden" for="adlib-status">Estado</label>
        <select id="adlib-status" v-model="query.estado" class="adlib-auto">
          <option value="">Todos os estados</option>
          <option v-for="(label, value) in STATUS_LABELS" :key="value" :value="value">{{ label }}</option>
        </select>
      </div>
      <p>{{ plural(total, 'livro', 'livros') }}</p>
      <ul class="adlib-list">
        <li v-for="row in list" :key="row.id">
          <button type="button" class="quiet adlib-item" @click="open(row.id)">
            <strong>{{ row.title }}</strong>
            <span>{{ [row.authors.join(', '), row.language, STATUS_LABELS[row.status], plural(row.downloads, 'download', 'downloads')].filter(Boolean).join(' · ') }}</span>
            <span v-if="row.status === 'conferencia'">{{ row.status_reason }}</span>
          </button>
        </li>
      </ul>
      <div v-if="total > 50" class="adlib-row">
        <button type="button" class="secondary" :disabled="query.pagina <= 1" @click="turn(-1)">Anterior</button>
        <span>Página {{ query.pagina }}</span>
        <button type="button" class="secondary" :disabled="query.pagina * 50 >= total" @click="turn(1)">Próxima</button>
      </div>
    </template>

    <template v-else>
      <div v-if="current" class="panel adlib-status">
        <p><strong>{{ STATUS_LABELS[current.status as WorkStatus] }}</strong><template v-if="current.status_reason">: {{ current.status_reason }}</template></p>
        <img
          :key="`${current.id}-${current.updated_at}`" class="adlib-cover" alt="" width="240" height="360"
          :src="`/api/admin/biblioteca/obras/${current.id}/capa?v=${encodeURIComponent(current.updated_at)}`"
          @error="($event.target as HTMLElement).hidden = true"
        />
        <p>
          Direitos: {{ { livre: 'livre para publicar', conferir: 'precisa de conferência', recusado: 'não pode ser publicado' }[current.rights.status] }}.
          {{ current.rights.reasons.join(' ') }}
        </p>
        <p v-if="current.rights_note">Conferido por {{ current.rights_reviewed_by }}: {{ current.rights_note }}</p>
        <p v-if="current.file">PDF: {{ fileSize(current.file.size) }}, {{ plural(current.file.pages ?? 0, 'página', 'páginas') }}. {{ current.file_warnings }}
          <a :href="libraryAdminApi.fileUrl(current.id)" target="_blank" rel="noopener" class="adlib-link">Abrir o PDF</a>
        </p>
        <p v-else-if="current.file_missing" class="notice error">O PDF está no catálogo, mas sumiu do HD. Envie de novo.</p>
        <div class="field">
          <label for="adlib-file">{{ current.file ? 'Trocar o PDF' : 'Enviar o PDF' }}</label>
          <input id="adlib-file" type="file" accept="application/pdf,.pdf" :disabled="busy" @change="upload" />
        </div>
        <template v-if="current.status !== 'publicada'">
          <div v-if="current.rights.status === 'conferir' || current.file_warnings" class="field">
            <label for="adlib-justify">Justificativa da conferência (mínimo de 20 letras)</label>
            <textarea id="adlib-justify" v-model="justification" rows="2" maxlength="2000" />
          </div>
          <button type="button" class="primary" :disabled="busy || current.rights.status === 'recusado'" @click="publish">Publicar</button>
        </template>
        <template v-if="current.status === 'publicada' || current.status === 'conferencia'">
          <p v-if="current.status === 'publicada'"><RouterLink :to="`/biblioteca/obra/${current.slug}`" class="adlib-link">Ver na biblioteca</RouterLink></p>
          <div class="field">
            <label for="adlib-withdraw">{{ current.status === 'publicada' ? 'Motivo para tirar do ar' : 'Motivo para recusar' }}</label>
            <input id="adlib-withdraw" v-model="withdrawReason" type="text" maxlength="500" />
          </div>
          <button type="button" class="secondary" :disabled="busy || withdrawReason.trim().length < 3" @click="withdraw">{{ current.status === 'publicada' ? 'Tirar do ar' : 'Recusar' }}</button>
        </template>
      </div>

      <form class="adlib-form" @submit.prevent="save">
        <div class="field adlib-full"><label for="adlib-title">Título</label><input id="adlib-title" v-model="form.title" required maxlength="500" /></div>
        <div class="field"><label for="adlib-subtitle">Subtítulo</label><input id="adlib-subtitle" v-model="form.subtitle" maxlength="500" /></div>
        <div class="field"><label for="adlib-original">Título original</label><input id="adlib-original" v-model="form.original_title" maxlength="500" /></div>
        <div class="field"><label for="adlib-lang">Língua (código, como pt ou en)</label><input id="adlib-lang" v-model="form.language" required pattern="[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})?" /></div>
        <div class="field"><label for="adlib-year">Ano desta edição</label><input id="adlib-year" type="number" :value="form.year ?? ''" @input="form.year = parseYear(($event.target as HTMLInputElement).value)" /></div>

        <fieldset class="adlib-full adlib-people">
          <legend>Pessoas</legend>
          <p class="field-hint">Inclua tradutor, ilustrador e autor do prefácio: todos contam para os direitos.</p>
          <div v-for="(person, i) in form.people" :key="i" class="adlib-person">
            <div class="field"><label :for="`adlib-name-${i}`">Nome</label><input :id="`adlib-name-${i}`" v-model="person.name" maxlength="200" /></div>
            <div class="field">
              <label :for="`adlib-role-${i}`">Papel</label>
              <select :id="`adlib-role-${i}`" v-model="person.role"><option v-for="(label, value) in ROLES" :key="value" :value="value">{{ label }}</option></select>
            </div>
            <div class="field"><label :for="`adlib-birth-${i}`">Nasceu em</label><input :id="`adlib-birth-${i}`" type="number" :value="person.birth_year ?? ''" @input="person.birth_year = parseYear(($event.target as HTMLInputElement).value)" /></div>
            <div class="field"><label :for="`adlib-death-${i}`">Morreu em</label><input :id="`adlib-death-${i}`" type="number" :value="person.death_year ?? ''" @input="person.death_year = parseYear(($event.target as HTMLInputElement).value)" /></div>
            <button type="button" class="quiet" @click="form.people.splice(i, 1)">Tirar</button>
          </div>
          <button type="button" class="secondary" @click="form.people.push(emptyPerson())">Acrescentar pessoa</button>
        </fieldset>

        <TermPicker v-model="form.term_ids" class="adlib-full" :terms="terms" input-id="adlib-terms" label="Categorias, temas, época, lugar e gênero" />
        <div class="field adlib-full"><label for="adlib-desc">Descrição</label><textarea id="adlib-desc" v-model="form.description" rows="4" maxlength="5000" /></div>
        <div class="field">
          <label for="adlib-license">Licença</label>
          <select id="adlib-license" v-model="form.license_code"><option v-for="(label, value) in LICENSES" :key="value" :value="value">{{ label }}</option></select>
        </div>
        <div class="field"><label for="adlib-license-url">Endereço da licença</label><input id="adlib-license-url" v-model="form.license_url" type="url" /></div>
        <div class="field"><label for="adlib-source">Fonte</label><input id="adlib-source" v-model="form.source_name" maxlength="200" /></div>
        <div class="field"><label for="adlib-source-url">Endereço na fonte</label><input id="adlib-source-url" v-model="form.source_url" type="url" /></div>
        <div class="field adlib-full">
          <label for="adlib-group">Nome comum das edições (opcional)</label>
          <p class="field-hint">Livros com o mesmo nome aqui aparecem juntos em “Outras edições e línguas”.</p>
          <input id="adlib-group" v-model="form.group_key" maxlength="200" />
        </div>
        <div class="adlib-full"><button type="submit" class="primary" :disabled="busy">{{ busy ? 'Salvando…' : 'Salvar ficha' }}</button></div>
      </form>
    </template>
  </section>
</template>

<style scoped>
.adlib-cover {
  width: 8rem;
  height: auto;
  border-radius: 2px 5px 5px 2px;
}
</style>

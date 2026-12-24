<script setup lang="ts">
/** Assuntos da fonte que ainda não têm termo nosso (spec 131, US4): uma decisão vale para todos os livros com eles. */
import { onMounted, ref } from 'vue'
import { libraryAdminApi } from '../../../api/publicLibrary'
import { errorMessage } from '../../../services/api'
import type { AdminTerm, SubjectRow } from '../../../types/publicLibrary'
import { plural } from '../../../utils/libraryFormat'
import TermPicker from './TermPicker.vue'

defineProps<{ terms: AdminTerm[] }>()
const emit = defineEmits<{ changed: [] }>()

const rows = ref<SubjectRow[]>([])
const current = ref<SubjectRow | null>(null)
const chosen = ref<number[]>([])
const busy = ref(false)
const error = ref('')
const notice = ref('')

async function load() {
  try {
    rows.value = await libraryAdminApi.subjects()
  } catch (err) {
    error.value = errorMessage(err)
  }
}

function open(row: SubjectRow) {
  current.value = current.value === row ? null : row
  chosen.value = []
  error.value = notice.value = ''
}

async function decide(termIds: number[]) {
  busy.value = true
  error.value = ''
  try {
    const result = await libraryAdminApi.decideSubject({ ...current.value!, term_ids: termIds })
    notice.value = `“${current.value!.value}” decidido. ${plural(result.reclassified, 'livro reclassificado', 'livros reclassificados')}, ${plural(result.published, 'publicado', 'publicados')}.`
    current.value = null
    await load()
    if (result.reclassified) emit('changed')
  } catch (err) {
    error.value = errorMessage(err)
  } finally {
    busy.value = false
  }
}
onMounted(load)
</script>

<template>
  <div>
    <h3>Assuntos sem correspondência</h3>
    <p>Escolha para onde vai cada assunto da fonte. A decisão vale para os livros que já vieram e para os próximos.</p>
    <p v-if="error" class="notice error" role="alert">{{ error }}</p>
    <p v-if="notice" class="notice" role="status">{{ notice }}</p>
    <p v-if="!rows.length">Nenhum assunto esperando.</p>
    <ul v-else class="adlib-list">
      <li v-for="row in rows" :key="`${row.scheme}:${row.value}`">
        <button type="button" class="quiet adlib-item" :aria-expanded="current === row" @click="open(row)">
          <strong lang="en">{{ row.value }}</strong><span>{{ plural(row.books, 'livro', 'livros') }}</span>
        </button>
        <div v-if="current === row" class="panel">
          <TermPicker v-model="chosen" :terms="terms" input-id="adsub-terms" label="Termos da nossa biblioteca" />
          <div class="adlib-row">
            <button type="button" class="primary" :disabled="busy || !chosen.length" @click="decide(chosen)">Salvar</button>
            <button type="button" class="secondary" :disabled="busy" @click="decide([])">Ignorar este assunto</button>
          </div>
        </div>
      </li>
    </ul>
  </div>
</template>

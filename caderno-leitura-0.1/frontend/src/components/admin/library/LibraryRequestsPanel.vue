<script setup lang="ts">
import { reactive, ref, watch } from 'vue'
import { libraryAdminApi } from '../../../api/publicLibrary'
import { formatDate } from '../../../i18n/format'
import { errorMessage } from '../../../services/api'
import type { RemovalReason, RemovalRequest } from '../../../types/publicLibrary'
import { STATUS_LABELS } from '../../../utils/libraryAdmin'

const emit = defineEmits<{ changed: [] }>()
const REASONS: Record<RemovalReason, string> = { direitos: 'Direitos', dados_errados: 'Dados errados', arquivo_ruim: 'Arquivo ruim', outro: 'Outro' }
const OUTCOMES: Record<string, string> = { retirado: 'Tirar o livro do ar', corrigido: 'Problema corrigido', recusado: 'Pedido recusado' }

const closed = ref(false)
const items = ref<RemovalRequest[]>([])
const answers = reactive<Record<number, { outcome: string; note: string }>>({})
const error = ref('')
const loaded = ref(false)

async function load() {
  error.value = ''
  try {
    const found = await libraryAdminApi.requests(closed.value)
    for (const item of found) answers[item.id] ??= { outcome: 'retirado', note: '' }
    items.value = found
    loaded.value = true
  } catch (err) {
    error.value = errorMessage(err)
  }
}

async function finish(item: RemovalRequest) {
  error.value = ''
  try {
    await libraryAdminApi.closeRequest(item.id, answers[item.id]!.outcome, answers[item.id]!.note)
    await load()
    emit('changed')
  } catch (err) {
    error.value = errorMessage(err)
  }
}

watch(closed, load, { immediate: true })
</script>

<template>
  <section aria-labelledby="adlib-requests-title">
    <div class="adlib-row">
      <h2 id="adlib-requests-title" class="adlib-grow">Pedidos de remoção</h2>
      <label class="adlib-check"><input v-model="closed" type="checkbox" /> Ver encerrados</label>
    </div>
    <p v-if="error" class="notice error" role="alert">{{ error }}</p>
    <p v-else-if="loaded && !items.length">{{ closed ? 'Nenhum pedido encerrado.' : 'Nenhum pedido em aberto.' }}</p>
    <ul class="adlib-list">
      <li v-for="item in items" :key="item.id" class="panel">
        <p><strong>{{ item.work_title }}</strong> ({{ STATUS_LABELS[item.work_status] }})</p>
        <p>{{ REASONS[item.reason] }}, em {{ formatDate(item.created_at) }}<template v-if="item.contact">. Contato: {{ item.contact }}</template></p>
        <p class="adlib-message">{{ item.message }}</p>
        <p v-if="item.closed_at">{{ OUTCOMES[item.outcome] ?? item.outcome }}, em {{ formatDate(item.closed_at) }}: {{ item.outcome_note }}</p>
        <form v-else class="adlib-form" @submit.prevent="finish(item)">
          <div class="field">
            <label :for="`adlib-outcome-${item.id}`">Decisão</label>
            <select :id="`adlib-outcome-${item.id}`" v-model="answers[item.id]!.outcome"><option v-for="(label, value) in OUTCOMES" :key="value" :value="value">{{ label }}</option></select>
          </div>
          <div class="field"><label :for="`adlib-note-${item.id}`">Observação</label><input :id="`adlib-note-${item.id}`" v-model="answers[item.id]!.note" required minlength="3" maxlength="1000" /></div>
          <div class="adlib-full"><button type="submit" class="primary">Encerrar pedido</button></div>
        </form>
      </li>
    </ul>
  </section>
</template>

<style scoped>
.adlib-message {
  white-space: pre-line;
}
</style>

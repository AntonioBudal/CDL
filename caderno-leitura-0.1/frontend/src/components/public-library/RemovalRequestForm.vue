<script setup lang="ts">
import { ref } from 'vue'
import { publicLibraryApi } from '../../api/publicLibrary'
import { errorMessage } from '../../services/api'
import type { RemovalReason } from '../../types/publicLibrary'

const props = defineProps<{ workId: number }>()

const reasons: Record<RemovalReason, string> = {
  direitos: 'Tenho direitos sobre este livro',
  dados_errados: 'Autor, título ou datas estão errados',
  arquivo_ruim: 'O arquivo está ruim ou não abre',
  outro: 'Outro motivo',
}
const reason = ref<RemovalReason>('direitos')
const message = ref('')
const contact = ref('')
const sending = ref(false)
const error = ref('')
const done = ref('')

async function submit() {
  sending.value = true
  error.value = ''
  try {
    const answer = await publicLibraryApi.requestRemoval({
      work_id: props.workId, reason: reason.value, message: message.value.trim(), contact: contact.value.trim(),
    })
    done.value = answer.detail
  } catch (err) {
    error.value = errorMessage(err)
  } finally {
    sending.value = false
  }
}
</script>

<template>
  <p v-if="done" class="notice" role="status">{{ done }}</p>
  <form v-else class="publib-report" @submit.prevent="submit">
    <div class="field">
      <label for="publib-reason">Motivo</label>
      <select id="publib-reason" v-model="reason">
        <option v-for="(label, value) in reasons" :key="value" :value="value">{{ label }}</option>
      </select>
    </div>
    <div class="field">
      <label for="publib-message">O que aconteceu?</label>
      <textarea id="publib-message" v-model="message" rows="4" required minlength="10" maxlength="2000" />
    </div>
    <div class="field">
      <label for="publib-contact">Contato para resposta (opcional)</label>
      <p id="publib-contact-hint" class="field-hint">Apagamos o contato 90 dias depois de encerrar o pedido.</p>
      <input id="publib-contact" v-model="contact" type="text" maxlength="200" autocomplete="email" aria-describedby="publib-contact-hint" />
    </div>
    <p v-if="error" class="notice error" role="alert">{{ error }}</p>
    <button type="submit" class="primary" :disabled="sending">{{ sending ? 'Enviando…' : 'Enviar pedido' }}</button>
  </form>
</template>

<style scoped>
.publib-report {
  max-width: 36rem;
  padding-top: 0.75rem;
}
</style>

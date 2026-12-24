<script setup lang="ts">
/** Leva o livro da biblioteca para os estudos de quem está logado (spec 137). Sem sessão, não aparece nem consulta nada. */
import { ref, watch } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { libraryStudyApi } from '../../api/publicLibrary'
import { useAuth } from '../../composables/useAuth'
import { errorMessage } from '../../services/api'
import Icon from '../ui/Icon.vue'

const props = defineProps<{ workId: number }>()
const { isAuthenticated } = useAuth()
const router = useRouter()

const known = ref(false)
const bookId = ref<number | null>(null)
const busy = ref(false)
const message = ref('')
const failed = ref(false)

watch([() => props.workId, isAuthenticated], async ([id, signedIn]) => {
  known.value = false
  bookId.value = null
  message.value = ''
  if (!signedIn) return
  try {
    const answer = await libraryStudyApi.find(id)
    if (id !== props.workId) return
    bookId.value = answer.book_id
    known.value = true
  } catch {
    // sem resposta: a página do livro segue sem o botão
  }
}, { immediate: true })

async function take() {
  busy.value = true
  message.value = ''
  failed.value = false
  try {
    const answer = await libraryStudyApi.take(props.workId)
    bookId.value = answer.book_id
    if (answer.cover_copied) await router.push(`/livros/${answer.book_id}`)
    else message.value = 'O livro está nos seus estudos, mas a capa não pôde ser copiada.'
  } catch (err) {
    failed.value = true
    message.value = errorMessage(err)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <template v-if="isAuthenticated && known">
    <RouterLink v-if="bookId !== null" :to="`/livros/${bookId}`" class="button secondary">
      <Icon name="book" :size="18" /> <span>Abrir nos meus estudos</span>
    </RouterLink>
    <button v-else type="button" class="button secondary" :disabled="busy" @click="take">
      <Icon name="plus" :size="18" /> <span>{{ busy ? 'Levando…' : 'Levar para meus estudos' }}</span>
    </button>
    <p v-if="message" class="notice publib-study-message" :class="{ error: failed }" :role="failed ? 'alert' : 'status'">{{ message }}</p>
  </template>
</template>

<style scoped>
.publib-study-message {
  flex-basis: 100%;
  margin: 0;
}

@media (max-width: 767px) {
  .button {
    width: 100%;
  }
}
</style>

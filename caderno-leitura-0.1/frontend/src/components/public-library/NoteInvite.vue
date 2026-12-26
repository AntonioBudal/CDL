<script setup lang="ts">
/** Convite para anotar (spec 138, FR-004): ocupa espaço próprio acima da barra do leitor e não tira o foco da leitura. */
import type { NoteCard } from '../../composables/useReadingNotes'

defineProps<{ card: NoteCard; language: string }>()
const emit = defineEmits<{ annotate: []; later: []; skip: []; off: [] }>()
</script>

<template>
  <section class="publib-invite" aria-label="Lembrete de anotação">
    <p class="publib-invite-text">
      <template v-if="card.kind === 'capitulo'">Quer anotar <strong :lang="language">{{ card.title }}</strong>?</template>
      <template v-else>Quer anotar o que leu até aqui?</template>
    </p>
    <div class="publib-invite-actions">
      <button type="button" class="primary" @click="emit('annotate')">Anotar</button>
      <button type="button" class="quiet" @click="emit('later')">Depois</button>
      <button type="button" class="quiet" @click="emit('skip')">Pular</button>
      <button v-if="card.offerOff" type="button" class="quiet" @click="emit('off')">Desligar neste livro</button>
    </div>
  </section>
</template>

<style scoped>
.publib-invite {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 0.25rem 1rem;
  padding: 0.5rem 0.9rem;
  border-top: 1px solid var(--color-border);
  background: var(--color-surface);
  color: var(--color-text);
}

.publib-invite-text {
  display: -webkit-box;
  margin: 0;
  max-width: 44rem;
  overflow: hidden;
  overflow-wrap: anywhere;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  line-clamp: 2;
}

.publib-invite-actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 0.35rem;
}

.publib-invite-actions button {
  min-height: 44px;
  padding-inline: 0.9rem;
}

@media (max-width: 399px) {
  .publib-invite {
    padding-inline: 0.5rem;
  }
}
</style>

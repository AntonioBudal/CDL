<script setup lang="ts">
/** Convite para a biblioteca pública (spec 130); só aparece quando ela está ligada neste servidor. */
import { RouterLink } from 'vue-router'
import { usePublicLibraryState } from '../../composables/usePublicLibraryState'
import Icon from '../ui/Icon.vue'

const { enabled } = usePublicLibraryState()
</script>

<template>
  <section v-if="enabled" id="biblioteca" class="landlib" aria-labelledby="landlib-title">
    <div>
      <h2 id="landlib-title">Uma biblioteca aberta</h2>
      <p>Livros de domínio público e de acesso livre, em várias línguas, para ler online ou baixar em PDF. Não é preciso criar conta.</p>
    </div>
    <RouterLink to="/biblioteca" class="button primary"><Icon name="book" :size="18" /> <span>Abrir a biblioteca</span></RouterLink>
  </section>
</template>

<style scoped>
.landlib {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 1rem 2rem;
  padding-block: clamp(2rem, 5vw, 3.5rem);
  border-bottom: 1px solid var(--color-border-divider, var(--color-border));
}

.landlib > div {
  flex: 1 1 18rem;
  max-width: 44rem;
}

.landlib h2 {
  margin: 0 0 0.5rem;
  font-size: clamp(1.75rem, 3vw, 2.4rem);
  font-weight: 600;
  line-height: 1.2;
}

.landlib p {
  margin: 0;
}
</style>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { useReadingProgress } from '../../composables/useReadingProgress'
import { plural } from '../../utils/libraryFormat'

const progress = useReadingProgress()
const cleared = ref(false)
const count = computed(() => progress.books.value.length)

function clearProgress() {
  progress.clear()
  cleared.value = true
}
</script>

<template>
  <div class="publib-about">
    <nav aria-label="Você está em"><RouterLink to="/biblioteca" class="publib-back">Biblioteca</RouterLink></nav>
    <header class="page-header">
      <h1>Sobre a biblioteca</h1>
      <p>Aqui você lê e baixa livros sem pagar, sem anúncios e sem criar conta.</p>
    </header>

    <section>
      <h2>Que livros entram</h2>
      <p>
        Entram livros em domínio público no Brasil e livros com licença que permite distribuir, como as Creative Commons.
        Contamos 70 anos a partir de 1º de janeiro do ano seguinte à morte de cada pessoa que criou a edição: quem escreveu,
        traduziu, organizou, ilustrou ou prefaciou. Se falta um dado, o livro só entra depois de uma conferência.
      </p>
      <p>
        As regras mudam de país para país. Se você está fora do Brasil, confira a lei do lugar onde está antes de baixar.
      </p>
    </section>

    <section>
      <h2>De onde os livros vêm</h2>
      <p>
        Alguns livros são cadastrados à mão. Os outros vêm do <a href="https://www.gutenberg.org" rel="noopener">Project Gutenberg</a>,
        trazidos pelo LeitorumBot, o nosso programa coletor. A página de cada livro mostra a fonte, com link.
      </p>
      <p>
        O programa usa só o catálogo e o espelho de arquivos que a fonte oferece para isso. Faz um pedido por vez, espera pelo
        menos 5 segundos entre dois arquivos e para quando a fonte pede. Ele se identifica como LeitorumBot, com o endereço desta página,
        e não envia nenhum dado de quem lê.
      </p>
      <p>
        O PDF é montado aqui. O texto do livro não é alterado: saem só a página de abertura e a licença da fonte.
        O Leitorum não tem ligação com o Project Gutenberg.
      </p>
    </section>

    <section>
      <h2>O que fica guardado</h2>
      <p>
        O servidor guarda só o total de downloads de cada livro. Para dividir a conexão entre todos, ele conta os pedidos por
        endereço de rede durante uma hora, na memória, e depois esquece.
      </p>
      <p>
        A página em que você parou, o zoom e os marcadores ficam neste navegador e não são enviados a ninguém. Se você limpar os
        dados do navegador ou trocar de aparelho, eles não aparecem mais.
      </p>
      <p>
        Quem tem conta pode ligar lembretes de anotação. A escolha e os capítulos anotados, pulados ou deixados para depois também ficam só
        neste navegador. Uma anotação ainda não salva fica só na aba aberta e some quando você sai da conta. As anotações salvas vão para os
        seus estudos, no servidor do Leitorum, e não passam por nenhum serviço externo.
      </p>
      <p v-if="cleared" role="status" class="notice">O progresso de leitura foi apagado deste navegador.</p>
      <p v-else-if="count">
        <button type="button" class="secondary" @click="clearProgress">Apagar o progresso de {{ plural(count, 'livro', 'livros') }}</button>
      </p>
    </section>

    <section>
      <h2>Limites</h2>
      <p>A biblioteca funciona num computador doméstico. Por isso, há um limite de livros por hora e de tráfego por dia. Um livro já aberto não é interrompido.</p>
    </section>

    <section>
      <h2>Pedir a remoção de um livro</h2>
      <p>
        Se você tem direitos sobre um livro ou encontrou um erro, abra a página dele e use
        “Avisar de um problema ou pedir a remoção”. Não é preciso ter conta. O contato que você deixar é apagado 90 dias depois de o
        pedido ser encerrado.
      </p>
    </section>
  </div>
</template>

<style scoped>
.publib-about {
  max-width: 44rem;
}

.publib-about h2 {
  margin: 1.75rem 0 0.5rem;
  font-size: 1.25rem;
}

.publib-back {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  color: var(--color-link);
}
</style>

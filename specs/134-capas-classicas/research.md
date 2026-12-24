# Research — Capas clássicas

**Data**: 2026-12-23. Medido no computador do projeto.

- **Fonte:** EB Garamond variável, do repositório `google/fonts` (`ofl/ebgaramond`), 851 KB, licença OFL guardada ao lado.
  Cobre latim, grego (também politônico) e cirílico.
- **Reservas do Windows:** SimSun e Microsoft YaHei (chinês e japonês), Malgun (coreano) e Times New Roman (hebraico).
- **Árabe:** o Pillow instalado não tem `raqm`, e as letras sairiam soltas. A cartela leva um florão, e o título fica na página.
- **Tempo:** 0,2 a 0,6 s por capa. **Peso:** 38 a 59 KB em 600 px e 7 a 10 KB em 240 px.
- **Velocidade da busca** (p95, limite de 500 ms), em rodadas alternadas. Máquina ocupada: 711 e 898 ms no `main`, 469 e 791 ms
  com capas. Máquina livre: 445, 399 e 405 ms no `main`; 716, 389, 362 e 395 ms com capas. Sem diferença clara; o 716 foi
  um pico isolado.
- **Capa no PDF:** 1,2 s e 0,4 MB a mais num livro de 330 páginas; 3 s num de 456 páginas e 13 MB.

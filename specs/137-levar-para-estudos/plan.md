# Plan — Levar para meus estudos

**Spec**: [spec.md](spec.md). Sem migração e sem biblioteca nova.

- `backend/app/services/library_to_study.py`: tabela de categorias, procura de livro igual e criação numa transação só, com trava.
- `backend/app/routers/library_study.py`: `GET` e `POST /api/books/from-library/{work_id}`, com conta. Fica fora de
  `library_public.py` para as rotas públicas continuarem sem abrir o acervo.
- A capa sai do arquivo que a biblioteca já desenha (600 px) e entra no cofre de imagens como qualquer capa enviada.
- `frontend/src/components/public-library/StudyThisBook.vue`: botão na página do livro, só com sessão.

Alternativa descartada: o navegador criar o livro e enviar a capa em passos separados. Uma queda de conexão deixaria o livro pela
metade.

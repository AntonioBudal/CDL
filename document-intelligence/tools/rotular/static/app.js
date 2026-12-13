"use strict";
// Rotulador (EXP-063): uma linha por vez; o tempo de cada linha vai junto com a ação.

const estado = document.getElementById("estado");
const recorte = document.getElementById("recorte");
const texto = document.getElementById("texto");
const resumo = document.getElementById("resumo");
let atual = null;
let inicio = 0;
let ocupado = false;

function mostrar(payload) {
  const r = payload.resumo;
  resumo.textContent =
    `feitas ${r.feitas} · aprovadas ${r.aprovadas} (editadas ${r.editadas}) · ` +
    `descartadas ${r.descartadas} · ${r.por_hora} por hora · faltam ${r.faltam}`;
  atual = payload.linha || null;
  if (!atual) {
    estado.textContent = "fila terminada";
    recorte.removeAttribute("src");
    texto.value = "";
    texto.disabled = true;
    return;
  }
  estado.textContent = `linha ${atual.indice + 1} de ${atual.total}`;
  recorte.src = `/img?i=${atual.indice}`;
  texto.value = atual.rascunho;
  texto.disabled = false;
  texto.focus();
  texto.setSelectionRange(texto.value.length, texto.value.length);
  inicio = performance.now();
}

async function enviar(rota, corpo) {
  ocupado = true;
  try {
    const resposta = await fetch(rota, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(corpo),
    });
    const payload = await resposta.json();
    if (!resposta.ok) {
      estado.textContent = `erro: ${payload.error}`;
      return;
    }
    mostrar(payload);
  } finally {
    ocupado = false;
  }
}

texto.addEventListener("keydown", (evento) => {
  if (!atual || ocupado) return;
  const segundos = (performance.now() - inicio) / 1000;
  if (evento.key === "Enter") {
    evento.preventDefault();
    if (!texto.value.trim()) {
      estado.textContent = "texto vazio: use Delete para descartar";
      return;
    }
    enviar("/api/aprovar", { item: atual.item, texto: texto.value, segundos });
  } else if (evento.key === "Delete" && texto.selectionStart === texto.value.length) {
    evento.preventDefault();
    enviar("/api/descartar", { item: atual.item, segundos });
  }
});

fetch("/api/proxima").then((r) => r.json()).then(mostrar);

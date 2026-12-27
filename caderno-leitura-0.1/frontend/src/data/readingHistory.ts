/**
 * F0.12.x (spec 129): linha do tempo da leitura de manuscritos (o OCR da digitalização), escrita à mão a partir dos
 * relatórios do subprojeto `document-intelligence/` (experiments/EXP-0NN/report.md e o resumo no CLAUDE.md dele).
 *
 * Numeração própria, separada da versão do app: "Leitura 0.N", uma fase do trabalho por número. Os números de erro
 * são todos da mesma régua pública: erro por caractere de linha no teste do BRESSAY (redações em português) e do
 * GNHK (inglês fotografado); na 0.1, o erro de página nas redações. Nada do acervo nem da letra do usuário.
 */

export type ReadingStatus = 'closed' | 'in_progress' | 'planned'

export interface ReadingStep {
  title: string
  done: boolean
}

export interface ReadingEntry {
  version: string // "0.6.0", mostrado como "Leitura 0.6"
  title: string
  started?: string // AAAA-MM-DD; sem data nas planejadas
  closed?: string
  status: ReadingStatus
  highlights: string[]
  steps?: ReadingStep[] // só na fase em andamento
}

export const READING_HISTORY: ReadingEntry[] = [
  {
    version: '0.9.0',
    title: 'Detector próprio e o fim dos modelos de terceiros',
    status: 'planned',
    highlights: [
      'Detector de linhas treinado do zero, com as caixas de linha das bases abertas',
      'Sai da leitura o último modelo feito por terceiros; as bases de dados continuam, com crédito aos autores',
      'Modelos grandes de visão e linguagem só se fizerem falta, e então pequenos e específicos',
    ],
  },
  {
    version: '0.8.0',
    title: 'Leitor próprio, treinado do zero',
    status: 'planned',
    highlights: [
      'Uma rede pequena, escrita no projeto, com um alfabeto de cerca de 150 caracteres',
      'Treino só com dados aprovados, com o leitor atual como professor',
      'Entra no site quando ler tão bem quanto o leitor ajustado',
    ],
  },
  {
    version: '0.7.0',
    title: 'Dados de longo prazo: revisor de linhas e coleta na web',
    status: 'planned',
    highlights: [
      'Revisor de linhas já lidas pela máquina, em que uma tecla aprova (o protótipo existe; a meta é 300 linhas por hora)',
      'Coleta contínua só de fontes com licença em cada item',
      'Outras línguas além do português, para um leitor geral',
    ],
  },
  {
    version: '0.6.0',
    title: 'Leitor treinado com dados licenciados',
    started: '2026-12-11',
    status: 'in_progress',
    highlights: [
      'Os autores da BFL (Freitas et al., 2008) e do BRESSAY (Neto et al., ICDAR 2024) autorizaram o uso, sem fins comerciais',
      'No site: o erro nas redações cai de 21,1 % para 7,2 %, e no inglês de 12,5 % para 11,7 %',
      'Em caderno pessoal o erro ainda é bem maior; a meta de 5 % nas redações continua aberta',
    ],
    steps: [
      { title: 'Licenças da BFL e do BRESSAY', done: true },
      { title: 'Leitor treinado com os dados licenciados (9,2 %)', done: true },
      { title: 'Onde o leitor erra e o texto das redações no modelo de língua', done: true },
      { title: 'Treino com todos os dados aprovados (7,2 %)', done: true },
      { title: 'Leitor novo no site', done: true },
      { title: 'Meta de 5 % nas redações', done: false },
    ],
  },
  {
    version: '0.5.0',
    title: 'Modelo de língua',
    started: '2026-12-08',
    closed: '2026-12-10',
    status: 'closed',
    highlights: [
      'Modelo de língua de caracteres feito no projeto, só com texto em domínio público',
      'Cada linha lida em português e em inglês; fica a leitura mais provável',
      'No site: o erro nas redações cai de 29,3 % para 21,1 %, e no inglês de 15,1 % para 12,5 %',
      'Um modelo local de visão e linguagem foi testado como professor e não serviu',
    ],
  },
  {
    version: '0.4.0',
    title: 'Dados com procedência',
    started: '2026-11-20',
    closed: '2026-12-07',
    status: 'closed',
    highlights: [
      'Catálogo com a licença e a situação de cada linha; o treino só usa o que foi aprovado',
      'Manuscritos históricos, de outras línguas e sintéticos quase não ensinam o português de hoje',
      'Cartas reais em português (BFL) levam o erro nas redações de 29,9 % para 23,2 %, ainda em experimento',
      'Escrita gerada por máquina e coleta na web foram medidas e não substituem o manuscrito real',
    ],
  },
  {
    version: '0.3.0',
    title: 'Diagnóstico com cadernos reais',
    started: '2026-11-16',
    closed: '2026-11-20',
    status: 'closed',
    highlights: [
      'Ferramenta para marcar as linhas de uma página e transcrever cada uma',
      'A maior parte do erro vem da leitura das linhas, não de achá-las na página',
      'Mudança de rumo: um leitor geral, para muitas letras, em vez de um ajustado a uma pessoa',
    ],
  },
  {
    version: '0.2.0',
    title: 'A digitalização no Leitorum',
    started: '2026-10-27',
    closed: '2026-10-28',
    status: 'closed',
    highlights: [
      'Foto da página vira um rascunho de estudo, para revisar',
      'O texto lido é separado nas quatro partes do estudo',
      'Tudo no próprio computador, com modelos de licença aberta',
    ],
  },
  {
    version: '0.1.0',
    title: 'Pipeline de referência',
    started: '2026-09-30',
    closed: '2026-10-26',
    status: 'closed',
    highlights: [
      'Leitores prontos, sem treino em português, foram medidos e descartados',
      'Detecção das linhas da página e leitura de cada linha, com um formato próprio de saída',
      'O erro de página nas redações cai de 45,8 % para 27,5 %',
      'Um ajuste fino experimental mostrou o caminho: treinar com manuscrito em português',
    ],
  },
]

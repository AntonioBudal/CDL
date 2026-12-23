import { createRouter, createWebHistory } from 'vue-router'
import LandingView from '../views/LandingView.vue'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import SetupOwnerView from '../views/SetupOwnerView.vue'
import AboutView from '../views/AboutView.vue'
import SupportView from '../views/SupportView.vue'
import NotFoundView from '../views/NotFoundView.vue'
import DigitizeNotebookView from '../views/DigitizeNotebookView.vue'
import { updateSeoMeta } from '../composables/useSeoMeta'
import { routeTitle } from '../i18n/index.ts'
import { useAuthStore } from '../stores/auth.ts'
import { resolveNavigation } from './guard.ts'
import { api } from '../services/api'

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/login', name: 'login', component: LoginView, meta: { title: 'Identificação', public: true } },
    { path: '/registro', name: 'register', component: RegisterView, meta: { title: 'Criar conta', public: true } },
    { path: '/primeiro-acesso', name: 'setup-owner', component: SetupOwnerView, meta: { title: 'Primeiro acesso', public: true } },
    {
      path: '/',
      name: 'landing',
      component: LandingView,
      meta: {
        title: 'Início',
        public: true,
        description: 'Organize livros por capítulo e escreva estudos com resumo, explicação, conceitos e referências. Marque trechos, revise o que marcou e exporte em Markdown.',
      },
    },
    {
      path: '/sobre',
      name: 'about',
      component: AboutView,
      meta: {
        title: 'Sobre o Leitorum',
        public: true,
        description: 'Conheça o Leitorum, sua metodologia de leitura em 4 partes, princípios de privacidade e arquitetura local-first.',
      },
    },
    // F0.12.01: "Evolução das versões" — escondida (sem menu; só o botão no fim do Sobre), pública e fora dos buscadores.
    { path: '/sobre/versoes', name: 'versions', component: () => import('../views/VersionsView.vue'), meta: { title: 'Evolução das versões', public: true, noindex: true } },
    // Spec 130: biblioteca pública. Nada aqui pede conta (FR-018).
    { path: '/biblioteca', name: 'public-library', component: () => import('../views/library/LibraryView.vue'), meta: { title: 'Biblioteca', public: true, filtersInQuery: true, description: 'Livros de domínio público e de acesso livre, em várias línguas, para ler online ou baixar em PDF. Grátis e sem cadastro.' } },
    { path: '/biblioteca/sobre', name: 'public-library-about', component: () => import('../views/library/LibraryAboutView.vue'), meta: { title: 'Sobre a biblioteca', public: true, description: 'Como escolhemos livros de domínio público e de acesso livre, de onde eles vêm e como pedir a remoção de um.' } },
    { path: '/biblioteca/tema/:slug', name: 'public-library-theme', component: () => import('../views/library/LibraryTermView.vue'), props: { kind: 'tema' }, meta: { title: 'Tema da biblioteca', public: true, filtersInQuery: true } },
    { path: '/biblioteca/categoria/:slug', name: 'public-library-category', component: () => import('../views/library/LibraryTermView.vue'), props: { kind: 'categoria' }, meta: { title: 'Categoria da biblioteca', public: true, filtersInQuery: true } },
    { path: '/biblioteca/obra/:slug', name: 'public-library-work', component: () => import('../views/library/LibraryWorkView.vue'), meta: { title: 'Livro da biblioteca', public: true } },
    { path: '/biblioteca/obra/:slug/ler', name: 'public-library-reader', component: () => import('../views/library/LibraryReaderView.vue'), meta: { title: 'Leitor', public: true, noindex: true, cleanScreen: true } },
    { path: '/dashboard', name: 'dashboard', component: () => import('../views/DashboardView.vue'), meta: { title: 'Painel' } },
    { path: '/inbox', alias: ['/caixa-de-entrada'], name: 'inbox', component: () => import('../views/InboxView.vue'), meta: { title: 'Caixa de entrada' } },
    { path: '/inbox/importar-leitor', name: 'ereader-import', component: () => import('../views/EreaderImportView.vue'), meta: { title: 'Importar de leitor digital' } },
    { path: '/books', alias: ['/livros'], name: 'books', component: () => import('../views/BooksView.vue'), meta: { title: 'Livros' } },
    { path: '/highlights', alias: ['/destaques', '/anotacoes'], name: 'highlights', component: () => import('../views/HighlightsLibraryView.vue'), meta: { title: 'Destaques' } },
    { path: '/review', alias: ['/revisao'], name: 'review', component: () => import('../views/ReviewHubView.vue'), meta: { title: 'Revisão' } },
    {
      path: '/estudo/sessao/:sessionId',
      alias: ['/study/session/:sessionId'],
      name: 'study-session',
      component: () => import('../views/StudySessionView.vue'),
      meta: { title: 'Sessão de Estudo', cleanScreen: true },
    },
    // F0.12.03: importar biblioteca de outro serviço (Goodreads, StoryGraph, BookWyrm)
    { path: '/livros/importar', name: 'library-import', component: () => import('../views/LibraryImportView.vue'), meta: { title: 'Importar biblioteca' } },
    { path: '/livros/:bookId', alias: ['/books/:bookId'], name: 'book', component: () => import('../views/BookView.vue'), meta: { title: 'Livro' } },
    { path: '/livros/:bookId/estudos/:studyId', alias: ['/books/:bookId/estudos/:studyId'], name: 'study', component: () => import('../views/StudyView.vue'), meta: { title: 'Ler estudo' } },
    {
      path: '/estudos/:studyId',
      name: 'study-direct',
      beforeEnter: async (to, _from, next) => {
        try {
          const studyId = Number(to.params.studyId)
          if (!studyId) return next('/livros')
          const study = await api.getStudy(studyId)
          const bookId = study.book_id || (study as any).chapter?.book_id
          if (bookId) {
            return next(`/livros/${bookId}/estudos/${studyId}`)
          }
        } catch {
          // ignore
        }
        next('/livros')
      },
      component: () => import('../views/StudyView.vue'),
    },
    { path: '/livros/:bookId/estudos/:studyId/editar', alias: ['/books/:bookId/estudos/:studyId/editar'], name: 'study-edit', component: () => import('../views/StudyEditView.vue'), meta: { title: 'Editar estudo' } },
    { path: '/importar', name: 'import', component: () => import('../views/ImportView.vue'), meta: { title: 'Importar' } },
    {
      path: '/digitalizar',
      alias: ['/scan'],
      name: 'digitize-notebook',
      component: DigitizeNotebookView,
      meta: { title: 'Digitalizar caderno' },
    },
    // F0.12.07: círculos de leitura com trava anti-spoiler
    { path: '/circulos', name: 'circles', component: () => import('../views/CirclesView.vue'), meta: { title: 'Círculos de leitura' } },
    { path: '/circulos/:id', name: 'circle', component: () => import('../views/CircleView.vue'), meta: { title: 'Círculo de leitura' } },
    { path: '/amigos', alias: ['/friends'], name: 'friends', component: () => import('../views/FriendsView.vue'), meta: { title: 'Amigos' } },
    { path: '/conexao', name: 'connection', component: () => import('../views/ConnectionView.vue'), meta: { title: 'Conexão' } },
    { path: '/ajustes', name: 'settings', component: () => import('../views/SettingsView.vue'), meta: { title: 'Ajustes' } },
    { path: '/minhas-imagens', name: 'media-space', component: () => import('../views/MediaSpaceView.vue'), meta: { title: 'Minhas imagens' } },
    { path: '/lixeira', name: 'trash', component: () => import('../views/TrashView.vue'), meta: { title: 'Lixeira' } },
    // F0.11.06: léxico de conceitos
    { path: '/conceitos', name: 'lexicon', component: () => import('../views/LexiconView.vue'), meta: { title: 'Conceitos' } },
    { path: '/conceitos/:key', name: 'concept', component: () => import('../views/ConceptView.vue'), meta: { title: 'Conceito' } },
    // F0.11.11: cadernos de síntese com transclusão
    { path: '/sinteses', name: 'syntheses', component: () => import('../views/SynthesesView.vue'), meta: { title: 'Sínteses' } },
    { path: '/sinteses/:id(\\d+)', name: 'synthesis', component: () => import('../views/SynthesisView.vue'), meta: { title: 'Síntese' } },
    { path: '/@:username', alias: ['/u/:username'], name: 'user-profile', component: () => import('../views/UserProfileView.vue'), meta: { title: 'Perfil do leitor' } },
    { path: '/admin', name: 'admin', component: () => import('../views/AdminView.vue'), meta: { title: 'Administração', requiresAdmin: true } },
    { path: '/admin/biblioteca', name: 'admin-library', component: () => import('../views/AdminLibraryView.vue'), meta: { title: 'Administrar biblioteca', requiresAdmin: true } },
    {
      path: '/apoie',
      alias: ['/apoiar'],
      name: 'support',
      component: SupportView,
      meta: {
        title: 'Apoie o Leitorum',
        public: true,
        description: 'Apoie o desenvolvimento contínuo e independente do Leitorum.',
      },
    },
    { path: '/:pathMatch(.*)*', component: NotFoundView, meta: { title: 'Página não encontrada' } },
  ],
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) return savedPosition
    if (to.hash) {
      return { el: to.hash, behavior: 'smooth' }
    }
    if (to.path === from.path) return false
    return { top: 0 }
  },
})

router.beforeEach(async (to, _from, next) => {
  const auth = useAuthStore()
  await auth.checkAuth()

  let homePreference: string | null = null
  try {
    homePreference = typeof window !== 'undefined' && window.localStorage
      ? window.localStorage.getItem('caderno_home_view')
      : null
  } catch {
    // ignore
  }

  const redirect = resolveNavigation({
    path: to.path,
    fullPath: to.fullPath,
    isPublicMeta: to.meta.public === true,
    requiresAdmin: to.meta.requiresAdmin === true,
    isAuthenticated: auth.isAuthenticated.value,
    isAdmin: auth.isAdmin.value,
    ownerSetupRequired: auth.ownerSetupRequired.value,
    homePreference,
  })
  return redirect === null ? next() : next(redirect)
})

router.afterEach((to) => {
  const isPublic = to.meta.public === true
  const title = routeTitle(to.name, String(to.meta.title || 'Caderno de Leitura')) // F0.12.09
  const description = typeof to.meta.description === 'string' ? to.meta.description : ''
  const origin = typeof window !== 'undefined' ? window.location.origin : 'https://leitorum.com'
  const canonicalUrl = `${origin}${to.path}`

  updateSeoMeta({
    title,
    description,
    canonicalUrl,
    robots: isPublic && to.meta.noindex !== true ? 'index, follow' : 'noindex, nofollow',
    ogType: 'website',
  })
})

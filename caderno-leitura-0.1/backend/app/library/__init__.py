"""Biblioteca pública (spec 130): catálogo próprio (``catalogo.db``), separado do acervo pessoal (``caderno.db``).

Nenhum módulo daqui abre o banco do acervo; a única ponte são as rotas administrativas, que conferem o administrador
e registram a auditoria (``app/routers/library_admin.py``).
"""

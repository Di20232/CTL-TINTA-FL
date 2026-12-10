"""Controle de Tinta e Toner - Filiais.

App Reflex: front-end web local, substituindo o antigo servidor Flask.
Reutiliza a camada de dados db.py (intocada) e o banco SQLite existente.
"""

import reflex as rx

import contas
import db

from app_reflex.estados import EntrarState, EstadoBase
from app_reflex.paginas import (
    cadastros, dashboard, despacho, entrada, entrar, estoque, relatorios, usuarios,
)


def index() -> rx.Component:
    return dashboard.dashboard()


# No Render, sem banco, o app cairia no SQLite temporario e ofereceria criar o
# primeiro administrador a quem chegasse primeiro: melhor nao subir.
if db.no_servidor() and not db.usa_postgres():
    raise RuntimeError("DATABASE_URL nao definida no Render. Configure o banco antes de publicar.")

# Garante que as tabelas existam (idempotente; banco ja pode existir)
db.init_db()
if db.usa_postgres():
    # no ar, o app nao sobe sem um jeito de alguem entrar como administrador
    contas.garantir_admin_inicial()


# manifest e icones: o app Android (TWA) e a instalacao pelo navegador usam estes arquivos
app = rx.App(
    stylesheets=["/tema.css"],
    head_components=[
        rx.el.link(rel="manifest", href="/manifest.json"),
        rx.el.meta(name="theme-color", content="#12233f"),
        rx.el.link(rel="apple-touch-icon", href="/apple-touch-icon.png"),
        rx.el.link(rel="icon", type="image/png", sizes="192x192", href="/icone-192.png"),
    ],
)

LOGADO = EstadoBase.exigir_login
app.add_page(entrar.entrar, route="/entrar", title="Entrar - Controle de Tinta", on_load=EntrarState.carregar_entrada)
app.add_page(index, route="/", title="Início - Controle de Tinta", on_load=LOGADO)
app.add_page(entrada.entrada, route="/entrada", title="Receber material", on_load=LOGADO)
app.add_page(despacho.despacho, route="/despacho", title="Enviar para filial", on_load=LOGADO)
app.add_page(estoque.estoque, route="/estoque", title="Estoque", on_load=LOGADO)
app.add_page(relatorios.relatorios, route="/relatorios", title="Relatórios", on_load=LOGADO)
app.add_page(cadastros.cadastros, route="/cadastros", title="Cadastros", on_load=LOGADO)
app.add_page(usuarios.usuarios, route="/usuarios", title="Usuários", on_load=EstadoBase.exigir_admin)
app.add_page(usuarios.senha, route="/senha", title="Minha senha", on_load=LOGADO)

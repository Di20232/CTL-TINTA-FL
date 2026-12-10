#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Paginas Usuarios (administrador) e Minha senha."""

import reflex as rx

from app_reflex.componentes import (
    bloco, botao, campo, conteudo_pagina, entrada_texto, layout_pagina, page_header, toast,
)
from app_reflex.componentes.estilos import FALTA, LINHA, NORMAL, PAPEL, PEQUENO, SUAVE, TEXTO
from app_reflex.estados import SenhaState, UsuariosState


def _linha(u: dict) -> rx.Component:
    page = UsuariosState
    return rx.flex(
        rx.box(
            rx.flex(
                rx.text(u["nome"], font_size=NORMAL, font_weight="600", color=rx.cond(u["ativo"], TEXTO, SUAVE)),
                rx.cond(u["admin"], rx.text("Administrador", font_size=PEQUENO, color=SUAVE)),
                rx.cond(u["ativo"], rx.fragment(), rx.text("Desativado", font_size=PEQUENO, color=SUAVE, font_style="italic")),
                gap="0.5rem", align="center", wrap="wrap",
            ),
            rx.text(f"Login: {u['login']}", font_size=PEQUENO, color=SUAVE),
        ),
        rx.flex(
            botao("Redefinir senha", variante="secundario", type="button",
                  on_click=page.abrir_redefinir(u["id"], u["nome"])),
            rx.cond(
                u["ativo"],
                botao("Desativar", variante="secundario", type="button", on_click=page.mudar_ativo(u["id"], False)),
                botao("Reativar", variante="secundario", type="button", on_click=page.mudar_ativo(u["id"], True)),
            ),
            gap="0.5rem", wrap="wrap",
        ),
        justify="between", align="center", gap="0.75rem", wrap="wrap",
        border_bottom=f"1px solid {LINHA}", padding="0.75rem 0",
    )


def _dialogo_redefinir() -> rx.Component:
    page = UsuariosState
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title(f"Nova senha para {page.alvo_nome}", color=TEXTO),
            rx.form.root(
                rx.vstack(
                    campo("Nova senha", entrada_texto(name="senha", type="password", required=True),
                          dica="Pelo menos 8 caracteres. A pessoa sai do sistema e entra com a nova."),
                    rx.cond(page.erro_dialogo != "", rx.text(page.erro_dialogo, role="alert", color=FALTA, font_weight="600")),
                    rx.flex(
                        rx.dialog.close(botao("Cancelar", variante="secundario", type="button")),
                        botao("Salvar", type="submit"),
                        gap="0.75rem", justify="end", width="100%",
                    ),
                    spacing="4", width="100%",
                ),
                on_submit=page.salvar_redefinir,
                key=page.alvo_id,
            ),
            max_width="26rem",
            background=PAPEL,
        ),
        open=page.alvo_id > 0,
        on_open_change=page.fechar_redefinir,
    )


def usuarios() -> rx.Component:
    page = UsuariosState
    conteudo = rx.box(
        toast(),
        _dialogo_redefinir(),
        conteudo_pagina(
            page_header("Usuários", "Quem pode entrar no sistema"),
            bloco(
                rx.form.root(
                    rx.grid(
                        campo("Nome", entrada_texto(name="nome", required=True)),
                        campo("Login", entrada_texto(name="login", required=True), dica="Sem espaços, ex.: maria.silva"),
                        campo("Senha inicial", entrada_texto(name="senha", type="password", required=True),
                              dica="Pelo menos 8 caracteres"),
                        rx.el.label(
                            rx.checkbox(name="admin", size="3"),
                            rx.text("Administrador", font_size=NORMAL, color=TEXTO),
                            display="flex", align_items="center", gap="0.5rem", min_height="44px", cursor="pointer",
                        ),
                        columns=rx.breakpoints(initial="1", sm="2"),
                        spacing="4",
                        width="100%",
                    ),
                    rx.box(botao("Criar conta", "user-plus", type="submit"), padding_top="1rem"),
                    on_submit=page.criar,
                    key=page.form_versao,
                    width="100%",
                ),
                titulo="Nova conta",
                max_width="44rem",
            ),
            bloco(rx.foreach(page.usuarios, _linha), titulo="Contas"),
        ),
        width="100%",
    )
    return rx.box(layout_pagina(conteudo, "/usuarios"), on_mount=page.carregar, width="100%")


def senha() -> rx.Component:
    page = SenhaState
    conteudo = rx.box(
        toast(),
        conteudo_pagina(
            page_header("Minha senha", "Troque a sua senha de acesso"),
            bloco(
                rx.form.root(
                    rx.vstack(
                        campo("Senha atual", entrada_texto(name="atual", type="password", required=True)),
                        campo("Nova senha", entrada_texto(name="nova", type="password", required=True),
                              dica="Pelo menos 8 caracteres"),
                        campo("Repita a nova senha", entrada_texto(name="confirmar", type="password", required=True)),
                        rx.cond(page.erro != "", rx.text(page.erro, role="alert", color=FALTA, font_weight="600")),
                        botao("Trocar senha", type="submit"),
                        spacing="4", width="100%", align="start",
                    ),
                    on_submit=page.trocar,
                    key=page.versao,
                    width="100%",
                ),
                max_width="28rem",
            ),
        ),
        width="100%",
    )
    return rx.box(layout_pagina(conteudo, "/senha"), width="100%")

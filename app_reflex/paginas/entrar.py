#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pagina Entrar — login, e o primeiro administrador no uso local."""

import reflex as rx

from app_reflex.componentes import bloco, botao, campo, entrada_texto
from app_reflex.componentes.estilos import FALTA, FUNDO, NORMAL, SUAVE, TEXTO
from app_reflex.estados import EntrarState


def _erro() -> rx.Component:
    return rx.cond(
        EntrarState.erro != "",
        rx.text(EntrarState.erro, role="alert", font_size=NORMAL, font_weight="600", color=FALTA),
    )


def _form_entrar() -> rx.Component:
    return rx.form.root(
        rx.vstack(
            campo("Login", entrada_texto(name="login", auto_complete=True, required=True, auto_focus=True)),
            campo("Senha", entrada_texto(name="senha", type="password", required=True)),
            _erro(),
            botao("Entrar", type="submit", width="100%"),
            spacing="4",
            width="100%",
        ),
        on_submit=EntrarState.entrar,
        width="100%",
    )


def _form_primeiro_admin() -> rx.Component:
    return rx.form.root(
        rx.vstack(
            rx.text(
                "Ainda não há ninguém cadastrado. Crie a conta do administrador; "
                "depois ele cadastra as outras pessoas.",
                font_size=NORMAL, color=SUAVE,
            ),
            campo("Seu nome", entrada_texto(name="nome", required=True, auto_focus=True)),
            campo("Login", entrada_texto(name="login", required=True)),
            campo("Senha", entrada_texto(name="senha", type="password", required=True), dica="Pelo menos 8 caracteres"),
            campo("Repita a senha", entrada_texto(name="confirmar", type="password", required=True)),
            _erro(),
            botao("Criar administrador", type="submit", width="100%"),
            spacing="4",
            width="100%",
        ),
        on_submit=EntrarState.criar_primeiro_admin,
        width="100%",
    )


def entrar() -> rx.Component:
    return rx.center(
        rx.box(
            rx.heading("Controle de Tinta", as_="h1", font_size="1.75rem", color=TEXTO, margin_bottom="0.25rem"),
            rx.text(
                rx.cond(EntrarState.primeiro_acesso, "Primeiro acesso", "Entre com seu login e senha"),
                font_size=NORMAL, color=SUAVE, margin_bottom="1.25rem",
            ),
            bloco(rx.cond(EntrarState.primeiro_acesso, _form_primeiro_admin(), _form_entrar())),
            width="100%",
            max_width="24rem",
        ),
        min_height="100vh",
        padding="1rem",
        background=FUNDO,
    )

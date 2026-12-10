#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cabecalho padrao das paginas, com h1."""

import reflex as rx

from app_reflex.componentes.estilos import NORMAL, SUAVE, TEXTO


def page_header(titulo: str, subtitulo: str) -> rx.Component:
    return rx.box(
        rx.heading(titulo, as_="h1", font_size=["1.5rem", "1.75rem"], color=TEXTO),
        rx.text(subtitulo, font_size=NORMAL, color=SUAVE, margin_top="0.25rem"),
        width="100%",
    )

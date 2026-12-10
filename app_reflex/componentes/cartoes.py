#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Componente cartao de estatistica (inicio)."""

import reflex as rx

from app_reflex.componentes.base import bloco
from app_reflex.componentes.estilos import PEQUENO, SUAVE, TEXTO


def cartao_stats(titulo: str, valor, icone: str, cor: str) -> rx.Component:
    return bloco(
        rx.hstack(
            rx.icon(tag=icone, width="1.5rem", height="1.5rem", color=cor, flex_shrink="0"),
            rx.box(
                rx.text(titulo, font_size=PEQUENO, color=SUAVE),
                rx.text(valor, font_size="1.5rem", font_weight="700", color=TEXTO),
            ),
            spacing="3",
            align="center",
        ),
    )

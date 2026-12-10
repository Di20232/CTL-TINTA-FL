#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Componente toast: feedback flutuante reativo a EstadoBase.msg / tipo_msg."""

import reflex as rx

from app_reflex.estados.estado_base import EstadoBase


def _caixa(fundo, texto, borda, icone, cor_icone, desfazer) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.icon(tag=icone, width="1rem", height="1rem", color=cor_icone),
            rx.text(EstadoBase.msg, font_size="1rem", font_weight="500"),
            desfazer,
            rx.button(
                rx.icon(tag="x", width="1rem", height="1rem", color="currentColor"),
                on_click=EstadoBase.limpar_msg,
                type="button",
                variant="ghost",
                padding="0.25rem",
                color_scheme="gray",
                aria_label="Fechar aviso",
                _hover={"background": "transparent"},
            ),
            spacing="3",
            align="center",
        ),
        role="status",
        position="fixed",
        top="1rem",
        right="1rem",
        max_width="calc(100vw - 2rem)",
        padding="0.75rem 1rem",
        border_radius="0.75rem",
        background=fundo,
        color=texto,
        border=f"1px solid {borda}",
        box_shadow="0 10px 30px rgba(0,0,0,0.10)",
        z_index="100",
    )


def toast(tabela: str = "", ao_desfazer=None) -> rx.Component:
    """Aviso flutuante. Em Enviar e Receber ganha o botao Desfazer."""
    desfazer = rx.fragment()
    if ao_desfazer is not None:
        desfazer = rx.cond(
            (EstadoBase.desfazer_id > 0) & (EstadoBase.desfazer_tabela == tabela),
            rx.button(
                "Desfazer",
                on_click=ao_desfazer(EstadoBase.desfazer_id),
                type="button",
                variant="outline",
                color_scheme="gray",
                high_contrast=True,
                font_weight="700",
            ),
        )
    # CSS deve usar cores hex reais — nunca o nome de classe Tailwind (ex: "bg-red-50")
    # como valor de background/border, porque vira CSS invalido e o toast fica invisivel.
    # rx.match, e nao dict.get: o tipo so e conhecido no navegador.
    return rx.cond(
        EstadoBase.msg != "",
        rx.match(
            EstadoBase.tipo_msg,
            ("success", _caixa("#ecfdf5", "#065f46", "#a7f3d0", "circle-check", "#10b981", desfazer)),
            ("error", _caixa("#fef2f2", "#991b1b", "#fecaca", "circle-alert", "#ef4444", desfazer)),
            ("warning", _caixa("#fffbeb", "#92400e", "#fde68a", "triangle-alert", "#f59e0b", desfazer)),
            _caixa("#eff6ff", "#1e40af", "#bfdbfe", "info", "#3b82f6", desfazer),
        ),
        rx.fragment(),
    )

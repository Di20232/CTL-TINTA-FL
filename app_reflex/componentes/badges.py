#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Selo colorido do tipo de item."""

import reflex as rx


def _selo(tipo, fundo, texto, borda) -> rx.Component:
    return rx.badge(
        tipo,
        variant="soft",
        font_size="0.875rem",
        font_weight="600",
        padding="0.25rem 0.6rem",
        border_radius="9999px",
        background=fundo,
        color=texto,
        border=f"1px solid {borda}",
    )


def badge_tipo(tipo: str) -> rx.Component:
    """Badge colorido conforme o tipo do item."""
    return rx.match(
        tipo,
        ("Toner", _selo(tipo, "#eff6ff", "#1d4ed8", "#bfdbfe")),
        ("Tinta", _selo(tipo, "#faf5ff", "#6d28d9", "#e9d5ff")),
        ("Cartucho", _selo(tipo, "#fffbeb", "#b45309", "#fde68a")),
        _selo(tipo, "#f8fafc", "#334155", "#e2e8f0"),
    )

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cores, tamanhos e estilos compartilhados. Mude aqui, vale para todas as telas.

Toda cor de texto tem contraste de pelo menos 4,5:1 sobre PAPEL e FUNDO.
Foco, altura dos campos e tamanho minimo de toque ficam em assets/tema.css.
"""

TINTA = "#1747a6"  # acao
TINTA_HOVER = "#12388a"
TEXTO = "#18202a"
SUAVE = "#505b69"  # texto secundario
FUNDO = "#f2f4f7"
PAPEL = "#ffffff"
LINHA = "#d5dae1"
OK = "#17703d"
AVISO = "#8a5200"
FALTA = "#b3261e"
MENU = "#12233f"
MENU_TEXTO = "#d7deea"

PEQUENO = "0.875rem"  # 14px: menor texto do app
NORMAL = "1rem"

CARTAO = {
    "background": PAPEL,
    "border": f"1px solid {LINHA}",
    "border_radius": "0.625rem",
    "padding": ["1rem", "1.25rem"],
    "width": "100%",
    "min_width": "0",
}

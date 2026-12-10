#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pagina Receber — registrar o que chegou."""

import reflex as rx

from app_reflex.componentes import (
    bloco, botao, campo, celula, celula_opcional, conteudo_pagina, entrada_texto,
    layout_pagina, page_header, select_de_lista, tabela, toast,
)
from app_reflex.componentes.estilos import OK, PAPEL, TEXTO
from app_reflex.estados import EntradaState


def _linha(e: dict) -> rx.Component:
    return rx.table.row(
        celula(e["data"]),
        celula(e["nome"], font_weight="600"),
        celula(f"+{e['qtd_txt']}", font_weight="700", color=OK),
        celula_opcional(e["fornecedor"]),
        celula_opcional(e["valor_unitario"]),
    )


def _formulario() -> rx.Component:
    page = EntradaState
    return rx.form.root(
        rx.grid(
            campo("Item", select_de_lista(
                page.itens, name="item_id", placeholder="Escolha o item", required=True,
                on_change=page.ao_mudar_item,
            )),
            campo(f"Quantidade ({page.unidade})", entrada_texto(
                name="quantidade", type="number", min=0, step="0.5", placeholder="0", required=True,
            )),
            campo("Valor unitário (R$)", entrada_texto(
                name="valor_unitario", type="number", step="0.01", placeholder="0,00",
            ), dica="Opcional"),
            campo("Fornecedor", entrada_texto(name="fornecedor", placeholder="Opcional")),
            campo("Observação", rx.text_area(
                name="observacao", placeholder="Opcional", width="100%", rows="1",
                background=PAPEL, color=TEXTO,
            )),
            columns=rx.breakpoints(initial="1", sm="2", lg="3"),
            spacing="4",
            width="100%",
        ),
        rx.flex(
            botao("Registrar recebimento", "package-plus", type="submit"),
            botao("Limpar", variante="secundario", type="reset"),
            gap="0.75rem",
            wrap="wrap",
            padding_top="1rem",
        ),
        on_submit=page.salvar,
        key=page.form_versao,
        width="100%",
    )


def entrada() -> rx.Component:
    page = EntradaState
    conteudo = rx.box(
        toast(),
        conteudo_pagina(
            page_header("Receber material", "O que chegou entra no estoque com a data de hoje"),
            bloco(_formulario()),
            bloco(
                tabela(
                    ["Data", "Item", "Quantidade", "Fornecedor", "Valor"],
                    rx.foreach(page.entradas, _linha),
                    "Nenhum recebimento registrado ainda. Use o formulário acima.",
                    page.entradas.length() > 0,
                ),
                titulo="Últimos recebimentos",
            ),
        ),
        width="100%",
    )
    return rx.box(layout_pagina(conteudo, "/entrada"), on_mount=page.carregar, width="100%")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pagina Relatorios — consulta e export dos envios."""

import reflex as rx

from app_reflex.componentes import (
    bloco, botao, campo, celula, celula_opcional, conteudo_pagina, entrada_texto,
    layout_pagina, page_header, tabela, toast,
)
from app_reflex.componentes.estilos import LINHA, NORMAL, PAPEL, TEXTO
from app_reflex.estados import RelatoriosState

OPCOES_TODAS = "(Todas)"
OPCOES_TODOS = "(Todos)"


def _linha(r: dict) -> rx.Component:
    return rx.table.row(
        celula(r["data"]),
        celula(r["filial"], font_weight="600"),
        celula(r["departamento"]),
        celula(r["item"]),
        celula(r["qtd_txt"], font_weight="600"),
        celula_opcional(r["numero_chamado"]),
        celula_opcional(r["recebido_por"]),
    )


def _linha_total(a: dict) -> rx.Component:
    return rx.table.row(
        celula(a["filial"], font_weight="600"),
        celula(a["departamento"]),
        celula(a["total_txt"], font_weight="700"),
    )


def _filtro(itens: list, name: str, placeholder: str, opcao_tudo: str, valor, ao_mudar) -> rx.Component:
    """Select de filtro com opcao 'Todos/Todas' fixa no inicio."""
    return rx.select.root(
        rx.select.trigger(
            placeholder=placeholder,
            width="100%",
            css={"background": PAPEL, "color": TEXTO, "border": f"1px solid {LINHA}"},
        ),
        rx.select.content(
            rx.select.group(
                rx.select.item(opcao_tudo, value=opcao_tudo),
                rx.foreach(itens, lambda i: rx.select.item(i["nome"], value=i["nome"])),
            ),
        ),
        name=name,
        value=valor,
        on_change=ao_mudar,
        width="100%",
    )


def _filtros() -> rx.Component:
    page = RelatoriosState
    return rx.form.root(
        rx.flex(
            botao("Este mês", variante="secundario", type="button", on_click=page.periodo("este")),
            botao("Mês passado", variante="secundario", type="button", on_click=page.periodo("passado")),
            gap="0.75rem",
            wrap="wrap",
            margin_bottom="1rem",
        ),
        rx.grid(
            campo("De (dd/mm/aaaa)", entrada_texto(
                name="de", placeholder="Ex: 01/01/2026", value=page.filtro_de,
                on_change=page.set_filtro_de, max_length=10,
            )),
            campo("Até (dd/mm/aaaa)", entrada_texto(
                name="ate", placeholder="Ex: 31/12/2026", value=page.filtro_ate,
                on_change=page.set_filtro_ate, max_length=10,
            )),
            campo("Filial", _filtro(page.filiais, "filial", "Todas", OPCOES_TODAS, page.filtro_filial, page.set_filtro_filial)),
            campo("Departamento", _filtro(page.deptos, "departamento", "Todos", OPCOES_TODOS, page.filtro_departamento, page.set_filtro_departamento)),
            campo("Item", _filtro(page.itens, "item", "Todos", OPCOES_TODOS, page.filtro_item, page.set_filtro_item)),
            rx.flex(botao("Filtrar", "search", type="submit", width="100%"), align="end"),
            columns=rx.breakpoints(initial="1", sm="2", lg="3"),
            spacing="4",
            width="100%",
        ),
        on_submit=page.filtrar,
        width="100%",
    )


def relatorios() -> rx.Component:
    page = RelatoriosState
    conteudo = rx.box(
        toast(),
        conteudo_pagina(
            page_header("Relatórios", "Consulte e exporte os envios"),
            bloco(_filtros()),
            rx.flex(
                rx.box(
                    rx.text(f"{page.rows.length()} envio(s) encontrado(s)", font_size=NORMAL, color=TEXTO),
                    rx.text(
                        f"{page.total_ml} ml de tinta e {page.total_unidades} un de toner e cartucho",
                        font_size=NORMAL, color=TEXTO,
                    ),
                ),
                botao("Exportar CSV", "download", "secundario", on_click=page.exportar_csv),
                justify="between",
                align="center",
                gap="1rem",
                wrap="wrap",
                width="100%",
            ),
            rx.cond(
                page.agregados.length() > 0,
                bloco(
                    tabela(
                        ["Filial", "Departamento", "Total enviado"],
                        rx.foreach(page.agregados, _linha_total),
                        "",
                        page.agregados.length() > 0,
                    ),
                    titulo="Total por filial e departamento",
                ),
            ),
            bloco(
                tabela(
                    ["Data", "Filial", "Departamento", "Item", "Quantidade", "Chamado", "Recebido por"],
                    rx.foreach(page.rows, _linha),
                    "Nenhum envio com esses filtros. Mude o período ou escolha Todas.",
                    page.rows.length() > 0,
                ),
            ),
        ),
        width="100%",
    )
    return rx.box(layout_pagina(conteudo, "/relatorios"), on_mount=page.carregar, width="100%")

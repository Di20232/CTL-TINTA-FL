#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pagina Receber — registrar o que chegou."""

import reflex as rx

from app_reflex.componentes import (
    bloco, botao, campo, celula, celula_estorno, celula_opcional,
    conteudo_pagina, dialogo_estorno, entrada_texto, layout_pagina, mais_detalhes,
    medidor, page_header, select_de_lista, tabela, toast,
)
from app_reflex.componentes.estilos import OK, PAPEL, SUAVE, TEXTO
from app_reflex.estados import EntradaState


def _linha(e: dict) -> rx.Component:
    return rx.table.row(
        celula(e["data"]),
        celula(e["nome"], font_weight="600"),
        celula(
            f"+{e['qtd_txt']}", font_weight="700",
            color=rx.cond(e["estornado"], SUAVE, OK),
            text_decoration=rx.cond(e["estornado"], "line-through", "none"),
        ),
        celula_opcional(e["fornecedor"]),
        celula_opcional(e["valor_unitario"]),
        celula_opcional(e["registrado_por"]),
        celula_estorno(e),
    )


def _formulario() -> rx.Component:
    page = EntradaState
    return rx.form.root(
        rx.vstack(
            campo("Item", select_de_lista(
                page.itens, name="item_id", placeholder="Escolha o item", required=True,
                on_change=page.ao_mudar_item,
            )),
            rx.cond(
                page.saldo_txt != "",
                medidor(page.saldo_txt, page.minimo_txt, page.nivel_pct, page.minimo_pct, page.saldo_baixo),
            ),
            campo(f"Quantidade ({page.unidade})", entrada_texto(
                name="quantidade", type="number", min=0, step="any", placeholder="0", required=True,
            )),
            mais_detalhes(
                campo("Fornecedor", entrada_texto(name="fornecedor")),
                campo("Valor unitário (R$)", entrada_texto(
                    name="valor_unitario", type="number", step="0.01", placeholder="0,00",
                )),
                campo("Observação", rx.text_area(
                    name="observacao", width="100%", rows="2", background=PAPEL, color=TEXTO,
                )),
            ),
            spacing="4",
            width="100%",
            align="stretch",
        ),
        rx.flex(
            botao("Registrar recebimento", "package-plus", type="submit"),
            botao("Limpar", variante="secundario", type="button", on_click=page.limpar),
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
        toast("entradas", page.estornar),
        dialogo_estorno("Estornar recebimento?", page.estornar),
        conteudo_pagina(
            page_header("Receber material", "O que chegou entra no estoque com a data de hoje"),
            bloco(_formulario(), max_width="38rem"),
            bloco(
                tabela(
                    ["Data", "Item", "Quantidade", "Fornecedor", "Valor", "Registrado por", "Correção"],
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

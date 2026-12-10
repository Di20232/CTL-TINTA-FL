#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pagina Cadastros — filiais, departamentos e itens."""

import reflex as rx

from app_reflex.componentes import (
    badge_tipo, bloco, botao, botao_excluir, campo, conteudo_pagina,
    entrada_texto, layout_pagina, page_header, toast,
)
from app_reflex.componentes.estilos import FALTA, LINHA, NORMAL, PAPEL, PEQUENO, SUAVE, TEXTO
from app_reflex.estados import CadastrosState


def _acoes(tabela: str, r: dict, minimo="") -> rx.Component:
    """Editar sempre; lixeira para ativos, Reativar para desativados."""
    page = CadastrosState
    return rx.flex(
        rx.button(
            rx.icon(tag="pencil", width="1.125rem", height="1.125rem"),
            on_click=page.abrir_edicao(tabela, r["id"], r["nome"], minimo),
            type="button", variant="ghost", color=TEXTO, margin="0",
            aria_label=f"Editar {r['nome']}",
        ),
        rx.cond(
            r["ativo"],
            botao_excluir(r["nome"], page.excluir(tabela, r["id"])),
            botao("Reativar", variante="secundario", type="button", on_click=page.reativar(tabela, r["id"])),
        ),
        gap="0.25rem",
        align="center",
        flex_shrink="0",
    )


def _nome(r: dict, **props) -> rx.Component:
    return rx.flex(
        rx.text(r["nome"], font_size=NORMAL, color=rx.cond(r["ativo"], TEXTO, SUAVE), **props),
        rx.cond(r["ativo"], rx.fragment(), rx.text("Desativado", font_size=PEQUENO, color=SUAVE, font_style="italic")),
        gap="0.5rem",
        align="center",
        wrap="wrap",
    )


def _bloco_nomes(titulo: str, rotulo: str, tabela_db: str, itens: list, ao_adicionar) -> rx.Component:
    """Lista simples (filiais e departamentos)."""
    return bloco(
        rx.form.root(
            rx.flex(
                campo(rotulo, entrada_texto(name="nome", required=True)),
                botao("Adicionar", "plus", type="submit", flex_shrink="0"),
                gap="0.75rem",
                align="end",
            ),
            on_submit=ao_adicionar,
            reset_on_submit=True,
            width="100%",
        ),
        rx.box(
            rx.foreach(
                itens,
                lambda i: rx.flex(
                    _nome(i),
                    _acoes(tabela_db, i),
                    justify="between",
                    align="center",
                    gap="0.75rem",
                    border_bottom=f"1px solid {LINHA}",
                    padding="0.25rem 0",
                ),
            ),
            margin_top="0.75rem",
        ),
        titulo=titulo,
    )


def _linha_item(i: dict) -> rx.Component:
    return rx.flex(
        rx.box(
            rx.flex(_nome(i, font_weight="600"), badge_tipo(i["tipo"]), gap="0.5rem", align="center", wrap="wrap"),
            rx.text(f"Mínimo {i['min_txt']}", font_size=PEQUENO, color=SUAVE),
        ),
        _acoes("itens", i, i["minimo_txt"]),
        justify="between",
        align="center",
        gap="0.75rem",
        border_bottom=f"1px solid {LINHA}",
        padding="0.5rem 0",
    )


def _bloco_itens() -> rx.Component:
    page = CadastrosState
    return bloco(
        rx.form.root(
            rx.grid(
                campo("Nome", entrada_texto(name="nome", placeholder="Ex: Toner HP 12A", required=True)),
                campo("Tipo", rx.select(
                    ["Toner", "Tinta", "Cartucho"], name="tipo", width="100%", default_value="Toner",
                )),
                campo("Estoque mínimo", entrada_texto(
                    name="estoque_minimo", type="number", min=0, step=1,
                ), dica="Vazio usa o padrão: tinta 1 L, toner 5 un"),
                rx.flex(botao("Adicionar item", "plus", type="submit", width="100%"), align="center"),
                columns=rx.breakpoints(initial="1", sm="2", lg="4"),
                spacing="4",
                width="100%",
            ),
            on_submit=page.adicionar_item,
            reset_on_submit=True,
            width="100%",
        ),
        rx.cond(
            page.itens.length() > 0,
            rx.box(rx.foreach(page.itens, _linha_item), margin_top="1rem", width="100%"),
            rx.text("Nenhum item cadastrado ainda. Use os campos acima.", font_size=NORMAL, color=SUAVE, padding_top="1rem"),
        ),
        titulo="Itens de suprimento",
    )


def _rodape(*botoes) -> rx.Component:
    return rx.flex(*botoes, gap="0.75rem", justify="end", margin_top="1.25rem", wrap="wrap")


def _dialog_exclusao() -> rx.Component:
    """Sem lancamentos: excluir. Com lancamentos: desativar, mantendo o historico."""
    page = CadastrosState
    com_historico = page.confirm_total > 0
    return rx.alert_dialog.root(
        rx.alert_dialog.content(
            rx.alert_dialog.title(rx.cond(com_historico, "Desativar cadastro?", "Excluir cadastro?"), color=TEXTO),
            rx.alert_dialog.description(
                rx.cond(
                    com_historico,
                    f"'{page.confirm_nome}' tem {page.confirm_total} lançamento(s). Para não perder "
                    "o histórico, ele será desativado: some de Enviar e Receber, mas continua "
                    "nos relatórios. Dá para reativar depois.",
                    f"Excluir '{page.confirm_nome}'? Não dá para desfazer.",
                ),
                font_size=NORMAL,
                color=SUAVE,
                margin_top="0.5rem",
            ),
            _rodape(
                rx.alert_dialog.cancel(
                    botao("Cancelar", variante="secundario", on_click=page.cancelar_exclusao)
                ),
                rx.alert_dialog.action(
                    botao(
                        rx.cond(com_historico, "Desativar", "Excluir"),
                        variante="perigo",
                        on_click=page.confirmar_exclusao,
                    )
                ),
            ),
            max_width="28rem",
            background=PAPEL,
        ),
        open=page.confirm_open,
        on_open_change=page.cancelar_exclusao,
    )


def _dialog_edicao() -> rx.Component:
    page = CadastrosState
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title("Editar cadastro", color=TEXTO),
            rx.form.root(
                rx.vstack(
                    campo("Nome", entrada_texto(name="nome", default_value=page.editar_nome, required=True)),
                    rx.cond(
                        page.editar_tabela == "itens",
                        campo("Estoque mínimo", entrada_texto(
                            name="estoque_minimo", type="number", min=0, step="any",
                            default_value=page.editar_minimo, required=True,
                        )),
                    ),
                    rx.cond(
                        page.editar_erro != "",
                        rx.text(page.editar_erro, role="alert", font_size=NORMAL, font_weight="600", color=FALTA),
                    ),
                    spacing="4",
                    width="100%",
                ),
                _rodape(
                    rx.dialog.close(botao("Cancelar", variante="secundario", type="button")),
                    botao("Salvar", type="submit"),
                ),
                on_submit=page.salvar_edicao,
                key=page.editar_id,
                width="100%",
            ),
            max_width="28rem",
            background=PAPEL,
        ),
        open=page.editar_id > 0,
        on_open_change=page.fechar_edicao,
    )


def cadastros() -> rx.Component:
    page = CadastrosState
    conteudo = rx.box(
        toast(),
        _dialog_exclusao(),
        _dialog_edicao(),
        conteudo_pagina(
            page_header("Cadastros", "Filiais, departamentos e itens"),
            rx.grid(
                _bloco_nomes("Filiais", "Nome da filial", "filiais", page.filiais, page.adicionar_filial),
                _bloco_nomes("Departamentos", "Nome do departamento", "departamentos", page.deptos, page.adicionar_depto),
                columns=rx.breakpoints(initial="1", lg="2"),
                spacing="4",
                width="100%",
            ),
            _bloco_itens(),
        ),
        width="100%",
    )
    return rx.box(layout_pagina(conteudo, "/cadastros"), on_mount=page.carregar, width="100%")

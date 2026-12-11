#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Estado da pagina de Entrada de estoque."""

import logging
import math

import reflex as rx

import db

from app_reflex.estados._helpers import _rows_to_dicts, achar_por_nome, nivel
from app_reflex.estados.estado_base import EstadoBase, exige_login
from app_reflex.util_unidade import unidade_do_tipo, numero_br, validar_quantidade, tipo_por_nome

logger = logging.getLogger(__name__)


def _recebimentos():
    """Ultimos recebimentos prontos para a tabela (inclui estornados, marcados)."""
    mapa = tipo_por_nome(db.listar_itens())  # todos: historico inclui desativados
    linhas = _rows_to_dicts(db.ultimas_entradas(100))
    for e in linhas:
        e["tipo"] = mapa.get(str(e["nome"]).lower(), "Toner")
        e["qtd_txt"] = f"{numero_br(e['quantidade'])} {unidade_do_tipo(e['tipo'])}"
        e["data"] = db.to_display(e["data"])
        e["estornado"] = f"Estornado em {db.to_display(e['estornado_em'])}" if e["estornado_em"] else ""
    return linhas


class EntradaState(EstadoBase):
    """Estado da pagina de entrada de estoque."""

    itens: list[dict] = []
    entradas: list[dict] = []
    data: str = ""
    item_id: str = ""
    quantidade: str = ""
    fornecedor: str = ""
    valor_unitario: str = ""
    observacao: str = ""
    unidade: str = "un"
    saldo_txt: str = ""
    minimo_txt: str = ""
    nivel_pct: float = 0
    minimo_pct: float = 0
    saldo_baixo: bool = False
    form_versao: int = 0  # muda so quando grava: recria o formulario vazio

    @rx.event
    @exige_login
    def carregar(self):
        try:
            self.itens = _rows_to_dicts(db.listar_itens(so_ativos=True))
            self.entradas = _recebimentos()
            self.data = db.hoje()
            self.estorno_id = 0
            self.item_id = ""
            self.saldo_txt = ""
            self.unidade = "un"
        except Exception:
            logger.exception("Falha ao carregar pagina de entrada")
            self.notificar("Erro ao carregar dados. Contate o suporte.", "error")

    @rx.event
    @exige_login
    def ao_mudar_item(self, valor: str):
        """Mostra o medidor e a unidade quando o item e escolhido (id ou nome)."""
        item = next((i for i in self.itens if str(i["id"]) == str(valor)), None) or achar_por_nome(self.itens, valor)
        self.item_id = str(item["id"]) if item else ""
        if not item:
            self.saldo_txt = ""
            return
        minimo = item.get("estoque_minimo") or 0
        saldo = db.saldo_atual(item["id"])
        self.unidade = unidade_do_tipo(item["tipo"])
        self.saldo_txt = f"{numero_br(saldo)} {self.unidade}"
        self.minimo_txt = f"{numero_br(minimo)} {self.unidade}"
        self.nivel_pct, self.minimo_pct = nivel(saldo, minimo)
        self.saldo_baixo = bool(minimo and saldo <= minimo)

    @rx.event
    def limpar(self):
        self.item_id = ""
        self.saldo_txt = ""
        self.unidade = "un"
        self.form_versao += 1

    @rx.event
    @exige_login
    def estornar(self, registro_id: int):
        """Usado pelo botao Estornar da lista e pelo Desfazer do aviso."""
        self.estorno_id = 0
        try:
            if not db.estornar("entradas", int(registro_id)):
                self.notificar("Esse recebimento já estava estornado.", "info")
                return
            self.entradas = _recebimentos()
            self.saldo_txt = ""
            self.notificar("Recebimento estornado: o saldo foi ajustado.", "success")
        except Exception:
            logger.exception("Erro ao estornar entrada id=%s", registro_id)
            self.notificar("Erro ao estornar o recebimento.", "error")

    @rx.event
    @exige_login
    def salvar(self, form_data: dict):
        # Usa data atual automaticamente (timestamp)
        data_iso = db.hoje_iso()

        def campo(chave):
            # So texto e aceito: um payload com lista/numero vira campo vazio
            # (e cai na validacao) em vez de quebrar o handler no .strip().
            valor = form_data.get(chave)
            return valor.strip() if isinstance(valor, str) else ""

        item_id = campo("item_id")
        qtd_str = campo("quantidade")
        fornecedor = campo("fornecedor")
        valor_str = campo("valor_unitario")
        observacao = campo("observacao")

        # Valida item: deve existir entre os itens reais do banco
        # a tela envia o nome digitado; o id continua aceito
        if "item" in form_data:
            item = achar_por_nome(self.itens, campo("item"))
        else:
            item = next((i for i in self.itens if str(i["id"]) == item_id), None)
        if item is None:
            logger.warning(
                "Tentativa de entrada com item invalido: item_id=%s", item_id
            )
            self.notificar("Escolha um item da lista.", "error")
            return

        qtd, err = validar_quantidade(qtd_str, item["tipo"])
        if err:
            logger.warning(
                "Quantidade invalida para item %s (tipo=%s): %s",
                item.get("nome"), item.get("tipo"), err,
            )
            self.notificar(err, "error")
            return

        valor = None
        if valor_str:
            try:
                valor = float(valor_str.replace(",", "."))
            except (ValueError, TypeError) as exc:
                logger.warning(
                    "Valor unitario invalido para item %s: %r (%s)",
                    item.get("nome"), valor_str, exc,
                )
                self.notificar("Valor unitário inválido.", "error")
                return
            if not math.isfinite(valor):
                self.notificar("Valor unitário inválido.", "error")
                return
            if valor < 0:
                self.notificar("Valor unitário não pode ser negativo.", "error")
                return

        try:
            novo = db.inserir_entrada(
                data_iso, item["id"], qtd, fornecedor, valor, observacao,
                registrado_por=self.usuario_nome,
            )
        except ValueError as exc:
            logger.warning("Entrada recusada (item_id=%s): %s", item["id"], exc)
            self.notificar(str(exc), "error")
            return
        except Exception:
            logger.exception(
                "Erro ao registrar entrada (item_id=%s, qtd=%s, valor=%s)",
                item["id"], qtd, valor,
            )
            self.notificar("Erro ao registrar o recebimento. Contate o suporte.", "error")
            return

        logger.info(
            "Entrada registrada: item=%s (id=%s) qtd=%s valor=%s fornecedor=%s",
            item.get("nome"), item["id"], qtd, valor, fornecedor,
        )
        self.notificar(f"Recebimento registrado: {item['nome']}.", "success")
        self.desfazer_tabela = "entradas"
        self.desfazer_id = novo
        self.form_versao += 1
        self.item_id = ""
        self.saldo_txt = ""
        self.unidade = "un"
        try:
            self.entradas = _recebimentos()
        except Exception:
            logger.exception("Falha ao recarregar tabela de entradas apos registro")

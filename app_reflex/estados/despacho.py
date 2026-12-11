#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Estado da pagina Enviar (com confirmacao de estoque negativo e estorno)."""

import logging

import reflex as rx

import db
from app_reflex.estados._helpers import _rows_to_dicts, achar_por_nome, nivel
from app_reflex.estados.estado_base import EstadoBase, exige_login
from app_reflex.util_unidade import (
    tipo_por_nome, numero_br, unidade_do_tipo,
    validar_quantidade_despacho, quantidade_despacho_para_armazenar,
    unidade_despacho_do_tipo, formatar_despacho, formatar_saldo_duplo,
)

logger = logging.getLogger(__name__)


def _envios():
    """Ultimos envios prontos para a tabela (inclui os estornados, marcados)."""
    mapa = tipo_por_nome(db.listar_itens())  # todos: historico inclui desativados
    envios = _rows_to_dicts(db.ultimos_despachos(100))
    for d in envios:
        tipo = mapa.get(str(d["item"]).lower(), "Toner")
        d["qtd_txt"] = formatar_despacho(d["quantidade"], tipo)
        d["data"] = db.to_display(d["data"])
        d["estornado"] = f"Estornado em {db.to_display(d['estornado_em'])}" if d["estornado_em"] else ""
    return envios


class DespachoState(EstadoBase):
    """Estado da pagina de envio para filial."""

    filiais: list[dict] = []
    deptos: list[dict] = []
    itens: list[dict] = []
    despachos: list[dict] = []
    unidade: str = "un"  # unidade do campo de quantidade: "ml" (Tinta) ou "un"

    # Item escolhido e seu medidor
    item_id: str = ""
    saldo_item: float = 0
    saldo_txt: str = ""
    minimo_txt: str = ""
    nivel_pct: float = 0
    minimo_pct: float = 0
    saldo_baixo: bool = False

    data: str = ""  # dd/mm/aaaa
    quantidade: str = ""

    confirmacao_pendente: bool = False
    dados_pendentes: dict = {}
    form_versao: int = 0  # muda so quando grava: recria o formulario vazio

    def _item_por_id(self, item_id: str):
        """Retorna o dict do item pelo id (string). None se nao achar."""
        return next((i for i in self.itens if str(i["id"]) == item_id), None)

    @rx.var
    def data_campo(self) -> str:
        """A data no formato do seletor do navegador."""
        return db.to_iso(self.data) or ""

    @rx.var
    def previsao(self) -> str:
        """O que sobra se o envio for confirmado."""
        item = next((i for i in self.itens if str(i["id"]) == self.item_id), None)
        if item is None:
            return ""
        qtd, erro = validar_quantidade_despacho(self.quantidade, item["tipo"])
        if erro:
            return ""
        resto = round(self.saldo_item - quantidade_despacho_para_armazenar(qtd, item["tipo"]), 6)
        if resto < 0:
            return f"Faltam {formatar_despacho(-resto, item['tipo'])}: o estoque vai ficar negativo."
        texto = f"Depois deste envio ficam {formatar_despacho(resto, item['tipo'])}"
        minimo = item.get("estoque_minimo") or 0
        return texto + (", abaixo do mínimo." if minimo and resto <= minimo else ".")

    @rx.event
    @exige_login
    def carregar(self):
        try:
            self.filiais = _rows_to_dicts(db.listar("filiais", so_ativos=True))
            self.deptos = _rows_to_dicts(db.listar("departamentos", so_ativos=True))
            self.itens = _rows_to_dicts(db.listar_itens(so_ativos=True))
            self.despachos = _envios()
            self.data = db.hoje()
            self.confirmacao_pendente = False
            self.dados_pendentes = {}
            self.estorno_id = 0
            self.quantidade = ""
            self.item_id = ""
            self.saldo_txt = ""
            self.unidade = "un"
        except Exception:
            logger.exception("Erro ao carregar dados para envio")
            self.notificar("Erro ao carregar os dados de envio.", "error")

    @rx.event
    @exige_login
    def mudar_data(self, valor: str):
        self.data = db.to_display(valor)

    @rx.event
    @exige_login
    def mudar_quantidade(self, valor: str):
        self.quantidade = valor

    @rx.event
    @exige_login
    def ao_mudar_item(self, valor: str):
        """Atualiza medidor e unidade quando o item e escolhido (id ou nome)."""
        item = next((i for i in self.itens if str(i["id"]) == str(valor)), None) or achar_por_nome(self.itens, valor)
        self.item_id = str(item["id"]) if item else ""
        if not item:
            self.saldo_item = 0
            self.saldo_txt = ""
            return
        self.unidade = unidade_despacho_do_tipo(item["tipo"])
        self._medir(item, db.saldo_atual(item["id"]))

    def _medir(self, item, saldo):
        minimo = item.get("estoque_minimo") or 0
        self.saldo_item = saldo
        self.saldo_txt = formatar_saldo_duplo(saldo, item["tipo"])
        self.minimo_txt = f"{numero_br(minimo)} {unidade_do_tipo(item['tipo'])}"
        self.nivel_pct, self.minimo_pct = nivel(saldo, minimo)
        self.saldo_baixo = bool(minimo and saldo <= minimo)

    @rx.event
    @exige_login
    def salvar(self, form_data: dict):
        """Valida e registra ou solicita confirmacao de saldo negativo."""
        try:
            def campo(chave):
                valor = form_data.get(chave)
                return valor.strip() if isinstance(valor, str) else ""

            data_br = campo("data")
            if len(data_br) == 10 and data_br[4] == "-":  # seletor envia aaaa-mm-dd
                data_br = db.to_display(data_br)
            data_iso = db.to_iso(data_br)
            if not data_iso:
                self.notificar("Data inválida. Confira em Mais detalhes.", "error")
                return

            # a tela envia o nome digitado; o id continua aceito
            if "filial" in form_data:
                filial = achar_por_nome(self.filiais, campo("filial"))
            else:
                filial = next((f for f in self.filiais if str(f["id"]) == campo("filial_id")), None)
            if filial is None:
                self.notificar("Escolha uma filial da lista.", "error")
                return

            depto_id = campo("departamento_id")
            depto = next((d for d in self.deptos if str(d["id"]) == depto_id), None)
            if depto is None:
                self.notificar("Escolha o departamento.", "error")
                return

            if "item" in form_data:
                item = achar_por_nome(self.itens, campo("item"))
            else:
                item = self._item_por_id(campo("item_id"))
            if item is None:
                self.notificar("Escolha um item da lista.", "error")
                return

            qtd_str = campo("quantidade")
            qtd, err = validar_quantidade_despacho(qtd_str, item["tipo"])
            if err:
                self.notificar(err, "error")
                return
            # Tinta: digitou em ml, armazena em L (÷1000). Toner/Cartucho: 'un'.
            qtd_l = quantidade_despacho_para_armazenar(qtd, item["tipo"])

            saldo = db.saldo_atual(item["id"])
            self.saldo_item = saldo
            self.saldo_txt = formatar_saldo_duplo(saldo, item["tipo"])
            extras = [campo("chamado"), campo("recebedor"), campo("observacao")]

            # Reenviar o formulario nunca equivale a confirmar; so confirmar()
            # grava com saldo insuficiente.
            if qtd_l > saldo:
                self.confirmacao_pendente = True
                self.dados_pendentes = {
                    "data": data_br,
                    "filial_id": str(filial["id"]),
                    "departamento_id": depto_id,
                    "item_id": str(item["id"]),
                    "quantidade": qtd_str,  # texto digitado (ml/un) p/ revalidar
                    "chamado": extras[0],
                    "recebedor": extras[1],
                    "observacao": extras[2],
                }
                self.notificar(
                    f"Atenção: o saldo de '{item['nome']}' é {self.saldo_txt} "
                    f"e o envio é de {qtd} {unidade_despacho_do_tipo(item['tipo'])}. "
                    f"O estoque ficará negativo. Confirme o envio.",
                    "warning",
                )
                return

            try:
                novo = db.inserir_despacho(
                    data_iso, filial["id"], depto["id"], item["id"], qtd_l, *extras,
                    registrado_por=self.usuario_nome,
                )
            except Exception:
                logger.exception("Erro ao salvar envio")
                self.notificar("Erro ao registrar o envio no banco de dados.", "error")
                return
            self._pos_salvar(novo, filial["nome"])
        except Exception as exc:
            logger.exception("Falha inesperada em salvar envio: %s", exc)
            self.notificar("Erro inesperado ao salvar o envio.", "error")

    @rx.event
    @exige_login
    def confirmar(self):
        """Confirma o envio pendente (estoque negativo)."""
        try:
            pend = dict(self.dados_pendentes)
            if not pend:
                self.confirmacao_pendente = False
                return

            data_iso = db.to_iso(pend["data"])
            filial = next((f for f in self.filiais if str(f["id"]) == pend["filial_id"]), None)
            depto = next((d for d in self.deptos if str(d["id"]) == pend["departamento_id"]), None)
            item = self._item_por_id(pend["item_id"])
            qtd, err = validar_quantidade_despacho(pend["quantidade"], item["tipo"] if item else "Toner")
            if not data_iso or err or filial is None or depto is None or item is None:
                self.notificar("Dados inválidos no envio pendente.", "error")
                self.confirmacao_pendente = False
                return

            try:
                novo = db.inserir_despacho(
                    data_iso, filial["id"], depto["id"], item["id"],
                    quantidade_despacho_para_armazenar(qtd, item["tipo"]),
                    pend.get("chamado"), pend.get("recebedor"), pend.get("observacao"),
                    registrado_por=self.usuario_nome,
                )
            except Exception:
                logger.exception("Erro ao confirmar envio negativo no banco")
                self.notificar("Erro ao confirmar o envio no banco de dados.", "error")
                self.confirmacao_pendente = False
                return
            self._pos_salvar(novo, filial["nome"])
        except Exception as exc:
            logger.exception("Falha inesperada ao confirmar envio: %s", exc)
            self.notificar("Erro inesperado ao confirmar o envio.", "error")

    @rx.event
    def cancelar(self):
        self.confirmacao_pendente = False
        self.dados_pendentes = {}
        self.notificar("Envio cancelado.", "info")

    @rx.event
    @exige_login
    def estornar(self, registro_id: int):
        """Usado pelo botao Estornar da lista e pelo Desfazer do aviso."""
        self.estorno_id = 0
        try:
            if not db.estornar("despachos", int(registro_id)):
                self.notificar("Esse envio já estava estornado.", "info")
                return
            self.despachos = _envios()
            self.notificar("Envio estornado: o saldo voltou ao estoque.", "success")
            item = self._item_por_id(self.item_id)
            if item:
                self._medir(item, db.saldo_atual(item["id"]))
        except Exception:
            logger.exception("Erro ao estornar envio id=%s", registro_id)
            self.notificar("Erro ao estornar o envio.", "error")

    def _pos_salvar(self, novo_id, filial_nome):
        """Apos registrar: avisa com Desfazer, recarrega a lista, limpa o form."""
        self.confirmacao_pendente = False
        self.dados_pendentes = {}
        self.notificar(f"Envio registrado para {filial_nome}.", "success")
        self.desfazer_tabela = "despachos"
        self.desfazer_id = novo_id
        self.despachos = _envios()
        self.data = db.hoje()
        self.quantidade = ""
        self.item_id = ""
        self.saldo_item = 0
        self.saldo_txt = ""
        self.unidade = "un"
        self.form_versao += 1

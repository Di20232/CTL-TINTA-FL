#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Estado da pagina de Cadastros (CRUD de filiais, departamentos, itens)."""

import logging
import math

import reflex as rx

import db

from app_reflex.estados._helpers import _rows_to_dicts
from app_reflex.estados.estado_base import EstadoBase
from app_reflex.util_unidade import unidade_do_tipo, numero_br

logger = logging.getLogger(__name__)


class CadastrosState(EstadoBase):
    """Estado da pagina de cadastros."""

    filiais: list[dict] = []
    deptos: list[dict] = []
    itens: list[dict] = []

    # Form de item
    item_nome: str = ""
    item_tipo: str = "Toner"
    item_minimo: str = "0"

    # Form simples (filial/depto)
    registros: list[dict] = []

    # Dialogo de exclusao: sem lancamentos exclui, com lancamentos desativa.
    # _pending_payload: copia guardada ANTES de o dialogo fechar, porque
    # on_open_change (cancelar_exclusao) pode limpar confirm_* no meio.
    confirm_open: bool = False
    confirm_tabela: str = ""
    confirm_id: int = 0
    confirm_nome: str = ""
    confirm_total: int = 0  # quantidade de lancamentos vinculados
    _pending_payload: dict = {}

    # Dialogo de edicao
    editar_tabela: str = ""
    editar_id: int = 0
    editar_nome: str = ""
    editar_minimo: str = ""
    editar_erro: str = ""

    @rx.event
    def carregar(self):
        self._recarregar()

    def _recarregar(self):
        try:
            self.filiais = _rows_to_dicts(db.listar("filiais"))
            self.deptos = _rows_to_dicts(db.listar("departamentos"))
            self.itens = _rows_to_dicts(db.listar_itens())
            for i in self.itens:
                unid = unidade_do_tipo(i["tipo"])
                i["min_txt"] = f"{numero_br(i['estoque_minimo'])} {unid}"
                i["unidade"] = unid
                i["minimo_txt"] = numero_br(i["estoque_minimo"])
        except Exception:
            logger.exception("Falha ao recarregar listas de cadastros")
            self.notificar("Erro ao carregar os cadastros.", "error")

    # ---------------- Filiais ----------------
    @rx.event
    def adicionar_filial(self, form_data: dict):
        nome = (form_data.get("nome") or "").strip()
        if not nome:
            logger.debug("adicionar_filial: nome vazio, operacao cancelada")
            self.notificar("Digite um nome para a filial.", "error")
            return
        try:
            inserido = db.inserir("filiais", nome)
        except Exception:
            logger.exception("Erro inesperado ao inserir filial '%s'", nome)
            self.notificar("Erro ao salvar a filial.", "error")
            return
        if inserido:
            logger.info("Filial '%s' adicionada", nome)
            self.notificar(f"Filial '{nome}' adicionada com sucesso!", "success")
        else:
            logger.info("Filial '%s' nao inserida (nome duplicado)", nome)
            self.notificar(f"Já existe uma filial com o nome '{nome}'.", "error")
        self._recarregar()

    # ---------------- Departamentos ----------------
    @rx.event
    def adicionar_depto(self, form_data: dict):
        nome = (form_data.get("nome") or "").strip()
        if not nome:
            logger.debug("adicionar_depto: nome vazio, operacao cancelada")
            self.notificar("Digite um nome para o departamento.", "error")
            return
        try:
            inserido = db.inserir("departamentos", nome)
        except Exception:
            logger.exception("Erro inesperado ao inserir departamento '%s'", nome)
            self.notificar("Erro ao salvar o departamento.", "error")
            return
        if inserido:
            logger.info("Departamento '%s' adicionado", nome)
            self.notificar(f"Departamento '{nome}' adicionado com sucesso!", "success")
        else:
            logger.info("Departamento '%s' nao inserido (nome duplicado)", nome)
            self.notificar(f"Já existe um departamento com o nome '{nome}'.", "error")
        self._recarregar()

    # ---------------- Itens ----------------
    @rx.event
    def adicionar_item(self, form_data: dict):
        nome = (form_data.get("nome") or "").strip()
        tipo = (form_data.get("tipo") or "").strip() or "Toner"
        minimo_str = (form_data.get("estoque_minimo") or "").strip()

        # Define estoque mínimo padrão baseado no tipo se não especificado
        if not minimo_str:
            if tipo.lower() == "tinta":
                minimo = 1  # 1 litro para tinta
            else:  # Toner ou Cartucho
                minimo = 5  # 5 unidades para toner/cartucho
        else:
            try:
                minimo = int(minimo_str)
            except (TypeError, ValueError):
                logger.warning(
                    "adicionar_item: estoque minimo invalido '%s'", minimo_str
                )
                self.notificar("Estoque mínimo deve ser um número.", "error")
                return
            if minimo < 0:
                self.notificar("Estoque mínimo não pode ser negativo.", "error")
                return

        if not nome:
            self.notificar("Digite um nome para o item.", "error")
            return
        try:
            inserido = db.inserir_item(nome, tipo, minimo)
        except Exception:
            logger.exception("Erro inesperado ao inserir item '%s'", nome)
            self.notificar("Erro ao salvar o item.", "error")
            return
        if inserido:
            logger.info("Item '%s' (tipo=%s, minimo=%d) adicionado", nome, tipo, minimo)
            self.notificar(f"Item '{nome}' adicionado com sucesso!", "success")
        else:
            logger.info("Item '%s' nao inserido (nome duplicado)", nome)
            self.notificar(f"Já existe um item com o nome '{nome}'.", "error")
        self._recarregar()

    # ---------------- Edicao ----------------
    @rx.event
    def abrir_edicao(self, tabela: str, registro_id: int, nome: str, minimo: str = ""):
        self.editar_tabela = tabela
        self.editar_id = int(registro_id)
        self.editar_nome = nome
        self.editar_minimo = str(minimo)
        self.editar_erro = ""

    @rx.event
    def fechar_edicao(self, aberto=None):
        self.editar_id = 0

    @rx.event
    def salvar_edicao(self, form_data: dict):
        self.editar_erro = ""
        nome = (form_data.get("nome") or "").strip()
        if not nome:
            self.editar_erro = "Digite um nome."
            return
        minimo = None
        if self.editar_tabela == "itens":
            texto = str(form_data.get("estoque_minimo") or "").strip().replace(",", ".")
            try:
                minimo = float(texto)
            except ValueError:
                self.editar_erro = "Estoque mínimo deve ser um número."
                return
            if not math.isfinite(minimo) or minimo < 0:
                self.editar_erro = "Estoque mínimo não pode ser negativo."
                return
            minimo = int(minimo) if minimo == int(minimo) else minimo
        try:
            ok = db.atualizar(self.editar_tabela, self.editar_id, nome, minimo)
        except Exception:
            logger.exception("Erro ao editar %s id=%s", self.editar_tabela, self.editar_id)
            self.editar_erro = "Erro ao salvar a alteração."
            return
        if not ok:
            self.editar_erro = f"Já existe um cadastro com o nome '{nome}'."
            return
        self.editar_id = 0
        self.notificar(f"'{nome}' atualizado.", "success")
        self._recarregar()

    # ---------------- Exclusao e desativacao ----------------
    def _nome_do_registro(self, tabela: str, registro_id: int) -> str:
        """Nome exibivel do registro, para o dialogo de confirmacao."""
        lista = {"filiais": self.filiais, "departamentos": self.deptos, "itens": self.itens}.get(tabela, [])
        return next((r["nome"] for r in lista if r["id"] == registro_id), "(registro)")

    @rx.event
    def excluir(self, tabela: str, registro_id: int):
        """Clique na lixeira: conta os lancamentos e abre a confirmacao."""
        try:
            registro_id = int(registro_id)
        except (TypeError, ValueError):
            logger.warning("excluir: registro_id invalido %r", registro_id)
            self.notificar("Registro inválido.", "error")
            return
        tabela = str(tabela or "")
        colunas = {"filiais": ("filial_id",), "departamentos": ("departamento_id",), "itens": ("item_id",)}
        if tabela not in colunas:
            self.notificar("Tipo de registro inválido.", "error")
            return
        coluna = colunas[tabela][0]
        conn = db.get_conn()
        try:
            total = conn.execute(f"SELECT COUNT(*) FROM despachos WHERE {coluna} = ?", (registro_id,)).fetchone()[0]
            if tabela == "itens":
                total += conn.execute("SELECT COUNT(*) FROM entradas WHERE item_id = ?", (registro_id,)).fetchone()[0]
        except Exception:
            logger.exception("Erro ao consultar dependencias de %s id=%d", tabela, registro_id)
            self.notificar("Erro ao verificar os lançamentos do registro.", "error")
            return
        finally:
            conn.close()
        self.confirm_open = True
        self.confirm_tabela = tabela
        self.confirm_id = registro_id
        self.confirm_nome = self._nome_do_registro(tabela, registro_id)
        self.confirm_total = total

    @rx.event
    def confirmar_exclusao(self):
        """Sem lancamentos: exclui. Com lancamentos: desativa, nunca apaga historico."""
        self._pending_payload = {
            "tabela": self.confirm_tabela,
            "id": int(self.confirm_id or 0),
            "nome": self.confirm_nome,
            "total": self.confirm_total,
        }
        self._fechar_confirmacao()
        pend, self._pending_payload = self._pending_payload, {}
        tabela, rid, nome = pend["tabela"], pend["id"], pend["nome"]
        if tabela not in ("filiais", "departamentos", "itens") or not rid:
            self.notificar("Registro inválido para exclusão.", "error")
            return
        if pend["total"]:
            self._mudar_ativo(tabela, rid, nome, False)
            return
        try:
            # db.excluir recusa se surgiu lancamento depois da pergunta
            excluido = db.excluir(tabela, rid)
        except Exception:
            logger.exception("Erro inesperado ao excluir %s id=%d", tabela, rid)
            excluido = False
        if excluido:
            logger.info("%s '%s' (id=%d) excluido(a)", tabela, nome, rid)
            self.notificar(f"'{nome}' excluído(a).", "success")
        else:
            self.notificar("Não foi possível excluir: o registro ganhou lançamentos. Desative-o.", "error")
        self._recarregar()

    @rx.event
    def reativar(self, tabela: str, registro_id: int):
        self._mudar_ativo(tabela, int(registro_id), self._nome_do_registro(tabela, int(registro_id)), True)

    def _mudar_ativo(self, tabela, rid, nome, ativo):
        try:
            db.definir_ativo(tabela, rid, ativo)
        except Exception:
            logger.exception("Erro ao mudar ativo de %s id=%d", tabela, rid)
            self.notificar("Erro ao salvar a alteração.", "error")
            return
        logger.info("%s '%s' (id=%d) ativo=%s", tabela, nome, rid, ativo)
        self.notificar(
            f"'{nome}' reativado(a)." if ativo
            else f"'{nome}' desativado(a). O histórico foi mantido.",
            "success",
        )
        self._recarregar()

    @rx.event
    def cancelar_exclusao(self, aberto=None):
        """Fecha o dialogo sem excluir (botao Cancelar, Escape ou clique fora)."""
        self._fechar_confirmacao()

    def _fechar_confirmacao(self):
        self.confirm_open = False
        self.confirm_tabela = ""
        self.confirm_id = 0
        self.confirm_nome = ""
        self.confirm_total = 0

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Estados de entrada (login), troca de senha e cadastro de usuarios."""

import logging

import reflex as rx

import contas
import db
from app_reflex.estados.estado_base import EstadoBase, exige_login

logger = logging.getLogger(__name__)


def _campo(form_data, chave):
    valor = form_data.get(chave)
    return valor if isinstance(valor, str) else ""


class EntrarState(EstadoBase):
    """Tela /entrar. Sem usuarios no computador local, cria o primeiro administrador."""

    erro: str = ""
    primeiro_acesso: bool = False

    @rx.event
    def carregar_entrada(self):
        self.erro = ""
        if contas.usuario_da_sessao(self.token):
            return rx.redirect("/")
        # no Render o primeiro administrador vem das variaveis de ambiente
        self.primeiro_acesso = self._pode_criar_primeiro_admin()

    @staticmethod
    def _pode_criar_primeiro_admin():
        """So no computador local: no ar, o administrador vem das variaveis."""
        return not db.usa_postgres() and not db.no_servidor() and contas.contar_usuarios() == 0

    def _abrir_sessao(self, usuario):
        self.token = contas.criar_sessao(usuario["id"])
        self._entrar_como(usuario)
        self.erro = ""
        return rx.redirect("/")

    @rx.event
    def entrar(self, form_data: dict):
        try:
            usuario, erro = contas.autenticar(_campo(form_data, "login"), _campo(form_data, "senha"))
        except Exception:
            logger.exception("Erro ao autenticar")
            self.erro = "Não foi possível entrar agora. Tente de novo em instantes."
            return
        if usuario is None:
            self.erro = erro
            return
        return self._abrir_sessao(usuario)

    @rx.event
    def criar_primeiro_admin(self, form_data: dict):
        if not self._pode_criar_primeiro_admin():
            self.primeiro_acesso = False
            self.erro = "O administrador já existe. Entre com login e senha."
            return
        if _campo(form_data, "senha") != _campo(form_data, "confirmar"):
            self.erro = "As duas senhas não são iguais."
            return
        try:
            novo = contas.criar_usuario(
                _campo(form_data, "nome"), _campo(form_data, "login"), _campo(form_data, "senha"), admin=True,
            )
        except ValueError as exc:
            self.erro = str(exc)
            return
        self.primeiro_acesso = False
        usuario, _ = contas.autenticar(_campo(form_data, "login"), _campo(form_data, "senha"))
        return self._abrir_sessao(usuario or {"id": novo, "nome": _campo(form_data, "nome"), "admin": True})


class SenhaState(EstadoBase):
    """Tela Minha senha."""

    erro: str = ""
    versao: int = 0

    @rx.event
    @exige_login
    def trocar(self, form_data: dict):
        if _campo(form_data, "nova") != _campo(form_data, "confirmar"):
            self.erro = "As duas senhas novas não são iguais."
            return
        try:
            self.token = contas.trocar_propria_senha(
                self._usuario_id, _campo(form_data, "atual"), _campo(form_data, "nova"),
            )
        except ValueError as exc:
            self.erro = str(exc)
            return
        self.erro = ""
        self.versao += 1
        self.notificar("Senha trocada. As outras sessões abertas foram encerradas.", "success")


class UsuariosState(EstadoBase):
    """Tela Usuarios (so administrador)."""

    usuarios: list[dict] = []
    form_versao: int = 0
    alvo_id: int = 0
    alvo_nome: str = ""
    erro_dialogo: str = ""

    def _recarregar(self):
        self.usuarios = contas.listar_usuarios()

    @rx.event
    @exige_login(so_admin=True)
    def carregar(self):
        try:
            self._recarregar()
        except Exception:
            logger.exception("Erro ao listar usuarios")
            self.notificar("Erro ao carregar os usuários.", "error")

    @rx.event
    @exige_login(so_admin=True)
    def criar(self, form_data: dict):
        try:
            contas.criar_usuario(
                _campo(form_data, "nome"), _campo(form_data, "login"), _campo(form_data, "senha"),
                admin=bool(form_data.get("admin")),
            )
        except ValueError as exc:
            self.notificar(str(exc), "error")
            return
        self.notificar(f"Conta de {_campo(form_data, 'nome').strip()} criada.", "success")
        self.form_versao += 1
        self._recarregar()

    @rx.event
    @exige_login(so_admin=True)
    def abrir_redefinir(self, usuario_id: int, nome: str):
        self.alvo_id = int(usuario_id)
        self.alvo_nome = nome
        self.erro_dialogo = ""

    @rx.event
    def fechar_redefinir(self, aberto=None):
        self.alvo_id = 0

    @rx.event
    @exige_login(so_admin=True)
    def salvar_redefinir(self, form_data: dict):
        try:
            contas.redefinir_senha(self.alvo_id, _campo(form_data, "senha"))
        except ValueError as exc:
            self.erro_dialogo = str(exc)
            return
        self.notificar(f"Senha de {self.alvo_nome} redefinida. Avise a pessoa.", "success")
        self.alvo_id = 0

    @rx.event
    @exige_login(so_admin=True)
    def mudar_ativo(self, usuario_id: int, ativo: bool):
        if int(usuario_id) == self._usuario_id and not ativo:
            self.notificar("Você não pode desativar a própria conta.", "error")
            return
        try:
            contas.definir_usuario_ativo(int(usuario_id), ativo)
        except ValueError as exc:
            self.notificar(str(exc), "error")
            return
        self.notificar("Conta reativada." if ativo else "Conta desativada. A pessoa saiu do sistema.", "success")
        self._recarregar()

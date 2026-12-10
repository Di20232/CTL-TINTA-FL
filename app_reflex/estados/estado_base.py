#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Estado base: login, avisos, desfazer e confirmacao de estorno."""

import functools
import logging
import os
import time

import reflex as rx

import contas
import db

logger = logging.getLogger(__name__)

REVALIDAR_A_CADA = 60  # segundos entre conferencias da sessao no banco
# o cookie e configurado quando as telas sao compiladas (no build do Render)
EM_PRODUCAO = bool(os.environ.get("DATABASE_URL") or os.environ.get("RENDER_EXTERNAL_URL"))


def _conferir(estado, so_admin=False):
    """True se ha usuario logado (e admin, quando pedido). Confere o banco a cada minuto."""
    if not estado._usuario_id or time.monotonic() - estado._conferido_em > REVALIDAR_A_CADA:
        usuario = contas.usuario_da_sessao(estado.token)
        estado._entrar_como(usuario)
    return bool(estado._usuario_id) and (estado._usuario_admin or not so_admin)


def exige_login(fn=None, *, so_admin=False):
    """Todo evento que le ou grava dados passa por aqui: o navegador pode chamar
    eventos direto, entao a tela esconder um botao nao basta."""
    def decorar(f):
        @functools.wraps(f)
        def envolvido(self, *args, **kwargs):
            if not _conferir(self, so_admin):
                if self._usuario_id:
                    logger.warning("Evento de administrador recusado: %s", f.__name__)
                    return rx.redirect("/")
                return rx.redirect("/entrar")
            return f(self, *args, **kwargs)
        envolvido._exige_login = True
        return envolvido
    return decorar(fn) if fn else decorar


class EstadoBase(rx.State):
    """Base comum a todas as paginas."""

    # cookie da sessao; o banco guarda so o hash do token
    token: str = rx.Cookie(
        "", name="ctl_sessao", max_age=contas.DIAS_SESSAO * 86400,
        same_site="strict", secure=EM_PRODUCAO,
    )
    # quem esta logado: as variaveis com _ ficam so no servidor
    _usuario_id: int = 0
    _usuario_admin: bool = False
    _conferido_em: float = 0
    usuario_nome: str = ""
    usuario_admin: bool = False  # so para a tela mostrar o menu certo

    msg: str = ""
    tipo_msg: str = ""  # success | error | warning | info

    # lancamento recem-gravado que o aviso pode desfazer
    desfazer_tabela: str = ""
    desfazer_id: int = 0

    # lancamento aguardando confirmacao de estorno
    estorno_id: int = 0
    estorno_texto: str = ""

    def _entrar_como(self, usuario):
        self._usuario_id = usuario["id"] if usuario else 0
        self._usuario_admin = bool(usuario and usuario["admin"])
        self._conferido_em = time.monotonic()
        self.usuario_nome = usuario["nome"] if usuario else ""
        self.usuario_admin = self._usuario_admin

    def notificar(self, texto: str, tipo: str = "success"):
        """Define a mensagem do toast."""
        self.msg = texto
        self.tipo_msg = tipo
        self.desfazer_id = 0

    def limpar_msg(self):
        self.msg = ""
        self.tipo_msg = ""
        self.desfazer_id = 0

    @rx.event
    def exigir_login(self):
        """on_load de toda pagina interna."""
        self.limpar_msg()  # aviso de outra tela nao acompanha a navegacao
        self._conferido_em = 0
        if not _conferir(self):
            return rx.redirect("/entrar")

    @rx.event
    def exigir_admin(self):
        self.limpar_msg()
        self._conferido_em = 0
        if not _conferir(self):
            return rx.redirect("/entrar")
        if not self._usuario_admin:
            return rx.redirect("/")

    @rx.event
    def sair(self):
        try:
            contas.encerrar_sessao(self.token)
        except Exception:
            logger.exception("Erro ao encerrar sessao")
        self.token = ""
        self._entrar_como(None)
        return rx.redirect("/entrar")

    @rx.event
    @exige_login
    def pedir_estorno(self, registro_id: int, texto: str):
        self.estorno_id = registro_id
        self.estorno_texto = texto

    @rx.event
    def cancelar_estorno(self, aberto=None):
        self.estorno_id = 0

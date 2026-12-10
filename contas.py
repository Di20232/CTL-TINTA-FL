#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Usuarios, senhas e sessoes do Controle de Tinta.

Senhas com scrypt (biblioteca padrao). A sessao e um token aleatorio que fica no
cookie do navegador; no banco so o hash dele.
"""

import datetime
import hashlib
import hmac
import logging
import os
import secrets
from contextlib import closing

import db

logger = logging.getLogger(__name__)

SENHA_MINIMA = 8
DIAS_SESSAO = 30
ERROS_ANTES_DE_BLOQUEAR = 5
_SCRYPT = {"n": 2 ** 14, "r": 8, "p": 1}


def _agora():
    return datetime.datetime.now(datetime.timezone.utc)


def _texto(momento):
    return momento.strftime("%Y-%m-%dT%H:%M:%SZ")


def _momento(texto):
    return datetime.datetime.strptime(texto, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)


def gerar_hash(senha):
    sal = secrets.token_bytes(16)
    chave = hashlib.scrypt(senha.encode("utf-8"), salt=sal, **_SCRYPT)
    return f"scrypt${sal.hex()}${chave.hex()}"


def conferir_senha(senha, guardado):
    try:
        _, sal, chave = guardado.split("$")
        calculada = hashlib.scrypt(senha.encode("utf-8"), salt=bytes.fromhex(sal), **_SCRYPT)
        return hmac.compare_digest(calculada.hex(), chave)
    except (ValueError, AttributeError):
        return False


_HASH_FALSO = gerar_hash(secrets.token_urlsafe(12))


def normalizar_login(login):
    return str(login or "").strip().lower()


def validar_senha(senha):
    """Mensagem de erro, ou "" se a senha serve."""
    if len(senha or "") < SENHA_MINIMA:
        return f"A senha precisa ter pelo menos {SENHA_MINIMA} caracteres."
    return ""


def contar_usuarios():
    with closing(db.get_conn()) as conn:
        return conn.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]


def listar_usuarios():
    with closing(db.get_conn()) as conn:
        linhas = conn.execute("SELECT id, nome, login, admin, ativo FROM usuarios ORDER BY nome").fetchall()
    return [dict(l) for l in linhas]


def criar_usuario(nome, login, senha, admin=False):
    """Id do usuario criado. ValueError com a mensagem para a tela se nao der."""
    nome, login = str(nome or "").strip(), normalizar_login(login)
    if not nome or not login:
        raise ValueError("Preencha nome e login.")
    if any(c.isspace() for c in login):
        raise ValueError("O login não pode ter espaços.")
    erro = validar_senha(senha)
    if erro:
        raise ValueError(erro)
    with closing(db.get_conn()) as conn:
        try:
            novo = conn.execute(
                "INSERT INTO usuarios (nome, login, senha_hash, admin) VALUES (?, ?, ?, ?) RETURNING id",
                (nome, login, gerar_hash(senha), 1 if admin else 0),
            ).fetchone()[0]
            conn.commit()
        except db.ERROS_INTEGRIDADE:
            conn.rollback()
            raise ValueError(f"Já existe o login '{login}'.") from None
    logger.info("Usuario '%s' criado (admin=%s)", login, admin)
    return novo


def autenticar(login, senha):
    """(usuario, "") se a senha confere; (None, mensagem) se nao."""
    login = normalizar_login(login)
    with closing(db.get_conn()) as conn:
        u = conn.execute(
            "SELECT id, nome, login, senha_hash, admin, ativo, erros, bloqueado_ate FROM usuarios WHERE login = ?",
            (login,),
        ).fetchone()
        if u is None or not u["ativo"]:
            conferir_senha(senha, _HASH_FALSO)  # mesmo tempo de resposta que um login existente
            return None, "Login ou senha incorretos."
        if u["bloqueado_ate"] and _momento(u["bloqueado_ate"]) > _agora():
            return None, "Muitas tentativas erradas. Espere um minuto e tente de novo."
        if not conferir_senha(senha, u["senha_hash"]):
            erros = u["erros"] + 1
            bloqueio = None
            if erros >= ERROS_ANTES_DE_BLOQUEAR:
                minutos = min(2 ** (erros - ERROS_ANTES_DE_BLOQUEAR), 15)
                bloqueio = _texto(_agora() + datetime.timedelta(minutes=minutos))
            conn.execute("UPDATE usuarios SET erros = ?, bloqueado_ate = ? WHERE id = ?", (erros, bloqueio, u["id"]))
            conn.commit()
            logger.warning("Senha errada para '%s' (%d tentativas)", login, erros)
            return None, "Login ou senha incorretos."
        conn.execute("UPDATE usuarios SET erros = 0, bloqueado_ate = NULL WHERE id = ?", (u["id"],))
        conn.commit()
    return {"id": u["id"], "nome": u["nome"], "login": u["login"], "admin": bool(u["admin"])}, ""


def _hash_token(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def criar_sessao(usuario_id):
    token = secrets.token_urlsafe(32)
    expira = _texto(_agora() + datetime.timedelta(days=DIAS_SESSAO))
    with closing(db.get_conn()) as conn, conn:
        conn.execute("DELETE FROM sessoes WHERE expira_em < ?", (_texto(_agora()),))
        conn.execute(
            "INSERT INTO sessoes (token_hash, usuario_id, expira_em) VALUES (?, ?, ?)",
            (_hash_token(token), usuario_id, expira),
        )
    return token


def usuario_da_sessao(token):
    """Usuario ativo dono do token ainda valido, ou None."""
    if not token:
        return None
    with closing(db.get_conn()) as conn:
        u = conn.execute(
            """SELECT u.id, u.nome, u.login, u.admin FROM sessoes s
               JOIN usuarios u ON u.id = s.usuario_id
               WHERE s.token_hash = ? AND s.expira_em > ? AND u.ativo = 1""",
            (_hash_token(token), _texto(_agora())),
        ).fetchone()
    if u is None:
        return None
    return {"id": u["id"], "nome": u["nome"], "login": u["login"], "admin": bool(u["admin"])}


def encerrar_sessao(token):
    if token:
        with closing(db.get_conn()) as conn, conn:
            conn.execute("DELETE FROM sessoes WHERE token_hash = ?", (_hash_token(token),))


def _encerrar_sessoes(conn, usuario_id):
    conn.execute("DELETE FROM sessoes WHERE usuario_id = ?", (usuario_id,))


def redefinir_senha(usuario_id, nova):
    """Troca a senha e derruba as sessoes abertas da pessoa."""
    erro = validar_senha(nova)
    if erro:
        raise ValueError(erro)
    with closing(db.get_conn()) as conn, conn:
        conn.execute(
            "UPDATE usuarios SET senha_hash = ?, erros = 0, bloqueado_ate = NULL WHERE id = ?",
            (gerar_hash(nova), usuario_id),
        )
        _encerrar_sessoes(conn, usuario_id)


def trocar_propria_senha(usuario_id, atual, nova):
    """Confere a senha atual e devolve uma sessao nova; as outras caem."""
    with closing(db.get_conn()) as conn:
        u = conn.execute("SELECT senha_hash FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    if u is None or not conferir_senha(atual, u["senha_hash"]):
        raise ValueError("A senha atual não confere.")
    redefinir_senha(usuario_id, nova)
    return criar_sessao(usuario_id)


def definir_usuario_ativo(usuario_id, ativo):
    """Desativar derruba as sessoes. Recusa deixar o sistema sem administrador ativo."""
    with closing(db.get_conn()) as conn, conn:
        if not ativo:
            outros = conn.execute(
                "SELECT COUNT(*) FROM usuarios WHERE admin = 1 AND ativo = 1 AND id <> ?", (usuario_id,)
            ).fetchone()[0]
            alvo = conn.execute("SELECT admin FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
            if alvo is not None and alvo["admin"] and outros == 0:
                raise ValueError("Não dá para desativar o último administrador.")
            _encerrar_sessoes(conn, usuario_id)
        conn.execute("UPDATE usuarios SET ativo = ? WHERE id = ?", (1 if ativo else 0, usuario_id))


def garantir_admin_inicial():
    """No Render: sem nenhum usuario, cria o administrador de ADMIN_LOGIN/ADMIN_SENHA.

    Com ADMIN_REDEFINIR=sim, cria esse login ou, se ja existir, troca a senha dele,
    torna administrador ativo e derruba as sessoes. Serve para recuperar o acesso;
    depois apague ADMIN_REDEFINIR, senao a senha volta a cada reinicio.
    Sem usuarios e sem as variaveis o app nao sobe, para nao ficar aberto.
    """
    redefinir = os.environ.get("ADMIN_REDEFINIR", "").strip().lower() in ("1", "sim", "true")
    if contar_usuarios() and not redefinir:
        return
    login, senha = normalizar_login(os.environ.get("ADMIN_LOGIN", "")), os.environ.get("ADMIN_SENHA", "")
    if not login or validar_senha(senha):
        raise RuntimeError(
            "Defina ADMIN_LOGIN e ADMIN_SENHA (8+ caracteres) para criar ou redefinir o administrador "
            f"(login com {len(login)} caracteres, senha com {len(senha)})."
        )
    with closing(db.get_conn()) as conn:
        existente = conn.execute("SELECT id FROM usuarios WHERE login = ?", (login,)).fetchone()
    if existente is None:
        criar_usuario(os.environ.get("ADMIN_NOME", "Administrador"), login, senha, admin=True)
        logger.warning("Administrador '%s' criado a partir das variaveis de ambiente", login)
        return
    redefinir_senha(existente["id"], senha)
    with closing(db.get_conn()) as conn, conn:
        conn.execute("UPDATE usuarios SET admin = 1, ativo = 1 WHERE id = ?", (existente["id"],))
    logger.warning("Senha do administrador '%s' redefinida por ADMIN_REDEFINIR. Apague essa variavel.", login)

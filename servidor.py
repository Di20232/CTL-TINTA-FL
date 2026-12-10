#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Partida no Render: serve as telas ja compiladas no build, sem compilar de novo.

`reflex run --env prod` refaz o build das telas a cada partida e passa dos 512 MB
do plano gratis (medido: ~740 MB). Aqui o build e feito uma vez, no buildCommand
(`reflex export --frontend-only`), e este arquivo so liga o servidor.

shortcut: usa duas variaveis internas do Reflex 0.9.10 (montar o build e pular a
compilacao); ao atualizar o Reflex, conferir se ainda existem.
"""

import logging
import os

import uvicorn
from reflex_base import constants

import db

db.conferir_banco_no_servidor()

# avisos do app (login, administrador) aparecem no log do Render
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s", force=True)
from reflex_base.environment import environment

environment.REFLEX_ENV_MODE.set(constants.Env.PROD)
environment.REFLEX_SKIP_COMPILE.set(True)
environment.REFLEX_MOUNT_FRONTEND_COMPILED_APP.set(True)

if __name__ == "__main__":
    uvicorn.run(
        "app_reflex.app_reflex:app",
        factory=True,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "8000")),
        workers=1,  # o estado do Reflex fica na memoria deste processo
        proxy_headers=True,
        forwarded_allow_ips="*",
    )

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Copia o banco SQLite local para um PostgreSQL vazio (uso unico, antes de publicar).

Uso (a URL fica so na variavel, nunca no comando):
    set DESTINO_DATABASE_URL=postgresql://...     (Windows)
    py levar_para_postgres.py [caminho/do/controle_suprimentos.db]

Mantem os ids, recusa se o destino ja tiver lancamentos e confere as contagens no fim.
Usuarios e sessoes nao sao copiados: o administrador e criado no Render.
"""

import os
import sqlite3
import sys
from contextlib import closing

import db

TABELAS = {
    "filiais": ["id", "nome", "ativo"],
    "departamentos": ["id", "nome", "ativo"],
    "itens": ["id", "nome", "tipo", "estoque_minimo", "ativo"],
    "entradas": ["id", "data", "item_id", "quantidade", "fornecedor", "valor_unitario",
                 "observacao", "estornado_em", "registrado_por"],
    "despachos": ["id", "data", "filial_id", "departamento_id", "item_id", "quantidade",
                  "numero_chamado", "recebido_por", "observacao", "estornado_em", "registrado_por"],
}


def levar(origem, destino_url):
    # migra o arquivo de origem para o formato atual (faz a copia .bak se precisar)
    db.DB_PATH, db.DATABASE_URL = origem, ""
    db.init_db()
    with closing(sqlite3.connect(origem)) as orig:
        linhas = {t: orig.execute(f"SELECT {', '.join(c)} FROM {t} ORDER BY id").fetchall()
                  for t, c in TABELAS.items()}

    db.DATABASE_URL = destino_url
    db.init_db()
    with closing(db.get_conn()) as dest, dest:
        ocupadas = [t for t in TABELAS if dest.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]]
        if ocupadas:
            raise SystemExit(f"Destino ja tem dados em {', '.join(ocupadas)}. Nada foi copiado.")
        for t, colunas in TABELAS.items():
            if linhas[t]:
                marcas = ", ".join("?" for _ in colunas)
                dest.executemany(f"INSERT INTO {t} ({', '.join(colunas)}) VALUES ({marcas})", linhas[t])
        db.ajustar_sequencias(dest)

    with closing(db.get_conn()) as dest:
        for t in TABELAS:
            n = dest.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            if n != len(linhas[t]):
                raise SystemExit(f"Contagem diferente em {t}: origem {len(linhas[t])}, destino {n}.")
            print(f"{t}: {n}")
    return {t: len(v) for t, v in linhas.items()}


if __name__ == "__main__":
    url = os.environ.get("DESTINO_DATABASE_URL", "").strip()
    if not url:
        raise SystemExit("Defina DESTINO_DATABASE_URL com a conexao do PostgreSQL de destino.")
    origem = sys.argv[1] if len(sys.argv) > 1 else db.DB_PATH
    if not os.path.exists(origem):
        raise SystemExit(f"Arquivo nao encontrado: {origem}")
    levar(origem, url)
    print("Copia concluida.")

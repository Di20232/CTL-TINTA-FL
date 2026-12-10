#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Helpers de conversao de Row sqlite3 -> dict simples."""


def _row_to_dict(row):
    """Converte um sqlite3.Row (ou dict) em dict simples."""
    if row is None:
        return {}
    if isinstance(row, dict):
        return dict(row)
    return {k: row[k] for k in row.keys()}


def _rows_to_dicts(rows):
    """Converte uma lista de sqlite3.Row em lista de dicts."""
    return [_row_to_dict(r) for r in rows]

def achar_por_nome(lista, texto):
    """Item de uma lista de dicts pelo nome digitado (sem diferenciar maiusculas)."""
    alvo = str(texto or "").strip().casefold()
    return next((x for x in lista if str(x["nome"]).casefold() == alvo), None)


def nivel(saldo, minimo):
    """Larguras (%) do medidor: saldo e marca do minimo."""
    topo = max(float(minimo or 0) * 3, float(saldo), 1)
    return max(float(saldo), 0) / topo * 100, float(minimo or 0) / topo * 100

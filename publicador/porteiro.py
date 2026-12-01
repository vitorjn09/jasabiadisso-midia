#!/usr/bin/env python3
"""Porteiro do Claude: só acorda o Claude quando há pedido no cronograma.

Antes, uma rotina do Claude acordava 3 vezes por dia só para olhar o
cronograma, e quase sempre não havia nada (gastava o limite do plano à toa).
Agora este script, que roda de graça no GitHub (workflow porteiro.yml),
faz essa olhada e o Claude só é chamado quando há trabalho.

Um item conta como pedido quando tem status "pedido" e data de hoje em diante
(fuso de São Paulo), o mesmo critério que a rotina do Claude usava.

Quando acordar:
  push      há pedido feito nos últimos JANELA_MIN minutos (pedido novo do painel)
  schedule  há pedido parado há mais de PARADO_H horas (rede de segurança)
  manual    há qualquer pedido

Imprime linhas KEY=valor para o GITHUB_OUTPUT:
  pendentes  quantos pedidos há
  acordar    1 se deve chamar o Claude, 0 se não
  ids        ids dos pedidos, separados por vírgula
"""

import datetime as dt
import json
import os
import sys
from pathlib import Path

# Brasília sem horário de verão desde 2019: UTC-3 fixo, sem depender da base de fusos.
TZ = dt.timezone(dt.timedelta(hours=-3))
JANELA_MIN = int(os.environ.get("JANELA_MIN", "30"))
PARADO_H = float(os.environ.get("PARADO_H", "2"))
ARQUIVO = Path(__file__).resolve().parent.parent / "cronograma" / "cronograma.json"


def ler_quando(texto):
    try:
        quando = dt.datetime.fromisoformat(str(texto).replace("Z", "+00:00"))
    except ValueError:
        return None
    return quando if quando.tzinfo else quando.replace(tzinfo=dt.timezone.utc)


def decidir(itens, evento, agora):
    hoje = agora.astimezone(TZ).date().isoformat()
    pendentes = [i for i in itens if i.get("status") == "pedido" and str(i.get("data", "")) >= hoje]

    def idade(i):
        quando = ler_quando(i.get("pedido", ""))
        return (agora - quando) if quando else None

    if evento == "push":
        acordar = any(idade(i) is not None and idade(i) <= dt.timedelta(minutes=JANELA_MIN) for i in pendentes)
    elif evento == "schedule":
        # Pedido sem data de pedido também conta: ninguém sabe há quanto tempo está parado.
        acordar = any(idade(i) is None or idade(i) >= dt.timedelta(hours=PARADO_H) for i in pendentes)
    else:
        acordar = bool(pendentes)
    return pendentes, acordar


def main():
    evento = os.environ.get("EVENTO") or (sys.argv[1] if len(sys.argv) > 1 else "manual")
    if evento == "workflow_dispatch":
        evento = "manual"
    dados = json.loads(ARQUIVO.read_text(encoding="utf-8"))
    itens = dados.get("itens", []) if isinstance(dados, dict) else dados
    pendentes, acordar = decidir(itens, evento, dt.datetime.now(dt.timezone.utc))
    print(f"pendentes={len(pendentes)}")
    print(f"acordar={1 if acordar else 0}")
    print(f"ids={','.join(str(i.get('id', '')) for i in pendentes)}")


if __name__ == "__main__":
    main()

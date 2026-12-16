#!/usr/bin/env python3
"""Gera, em lote, os teoremas Lean das cotas INFERIORES do ledger que são exatamente a cota de esfera.

Em muitas células a melhor cota inferior publicada é a própria cota de esfera
⌈q^n / V_q(n,R)⌉ (códigos perfeitos como K2(23,3) e K3(11,2), e as células triviais de valor 1 ou 2).
O teorema genérico `CoveringEsfera.esfera_le_K` (CoveringLean/EsferaK.lean) prova essa cota para
qualquer célula; aqui só se instancia, uma linha por célula:

    theorem K3_11_2_ge_729 : 729 ≤ K 3 11 2 := le_K_of_esfera (by decide)

O `decide` faz o kernel recalcular V e o teto; nada é copiado do ledger para dentro da prova (o valor
M vem do ledger, mas um M errado não fecha).

Saídas (regeneradas por inteiro; não edite à mão):
* CoveringLean/Inferiores/Esfera.lean: um `CoveringInferiores.K<q>_<n>_<R>_ge_<M> : M ≤ K q n R`
  por célula, no alvo padrão do `lake build`;
* ledger/formal_lb.json: o que o ledger/build.py lê para marcar a cota inferior FORMALIZED.

    python3 tools/certificar/inferiores.py            # gera
    python3 tools/certificar/inferiores.py --resumo   # só conta, sem escrever
"""
from __future__ import annotations

import argparse
import hashlib
import json
from math import comb
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
CELLS = RAIZ / "ledger" / "cells.json"
SAIDA_LEAN = RAIZ / "CoveringLean" / "Inferiores" / "Esfera.lean"
SAIDA_JSON = RAIZ / "ledger" / "formal_lb.json"
ARQUIVO = "CoveringLean/Inferiores/Esfera.lean"
NS = "CoveringInferiores"


def volume(q: int, n: int, R: int) -> int:
    return sum(comb(n, i) * (q - 1) ** i for i in range(min(R, n) + 1))


def esfera(q: int, n: int, R: int) -> int:
    """⌈q^n / V_q(n,R)⌉, em inteiros exatos (a mesma conta que `esfera_le_K` faz no kernel)."""
    v = volume(q, n, R)
    return (q ** n + v - 1) // v


def selecionar(cells: list[dict]) -> list[dict]:
    """Células cuja melhor cota inferior publicada é exatamente a cota de esfera."""
    out = []
    for c in cells:
        lb = c["published"]["lb"]
        if lb is not None and lb["value"] == esfera(c["q"], c["n"], c["R"]):
            out.append(c)
    return out


def nome(q: int, n: int, R: int, M: int) -> str:
    return f"K{q}_{n}_{R}_ge_{M}"


def gerar(cells: list[dict], escrever: bool = True) -> dict:
    sel = sorted(selecionar(cells), key=lambda c: (c["q"], c["n"], c["R"]))
    linhas = [
        "import CoveringLean.EsferaK",
        "",
        "/-!",
        "# Cotas inferiores do ledger que são a cota de esfera (GERADO)",
        "",
        "Gerado por `tools/certificar/inferiores.py` a partir de `ledger/cells.json`; não edite à mão.",
        "Cada `K<q>_<n>_<R>_ge_<M>` é a melhor cota inferior publicada da célula, que aqui coincide com",
        "`⌈q^n / V_q(n,R)⌉`; a prova é `CoveringEsfera.esfera_le_K` com a conta feita pelo kernel.",
        "-/",
        "",
        f"namespace {NS}",
        "open CoveringUB CoveringEsfera",
        "",
    ]
    formal = {}
    for c in sel:
        q, n, R = c["q"], c["n"], c["R"]
        M = esfera(q, n, R)
        t = nome(q, n, R, M)
        linhas.append(f"theorem {t} : {M} ≤ K {q} {n} {R} := le_K_of_esfera (by decide)")
        formal[f"{q},{n},{R}"] = {"M": M, "arquivo": ARQUIVO, "construcao": "cota de esfera",
                                   "declaration": f"{NS}.{t}", "lib": "CoveringLean"}
    linhas += ["", f"end {NS}", ""]
    # Amostra de axiomas: o perfeito ternário, o Golay binário e o maior q^n do lote.
    for k in ("3,11,2", "2,23,3", "2,31,1"):
        if k in formal:
            linhas.append(f"#print axioms {formal[k]['declaration']}")
    texto = "\n".join(linhas).rstrip("\n") + "\n"
    sha = hashlib.sha256(texto.encode()).hexdigest()
    for e in formal.values():
        e["sha256_arquivo"] = sha
    if escrever:
        SAIDA_LEAN.parent.mkdir(parents=True, exist_ok=True)
        SAIDA_LEAN.write_text(texto)
        doc = {"descricao": "GERADO por tools/certificar/inferiores.py: células cuja melhor cota inferior "
                            "publicada é a cota de esfera, com teorema em CoveringLean/Inferiores/Esfera.lean "
                            "(alvo padrão do lake build). Não edite à mão.",
               "cells": formal}
        SAIDA_JSON.write_text(json.dumps(doc, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    return {"certificadas": len(formal), "nao_triviais": sum(1 for e in formal.values() if e["M"] > 2),
            "texto": texto, "formal": formal}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--resumo", action="store_true", help="só conta, sem escrever")
    a = ap.parse_args(argv)
    cells = json.loads(CELLS.read_text(encoding="utf-8"))["cells"]
    r = gerar(cells, escrever=not a.resumo)
    print(json.dumps({k: r[k] for k in ("certificadas", "nao_triviais")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

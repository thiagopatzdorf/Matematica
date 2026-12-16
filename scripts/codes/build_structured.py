#!/usr/bin/env python3
"""Regenera data/structured/*.json a partir de data/codes/*.txt (structure.py + proveniência abaixo).

Uso (da raiz do repo):  python3 scripts/codes/build_structured.py [--check]
--check não grava nada: falha se algum JSON versionado diferir do que seria gerado agora.

A proveniência fica aqui, num lugar só, porque ela não está no .txt: o que não foi registrado na
época fica como null e a nota diz isso (não se inventa origem).
"""
from __future__ import annotations

import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import codefmt as cf  # noqa: E402
import structure as st  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_UNKNOWN = {
    "generator": None,
    "commit": None,
    "seed": None,
    "command": None,
    "date": None,
    "agent": None,
    "repo_commit": "562fa42",
    "notes": "busca anterior à v0.3; o gerador não foi registrado. repo_commit é onde o .txt entrou no repo.",
}

PROVENANCE = {
    # dims=[3]: o JSON commitado (e o certificado Lean gerado dele) guarda o remendo como 105 palavras
    # soltas; sem isto o structure.py detecta as 15 órbitas de 7 como cosets de [9,1]_7 e o --check
    # acusa DIFERE no 1134.
    "q7_n9_R4_M1134": {
        "generator": "ILP com simetria imposta (invariância por translação pela reta 10 de C0), HiGHS, "
                     "candidates/k7_9_4_1134/ilp_sym.py 18 line 10 600",
        "commit": None,
        "seed": None,
        "command": "python3 ilp_sym.py 18 line 10 600",
        "date": "2026-10-03",
        "agent": "James.V1",
        "repo_commit": None,
        "notes": "mesma base do 1137 (H=[I6|A], A=666 065 652 643 621 615, síndromes 0, 7708, 4191) + 105 palavras "
                 "(15 órbitas de 7). Verificado por 3 verificadores independentes (candidates/k7_9_4_1134).",
        "dims": [3],
    },
    "q7_n6_R4_M14": {
        "generator": "tools/exatos/fibras/rodar.py (perfis de fibras + CaDiCaL 3.0.1 c607304): instância 0 da "
                     "ordem max de K_7(6,4) M=14, perfil 2222222^6, SAT em 18,6 s",
        "commit": "c75be90",
        "seed": None,
        "command": "python3 tools/exatos/fibras/rodar.py --q 7 --n 6 --M 14 --ordem max --dificeis-primeiro "
                   "--fatia 0/3 --prova --descartar --dir out/k764_14",
        "date": "2026-10-04",
        "agent": "James.V1",
        "repo_commit": None,
        "notes": "decodificado do modelo SAT e conferido pelo cobre() do rodar.py, por força bruta à parte e por "
                 "tools/verify/verify.c (0 de 117 649 pontos descobertos). Ver docs/exatos/FIBRAS_GERAL.md.",
    },
    "q7_n5_R3_M17": {
        "generator": "tools/exatos/busca_local/sa.c (recozimento simulado, custo = pontos descobertos, lance = "
                     "trocar um símbolo); gcc -O3, seed 12, T0 1.5; saída ordenada com sort",
        "commit": None,
        "seed": 12,
        "command": "cc -O3 -o sa tools/exatos/busca_local/sa.c -lm && ./sa 17 12 1.5 | sort",
        "date": "2026-10-06",
        "agent": "James.V1",
        "repo_commit": None,
        "notes": "fecha a superior de K_7(5,3) = 17 (antes só anunciada nas tabelas do Kéri / Rivas Soriano). "
                 "Perfil de fibras 3332222 nas 5 coordenadas (o equilibrado; o CaDiCaL via sonda.py ficou "
                 "INDEFINIDO em 600 s nesse perfil). Conferido por tools/verify/verify.c (0 de 16 807 pontos "
                 "descobertos) e por força bruta em Python (tests/test_fibras.py).",
    },
    "q4_n7_R4_M10": {
        "generator": "tools/busca_direta/tabu.c (busca tabu direta), gcc -O3; lista de docs/alvos/k474/q4_n7_R4_M10.txt "
                     "(PR #112) ordenada com sort",
        "commit": "ebf5522",
        "seed": 1,
        "command": "./tabu 4 7 4 14 120 1 prefixo",
        "date": "2026-10-07",
        "agent": "James.V1",
        "repo_commit": None,
        "notes": "cota superior de K_4(7,4) = 10 (antes só anunciada nas tabelas do Kéri / Rivas Soriano). Conferido "
                 "por tools/verify/verify.c (0 de 16 384 pontos descobertos) e por scripts/loop/verify_cover.py.",
    },
    "q7_n9_R4_M1351": {
        "generator": "lincov (Mapika/coldcase) para os 3 cosets de [9,3]_7; remendo de 322 palavras sem registro",
        "commit": "56a8cce",
        "seed": None,
        "command": None,
        "date": "2026-10-01",
        "agent": "James.V1",
        "repo_commit": "562fa42",
        "notes": "structure.py mostrou que as 322 palavras do remendo são 46 cosets de uma reta (subcódigo [9,1]_7).",
    },
    "q7_n9_R4_M1285": {
        "generator": "scripts/search/gen.py (3 cosets de [9,3]_7 H=[I6|A] + cosets de subcódigo + palavras soltas)",
        "commit": None,
        "seed": None,
        "command": "python3 scripts/search/gen.py data/search/p1285.json data/codes/q7_n9_R4_M1285.txt",
        "date": "2026-10-02",
        "agent": "James.V1",
        "repo_commit": None,
        "notes": "regenerado byte a byte (sha256 do arquivo 89cbd6b2...) a partir de p1285.json, copiado da VM "
                 "lean-build2 (~/h/s2/b). Estrutura registrada com --dims 3,1 para bater com o gerador.",
        "dims": [3, 1],
    },
    "q7_n9_R4_M1141": {
        "generator": "kit de busca do agente E (scripts/search na branch feat/kit-de-busca): enumeração exata das "
                     "6362 classes de [9,3]_7 + otimizador de remendo",
        "commit": None,
        "seed": None,
        "command": None,
        "date": "2026-10-02",
        "agent": "James.V1",
        "repo_commit": None,
        "notes": "base H=[I6|A], A=666 065 652 643 621 615, síndromes 0, 7708, 4191 (6 órfãs, 2058 pontos) + 112 "
                 "palavras; achado na VM lean-build2 (~/h/s2/e). Provado no Lean por Syn.K7_9_4_le_1141_syn.",
    },
    "q7_n9_R4_M1137": {
        "generator": "kit de busca do agente E (feat/kit-de-busca be52cc2): mesma base de 6 órfãs do 1141 + "
                     "patch_opt (recozimento, partida do zero) e patch_lns (LNS com ILP exato no HiGHS)",
        "commit": "be52cc2",
        "seed": None,
        "command": None,
        "date": "2026-10-02",
        "agent": "James.V1",
        "repo_commit": None,
        "notes": "base H=[I6|A], A=666 065 652 643 621 615, síndromes 0, 7708, 4191 + 108 palavras "
                 "(parâmetros em data/search/p1137.json). Ótimo local exato de remove-2/insere-1. "
                 "Verificado por tools/verify/verify.c e pelo verify.py do kit.",
    },
    "q7_n8_R3_M1887": {
        "generator": "maestro (VM lean-build2, ~/h/s2/maestro): mesmos 5 cosets de [8,3]_7 do 1893 + 172 palavras",
        "commit": None,
        "seed": None,
        "command": None,
        "date": "2026-10-02",
        "agent": "James.V1",
        "repo_commit": None,
        "notes": "o .txt daqui está na ordem canônica; o arquivo da VM (sha256 557cf336...) tem outra ordem "
                 "e o mesmo sha256 canônico.",
    },
    "q7_n10_R4_M5616": {
        "generator": "scripts/attack (feat/ataque-celulas-2011): hsearch -> base_search eval t=2 em [10,4]_7 -> "
                     "lift para [10,3]_7 -> coset_sa t=16 -> patch_opt (lift por x_6)",
        "commit": None,
        "seed": None,
        "command": None,
        "date": "2026-10-03",
        "agent": "James.V1",
        "repo_commit": None,
        "notes": "16 classes laterais de um [10,3]_7 (3 síndromes órfãs, 1029 pontos) + 128 palavras. Detalhes e "
                 "síndromes em data/attack/q7_n10_R4_M5616.json. Verificado por scripts/attack/verify_bfs e "
                 "tools/verify/verify.c. Não conferido no Lean.",
        "dims": [3],
    },
    "q7_n10_R4_M5607": {
        "generator": "tools/patch_setcover (feat/patch-setcover): a mesma base de 16 classes do q7_n10_R4_M5616; "
                     "remendo refeito como set cover unicusto (patch_inst T=7 + rwls -G, gulosos aleatorizados)",
        "commit": None,
        "seed": 12,
        "command": "patch_inst 7 10 4 base.txt 7 k7104_T7.bin && rwls k7104_T7.bin -G 100000 -t 2400 -s 12 -k 94 -c 1",
        "date": "2026-10-04",
        "agent": "James.V1",
        "repo_commit": None,
        "notes": "16 classes laterais de um [10,3]_7 (3 síndromes órfãs, 1029 pontos) + 119 palavras. Detalhes em "
                 "data/attack/q7_n10_R4_M5607.json e docs/attack/SETCOVER_2026-10-04.md. Verificado por "
                 "tools/verify/verify.c e scripts/attack/verify_bfs. Não conferido no Lean.",
        "dims": [3],
    },
    "q5_n11_R4_M2875": {
        "generator": "scripts/attack (feat/ataque-celulas-2011): hsearch -> coset_sa t=4 em [11,4]_5 -> lift para "
                     "[11,3]_5 -> coset_sa t=22 -> coset_wsa (w=21)",
        "commit": None,
        "seed": None,
        "command": None,
        "date": "2026-10-03",
        "agent": "James.V1",
        "repo_commit": None,
        "notes": "23 classes laterais de um [11,3]_5, sem remendo. Detalhes em data/attack/q5_n11_R4_M2875.json. "
                 "Verificado por scripts/attack/verify_bfs e tools/verify/verify.c.",
        "dims": [3],
    },
    "q5_n10_R5_M162": {
        "generator": "scripts/attack (feat/ataque-celulas-2011): hsearch t=1 em [10,3]_5 (8 síndromes órfãs) -> "
                     "patch_opt",
        "commit": None,
        "seed": 12,
        "command": "patch_opt base.json --L 0 --W 38 --tauw 30 --secs 1800 --seed 12 --T0 1.5 --T1 0.3",
        "date": "2026-10-03",
        "agent": "James.V1",
        "repo_commit": None,
        "notes": "o próprio [10,3]_5 + 37 palavras (cota do LP para o remendo nesta base: 22). Detalhes em "
                 "data/attack/q5_n10_R5_M162.json.",
        "dims": [3],
    },
}


def _literatura() -> dict:
    """Proveniência dos códigos reconstruídos de artigos (tools/literatura/codigos_papers.py, registros
    P-lit-*) e dos enviados por pessoas de fora (P-ext-*): vem de ledger/provenance.json, para não haver
    duas cópias da mesma informação."""
    with open(os.path.join(ROOT, "ledger", "provenance.json"), encoding="utf-8") as f:
        reg = json.load(f)["registros"]
    out = {}
    for pid, r in reg.items():
        if pid.startswith(("P-lit-", "P-ext-")):
            out[os.path.basename(r["codigo"])[:-4]] = {
                "generator": r["gerador"], "commit": r["commit"], "seed": r["seed"], "command": r["comando"],
                "date": r["data"], "agent": r["agente"], "repo_commit": None, "notes": r["lacuna"]}
    return out


PROVENANCE.update(_literatura())

# Estrutura declarada: o structure.py é quadrático no número de palavras (o K7(9,2) <= 77518 não termina)
# e só acha subgrupos de Z_q^n, não a construção do autor. Para estes códigos o JSON sai da estrutura
# dada aqui (copiada da issue de origem); o que os blocos não cobrem vira patch_words, e check_doc confere
# que a expansão reproduz o .txt. {} = só a lista (a soma de F_9 não existe no formato: só Zq e xor).
_XOR_2560 = {"generators": ["00112300", "00443700", "01013200", "02202200",
                            "04263500", "10011111", "20022222", "40260244"],
             "reps": ["00010000", "00011100", "00032257", "00045572", "00067725",
                      "00216457", "00225700", "00234600", "00243125", "00261372"]}
# K7(9,2) <= 77518 (issue #133): C = {x : Hx em D}, H = [I6 | A].
_H_77518 = ["100000622", "010000012", "001000623", "000100532", "000010322", "000001002"]
_D_77518 = (
    "000000 001440 002110 004220 012301 013041 014411 016465 016521 021122 024602 025153 "
    "025342 026012 030643 031313 033423 036203 041504 042244 043236 043614 045024 050325 "
    "053105 054545 055215 060516 062626 065406 066146 102622 103362 104032 104412 106142 "
    "111443 111503 114223 115663 116333 120264 121634 123044 126524 131125 132565 133235 "
    "135345 140646 143426 144166 145536 146016 150130 152240 155020 156460 160321 161061 "
    "162431 164541 201064 201124 204544 205214 206654 210515 211255 213365 215025 216145 "
    "221446 222116 222306 223556 225666 230260 233040 234410 235150 240451 242561 245341 "
    "246011 250642 251312 252052 254162 262243 263613 264353 266463 300136 301506 303616 "
    "305621 306466 311060 312430 313100 314350 315210 320511 323361 324031 325401 330002 "
    "332112 335662 336332 340263 341444 341633 342303 344413 352564 353234 354604 356014 "
    "361315 362454 363326 364165 365346 365535 366205 401311 402051 402241 403421 405531 "
    "410132 413612 414352 415022 420323 422433 423043 425213 426653 430514 431254 432624 "
    "434034 442115 443555 444225 444605 446335 451636 454416 455156 456526 460450 461120 "
    "463230 466010 500453 503233 504603 505343 506314 510644 512054 515534 516204 520135 "
    "521505 522245 524222 524355 531262 532436 533106 534546 535513 536523 536656 541250 "
    "542560 544030 545400 546140 550001 551441 553551 556331 561632 562302 563042 565152 "
    "600265 602305 603542 605155 606525 610456 611126 612111 612566 614606 621630 622050 "
    "623420 624160 626200 631501 634351 635021 636461 640322 641062 643102 646652 651253 "
    "652623 653363 653615 654131 655403 656645 660004 663554 664224 665664 "
).split()
ESTRUTURA_DECLARADA = {
    "q9_n9_R4_M4374": {},
    "q9_n8_R3_M4689": {},
    "q8_n8_R3_M2560": {"group": "xor", "subcode_cosets": [_XOR_2560]},
    # o mesmo código com o dígito 0 acrescentado (K(n+1,R+1) <= K(n,R))
    "q8_n9_R4_M2560": {"group": "xor", "subcode_cosets": [{k: [w + "0" for w in v] for k, v in _XOR_2560.items()}]},
    "q7_n9_R2_M77518": {"parity_check": _H_77518, "coset_syndromes": _D_77518},
}


def declarada(words: list[str], q: int, n: int, R: int, M: int, prov: dict, decl: dict) -> dict:
    """JSON covering-code/v1 a partir de uma estrutura declarada, sem o structure.py."""
    doc: dict = {"format": cf.FORMAT, "q": q, "n": n, "R": R, "M": M,
                 "digit_convention": "word text s[0]..s[n-1]; integer w = sum_k s[k]*q^k; digit k = (w // q^k) % q"}
    group = decl.get("group", "Zq")
    if group != "Zq":
        doc["group"] = group
    blocos: set = set()
    if "parity_check" in decl:
        # Núcleo de H = [I | A] (identidade nas primeiras colunas): uma linha da base por coluna livre.
        H = [cf.parse_word(h, q, n) for h in decl["parity_check"]]
        base = [tuple(1 if c == f else (-H[c][f]) % q if c < len(H) else 0 for c in range(n))
                for f in range(len(H), n)]
        G, P = cf.rref_right(base, q, n)
        H2, N = cf.parity_from_generator(G, P, q, n)
        if [cf.word_str(h) for h in H2] != decl["parity_check"]:
            raise cf.FormatError("parity_check declarada não está na forma [I | A] que o formato gera")
        doc["linear_base"] = {"k": len(G), "generator": [cf.word_str(g) for g in G], "info_columns": P,
                              "parity_check": decl["parity_check"], "check_columns": N,
                              "coset_syndromes": sorted(decl["coset_syndromes"])}
        nucleo = cf.span(G, q, n)
        for s in decl["coset_syndromes"]:
            r = [0] * n
            for i, c in enumerate(N):
                r[c] = int(s[i])
            blocos |= {cf.word_str(cf.add(r, x, q)) for x in nucleo}
    doc["subcode_cosets"] = decl.get("subcode_cosets", [])
    for blk in doc["subcode_cosets"]:
        sub = cf.span([cf.parse_word(g, q, n) for g in blk["generators"]], q, n, group)
        for r in blk["reps"]:
            blocos |= {cf.word_str(cf.add(cf.parse_word(r, q, n), x, q, group)) for x in sub}
    doc["patch_words"] = sorted(set(words) - blocos)
    doc["provenance"] = prov
    doc["canonical_sha256"] = cf.canonical_sha256(words)
    if set(cf.check_doc(doc)) != set(words):  # check_doc já acusa bloco sobreposto, M errado e sha256
        raise cf.FormatError("a estrutura declarada não reproduz o .txt")
    return doc


def build(txt: str) -> tuple[str, str]:
    q, n, R, M = cf.parse_cell_name(txt)
    name = os.path.basename(txt)[:-4]
    prov = dict(PROVENANCE.get(name, _UNKNOWN))
    dims = prov.pop("dims", None)
    words = cf.read_txt(txt, q, n)
    if name in ESTRUTURA_DECLARADA:
        doc = declarada(words, q, n, R, M, prov, ESTRUTURA_DECLARADA[name])
    else:
        doc = st.structure(words, q, n, R, M, prov, dims)
    out = os.path.join(ROOT, "data", "structured", name + ".json")
    return out, cf.dump(doc)


def main(argv=None) -> int:
    check = "--check" in (argv if argv is not None else sys.argv[1:])
    bad = 0
    for txt in sorted(glob.glob(os.path.join(ROOT, "data", "codes", "*.txt"))):
        out, text = build(txt)
        if check:
            cur = None
            if os.path.exists(out):
                with open(out) as f:
                    cur = f.read()
            if cur != text:
                print(f"DIFERE: {out}", file=sys.stderr)
                bad += 1
        else:
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(out, "w") as f:
                f.write(text)
        print(f"{os.path.basename(out)}: {st.summary(json.loads(text))}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

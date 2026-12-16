"""Cotas inferiores do ledger que são a cota de esfera, certificadas em lote (tools/certificar/inferiores.py)."""
import json
import re
import sys

import build
from conftest import RAIZ

sys.path.insert(0, str(RAIZ / "tools" / "certificar"))
import inferiores  # noqa: E402

CELLS = build.carregar(RAIZ / "ledger" / "cells.json")["cells"]
POR_ID = {c["id"]: c for c in CELLS}
FORMAL_LB = json.loads((RAIZ / "ledger" / "formal_lb.json").read_text())["cells"]
FORMAIS = ("FORMALIZED", "INDEPENDENTLY_REPRODUCED")


def test_lean_e_formal_lb_commitados_sao_o_que_o_gerador_produz_hoje():
    r = inferiores.gerar(CELLS, escrever=False)
    assert r["formal"] == FORMAL_LB
    assert (RAIZ / inferiores.ARQUIVO).read_text() == r["texto"], "rode tools/certificar/inferiores.py"


def test_toda_celula_cuja_inferior_publicada_e_a_esfera_vira_formalized_no_ledger():
    sel = inferiores.selecionar(CELLS)
    assert len(sel) >= 244
    for c in sel:
        lb = c["certification"]["lb"]
        assert lb["state"] in FORMAIS, c["id"]
        assert lb["value"] == c["sphere_bound"] == c["published"]["lb"]["value"], c["id"]


def test_contagem_de_inferiores_e_de_exatas_no_kernel_nao_volta_a_2():
    lb_formais = sum(1 for c in CELLS if c["certification"]["lb"] and c["certification"]["lb"]["state"] in FORMAIS)
    exatas = sum(1 for c in CELLS if c["certification"]["exact"]
                 and c["certification"]["lb"]["state"] in FORMAIS and c["certification"]["ub"]["state"] in FORMAIS)
    assert lb_formais >= 246
    assert exatas >= 243


def test_codigos_perfeitos_ficam_exatos_no_kernel_com_o_valor_da_esfera():
    # Valores recalculados à mão: 3^11/(1+22+220) = 729 (Golay ternário), 2^23/2048 = 4096 (Golay binário).
    for cid, M in (("K3(11,2)", 729), ("K2(23,3)", 4096), ("K2(7,1)", 16), ("K2(31,1)", 2 ** 26)):
        c = POR_ID[cid]
        assert inferiores.esfera(c["q"], c["n"], c["R"]) == M
        assert c["certification"]["lb"]["value"] == M and c["certification"]["exact"], cid
        assert c["certification"]["lb"]["provenance"]["lean"]["declaration"].endswith(f"_ge_{M}"), cid


def test_teorema_gerado_tem_o_enunciado_da_cota_e_nenhum_atalho():
    texto = (RAIZ / inferiores.ARQUIVO).read_text()
    assert "theorem K3_11_2_ge_729 : 729 ≤ K 3 11 2 := le_K_of_esfera (by decide)" in texto
    for proibido in ("sorry", "native_decide", "axiom "):
        assert proibido not in texto
    nucleo = re.sub(r"/-.*?-/", "", (RAIZ / "CoveringLean" / "EsferaK.lean").read_text(), flags=re.S)
    assert "sorry" not in nucleo and "native_decide" not in nucleo and "\naxiom " not in nucleo
    assert "import CoveringLean.Inferiores.Esfera" in (RAIZ / "CoveringLean.lean").read_text(), "fora do alvo padrão"


def test_inferior_formal_que_nao_bate_com_a_publicada_nao_sobe_o_estado():
    c = json.loads(json.dumps(POR_ID["K3(11,2)"]))
    errado = dict(FORMAL_LB["3,11,2"], M=728)
    assert build.certificar_lb(c, None, errado)["state"] == "CLAIMED"
    assert build.certificar_lb(c, None, FORMAL_LB["3,11,2"])["state"] == "FORMALIZED"

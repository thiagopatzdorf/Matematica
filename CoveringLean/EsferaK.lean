import Mathlib
import CoveringLean.Chain
import CoveringLean.Regras

/-!
# Cota de esfera como cota inferior de `K q n R`

`Chain.sphere_covering_formula` dá `q^n ≤ |C| · V` para todo código `C` que cobre; `Regras.K` é o
ínfimo dos tamanhos. Aqui os dois se juntam num teorema só, para qualquer célula:

    esfera_le_K : ⌈q^n / V_q(n,R)⌉ ≤ K q n R

O volume entra como `Vr`, recursão no raio com o binomial pelo fatorial descendente
(`n.descFactorial i / i!`), provado igual ao `CoveringA3.V` (`Vr_eq`). Motivo: o kernel avalia
`Nat.choose` pela recursão de Pascal, exponencial em `n` (`choose 31 15` passaria de 10^8 passos);
com `Vr` a conta de cada célula é linear no raio e as instâncias geradas em
`CoveringLean/Inferiores/Esfera.lean` (tools/certificar/inferiores.py) fecham com `decide`.

Sem `sorry`, sem `native_decide`, sem axioma novo (`#print axioms` no fim).
-/

namespace CoveringEsfera

open CoveringUB

/-- Volume da bola de Hamming por recursão no raio: `∑_{i ≤ R} C(n,i) (q-1)^i`, com
`C(n,i) = n.descFactorial i / i!`. -/
def Vr (q n : ℕ) : ℕ → ℕ
  | 0 => 1
  | R + 1 => Vr q n R + n.descFactorial (R + 1) / (R + 1).factorial * (q - 1) ^ (R + 1)

theorem Vr_eq (q n R : ℕ) : Vr q n R = CoveringA3.V q n R := by
  induction R with
  | zero => simp [Vr, CoveringA3.V]
  | succ R ih =>
    rw [Vr, ih, CoveringA3.V, CoveringA3.V, Finset.sum_range_succ _ (R + 1),
      Nat.choose_eq_descFactorial_div_factorial]

theorem Vr_pos (q n R : ℕ) : 0 < Vr q n R := by
  induction R with
  | zero => simp [Vr]
  | succ R ih => exact Nat.lt_of_lt_of_le ih (by rw [Vr]; exact Nat.le_add_right _ _)

/-- **Cota de esfera no número de cobertura**, para qualquer `q ≥ 1`, `n`, `R`:
`⌈q^n / V_q(n,R)⌉ ≤ K_q(n,R)`. -/
theorem esfera_le_K (q n R : ℕ) [NeZero q] :
    (q ^ n + Vr q n R - 1) / Vr q n R ≤ K q n R := by
  obtain ⟨C, hc, hC⟩ := UB.K_spec q n R
  have h := CoveringChain.sphere_covering_formula hC
  rw [← Vr_eq] at h
  exact (CoveringA3.lb_of_sphere q n _ _ (Vr_pos q n R) h).trans hc

/-- Forma das instâncias geradas: basta a conta `m ≤ ⌈q^n / V⌉`, conferida pelo kernel. -/
theorem le_K_of_esfera {q n R m : ℕ} [NeZero q] (h : m ≤ (q ^ n + Vr q n R - 1) / Vr q n R) :
    m ≤ K q n R :=
  h.trans (esfera_le_K q n R)

end CoveringEsfera

#print axioms CoveringEsfera.esfera_le_K

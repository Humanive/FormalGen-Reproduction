import Mathlib
import Static
noncomputable section
namespace LeanStaticComposition
set_option maxHeartbeats 4000000
set_option linter.unusedVariables false
set_option linter.unusedTactic false
set_option linter.unreachableTactic false
set_option linter.unnecessarySeqFocus false
@[ext] structure O0 where
  c0 : ℝ
  c1 : ℝ
  c2 : ℝ
@[ext] structure O1 where
  c0 : ℝ
  c1 : ℝ
  c2 : ℝ
  c3 : ℝ
@[ext] structure O2 where
  c0 : ℝ
  c1 : ℝ
  c2 : ℝ
  c3 : ℝ
  c4 : ℝ
  c5 : ℝ
@[ext] structure O3 where
  c0 : ℝ
  c1 : ℝ
  c2 : ℝ
  c3 : ℝ
  c4 : ℝ
  c5 : ℝ
  c6 : ℝ
  c7 : ℝ
  c8 : ℝ
  c9 : ℝ
  c10 : ℝ
  c11 : ℝ
@[ext] structure O4 where
  c0 : ℝ
  c1 : ℝ
  c2 : ℝ
  c3 : ℝ
  c4 : ℝ
  c5 : ℝ
  c6 : ℝ
  c7 : ℝ
  c8 : ℝ
def ValidParameters (p : O0) : Prop := ((2 : ℝ) ≠ (0 : ℝ)) ∧ (p.c0 ≥ (0 : ℝ)) ∧ (p.c1 ≥ (0 : ℝ)) ∧ (p.c1 ≤ (0.5 : ℝ)) ∧ (p.c2 ≥ (3 : ℝ)) ∧ (p.c2 ≤ (3 : ℝ)) ∧ (p.c0 > (0 : ℝ)) ∧ (p.c1 > (0 : ℝ)) ∧ (p.c1 < ((1 : ℝ) / (2 : ℝ))) ∧ (p.c2 = (3 : ℝ))
def ValidO1 (p : O0) (x : O1) : Prop := (x.c0 ≥ (0 : ℝ)) ∧ (x.c1 ≥ (0 : ℝ)) ∧ (x.c2 ≥ (0 : ℝ)) ∧ (x.c3 ≥ (0 : ℝ)) ∧ (x.c0 > (0 : ℝ)) ∧ (x.c1 > x.c0) ∧ (x.c2 > (0 : ℝ)) ∧ (x.c3 > (0 : ℝ))
def ValidO2 (p : O0) (x : O2) : Prop := (x.c0 ≥ (0 : ℝ)) ∧ (x.c1 ≥ (0 : ℝ)) ∧ (x.c2 ≥ (0 : ℝ)) ∧ (x.c3 ≥ (0 : ℝ)) ∧ (x.c4 ≥ (0 : ℝ)) ∧ (x.c5 ≥ (0 : ℝ)) ∧ (x.c0 > (0 : ℝ)) ∧ (x.c1 > x.c0) ∧ (x.c2 > (0 : ℝ)) ∧ (x.c3 > (0 : ℝ)) ∧ (x.c4 > (0 : ℝ)) ∧ (x.c5 > (0 : ℝ))
def ValidO3 (p : O0) (x : O3) : Prop := (x.c0 ≥ (0 : ℝ)) ∧ (x.c1 ≥ (0 : ℝ)) ∧ (x.c2 ≥ (0 : ℝ)) ∧ (x.c3 ≥ (0 : ℝ)) ∧ (x.c4 ≥ (0 : ℝ)) ∧ (x.c5 ≥ (0 : ℝ)) ∧ (x.c6 ≥ (0 : ℝ)) ∧ (x.c7 ≥ (0 : ℝ)) ∧ (x.c8 ≥ (0 : ℝ)) ∧ (x.c9 ≥ (0 : ℝ)) ∧ (x.c10 ≥ (0 : ℝ)) ∧ (x.c11 ≥ (0 : ℝ)) ∧ (x.c0 > (0 : ℝ)) ∧ (x.c1 > x.c0) ∧ (x.c2 > (0 : ℝ)) ∧ (x.c3 > (0 : ℝ)) ∧ (x.c4 > (0 : ℝ)) ∧ (x.c5 > (0 : ℝ)) ∧ (x.c6 > (0 : ℝ)) ∧ (x.c7 > (0 : ℝ)) ∧ (x.c8 > (0 : ℝ)) ∧ (x.c9 > (0 : ℝ)) ∧ (x.c10 > (0 : ℝ)) ∧ (x.c11 > (0 : ℝ))
def ValidO4 (p : O0) (x : O4) : Prop := (x.c0 ≥ (0 : ℝ)) ∧ (x.c1 ≥ (0 : ℝ)) ∧ (x.c2 ≥ (0 : ℝ)) ∧ (x.c3 ≥ (0 : ℝ)) ∧ (x.c4 ≥ (0 : ℝ)) ∧ (x.c5 ≥ (0 : ℝ)) ∧ (x.c6 ≥ (0 : ℝ)) ∧ (x.c7 ≥ (0 : ℝ)) ∧ (x.c8 ≥ (0 : ℝ)) ∧ (x.c0 > (0 : ℝ)) ∧ (x.c1 > x.c0) ∧ (x.c2 > (0 : ℝ)) ∧ (x.c3 > (0 : ℝ)) ∧ (x.c4 > (0 : ℝ)) ∧ (x.c5 > (0 : ℝ)) ∧ (x.c6 > (0 : ℝ)) ∧ (x.c7 > (0 : ℝ)) ∧ (x.c8 > (0 : ℝ))
def map_0 (p : O0) (x : O1) : O2 := ⟨x.c0, x.c1, x.c2, x.c3, (Real.pi * ((x.c1 ^ (2 : ℕ)) - (x.c0 ^ (2 : ℕ)))), ((Real.pi * ((x.c1 ^ (4 : ℕ)) - (x.c0 ^ (4 : ℕ)))) / (4 : ℝ))⟩
def map_1 (p : O0) (x : O2) : O3 := ⟨x.c0, x.c1, x.c2, x.c3, x.c4, x.c5, (p.c0 * x.c5), (p.c0 / ((2 : ℝ) * ((1 : ℝ) + p.c1))), ((((6 : ℝ) * ((1 : ℝ) + p.c1)) * (((x.c1 ^ (2 : ℕ)) + (x.c0 ^ (2 : ℕ))) ^ (2 : ℕ))) / ((((7 : ℝ) + ((6 : ℝ) * p.c1)) * (((x.c1 ^ (2 : ℕ)) + (x.c0 ^ (2 : ℕ))) ^ (2 : ℕ))) + ((((20 : ℝ) + ((12 : ℝ) * p.c1)) * (x.c0 ^ (2 : ℕ))) * (x.c1 ^ (2 : ℕ))))), ((x.c2 ^ (3 : ℕ)) / ((p.c2 * p.c0) * x.c5)), (x.c2 / ((((((6 : ℝ) * ((1 : ℝ) + p.c1)) * (((x.c1 ^ (2 : ℕ)) + (x.c0 ^ (2 : ℕ))) ^ (2 : ℕ))) / ((((7 : ℝ) + ((6 : ℝ) * p.c1)) * (((x.c1 ^ (2 : ℕ)) + (x.c0 ^ (2 : ℕ))) ^ (2 : ℕ))) + ((((20 : ℝ) + ((12 : ℝ) * p.c1)) * (x.c0 ^ (2 : ℕ))) * (x.c1 ^ (2 : ℕ))))) * (p.c0 / ((2 : ℝ) * ((1 : ℝ) + p.c1)))) * x.c4)), (((p.c2 * p.c0) * x.c5) / (x.c2 ^ (3 : ℕ)))⟩
def map_2 (p : O0) (x : O3) : O4 := ⟨x.c0, x.c1, x.c2, x.c3, x.c4, x.c5, x.c6, ((1 : ℝ) / (x.c9 + x.c10)), (x.c3 * (x.c9 + x.c10))⟩
def Candidate (p : O0) (x : O1) : O4 := (map_2 p (map_1 p (map_0 p x)))
def FrozenReference (p : O0) (x : O1) : O4 := ⟨x.c0, x.c1, x.c2, x.c3, (Real.pi * ((x.c1 ^ (2 : ℕ)) - (x.c0 ^ (2 : ℕ)))), ((Real.pi * ((x.c1 ^ (4 : ℕ)) - (x.c0 ^ (4 : ℕ)))) / (4 : ℝ)), (p.c0 * ((Real.pi * ((x.c1 ^ (4 : ℕ)) - (x.c0 ^ (4 : ℕ)))) / (4 : ℝ))), ((1 : ℝ) / (((x.c2 ^ (3 : ℕ)) / ((p.c2 * p.c0) * ((Real.pi * ((x.c1 ^ (4 : ℕ)) - (x.c0 ^ (4 : ℕ)))) / (4 : ℝ)))) + (x.c2 / ((((((6 : ℝ) * ((1 : ℝ) + p.c1)) * (((x.c1 ^ (2 : ℕ)) + (x.c0 ^ (2 : ℕ))) ^ (2 : ℕ))) / ((((7 : ℝ) + ((6 : ℝ) * p.c1)) * (((x.c1 ^ (2 : ℕ)) + (x.c0 ^ (2 : ℕ))) ^ (2 : ℕ))) + ((((20 : ℝ) + ((12 : ℝ) * p.c1)) * (x.c0 ^ (2 : ℕ))) * (x.c1 ^ (2 : ℕ))))) * (p.c0 / ((2 : ℝ) * ((1 : ℝ) + p.c1)))) * (Real.pi * ((x.c1 ^ (2 : ℕ)) - (x.c0 ^ (2 : ℕ)))))))), (x.c3 * (((x.c2 ^ (3 : ℕ)) / ((p.c2 * p.c0) * ((Real.pi * ((x.c1 ^ (4 : ℕ)) - (x.c0 ^ (4 : ℕ)))) / (4 : ℝ)))) + (x.c2 / ((((((6 : ℝ) * ((1 : ℝ) + p.c1)) * (((x.c1 ^ (2 : ℕ)) + (x.c0 ^ (2 : ℕ))) ^ (2 : ℕ))) / ((((7 : ℝ) + ((6 : ℝ) * p.c1)) * (((x.c1 ^ (2 : ℕ)) + (x.c0 ^ (2 : ℕ))) ^ (2 : ℕ))) + ((((20 : ℝ) + ((12 : ℝ) * p.c1)) * (x.c0 ^ (2 : ℕ))) * (x.c1 ^ (2 : ℕ))))) * (p.c0 / ((2 : ℝ) * ((1 : ℝ) + p.c1)))) * (Real.pi * ((x.c1 ^ (2 : ℕ)) - (x.c0 ^ (2 : ℕ))))))))⟩
theorem defined_map_0 (p : O0) (x : O1) (hp : ValidParameters p) (hx : ValidO1 p x) : ((4 : ℝ) ≠ (0 : ℝ)) := by
  set_option maxHeartbeats 100000 in
    simp only [ValidParameters, ValidO1, ValidO2, ValidO3, ValidO4, map_0, map_1, map_2] at hp hx
    rcases hp with ⟨hp0, hp1, hp2, hp3, hp4, hp5, hp6, hp7, hp8, hp9⟩
    rcases hx with ⟨hx0, hx1, hx2, hx3, hx4, hx5, hx6, hx7⟩
    try simp only [ValidParameters, ValidO1, ValidO2, ValidO3, ValidO4, map_0, map_1, map_2]
    all_goals repeat' apply And.intro
    all_goals first
      | assumption
      | trivial
      | positivity
theorem preserves_map_0 (p : O0) (x : O1) (hp : ValidParameters p) (hx : ValidO1 p x) : ValidO2 p (map_0 p x) := by
  simp only [ValidParameters, ValidO1, ValidO2, map_0] at hp hx ⊢
  rcases hp with ⟨hp0, hp1, hp2, hp3, hp4, hp5, hp6, hp7, hp8, hp9⟩
  rcases hx with ⟨hx0, hx1, hx2, hx3, hx4, hx5, hx6, hx7⟩
  have h2 : x.c1 ^ 2 - x.c0 ^ 2 > 0 := by nlinarith
  have h4 : x.c1 ^ 4 - x.c0 ^ 4 > 0 := by
    have hf : x.c1 ^ 4 - x.c0 ^ 4 = (x.c1 ^ 2 - x.c0 ^ 2) * (x.c1 ^ 2 + x.c0 ^ 2) := by ring
    rw [hf]; positivity
  refine ⟨hx0, hx1, hx2, hx3, by positivity, by positivity, hx4, hx5, hx6, hx7, by positivity, by positivity⟩
theorem defined_map_1 (p : O0) (x : O2) (hp : ValidParameters p) (hx : ValidO2 p x) : (((2 : ℝ) * ((1 : ℝ) + p.c1)) ≠ (0 : ℝ)) ∧ (((((7 : ℝ) + ((6 : ℝ) * p.c1)) * (((x.c1 ^ (2 : ℕ)) + (x.c0 ^ (2 : ℕ))) ^ (2 : ℕ))) + ((((20 : ℝ) + ((12 : ℝ) * p.c1)) * (x.c0 ^ (2 : ℕ))) * (x.c1 ^ (2 : ℕ)))) ≠ (0 : ℝ)) ∧ (((p.c2 * p.c0) * x.c5) ≠ (0 : ℝ)) ∧ (((((((6 : ℝ) * ((1 : ℝ) + p.c1)) * (((x.c1 ^ (2 : ℕ)) + (x.c0 ^ (2 : ℕ))) ^ (2 : ℕ))) / ((((7 : ℝ) + ((6 : ℝ) * p.c1)) * (((x.c1 ^ (2 : ℕ)) + (x.c0 ^ (2 : ℕ))) ^ (2 : ℕ))) + ((((20 : ℝ) + ((12 : ℝ) * p.c1)) * (x.c0 ^ (2 : ℕ))) * (x.c1 ^ (2 : ℕ))))) * (p.c0 / ((2 : ℝ) * ((1 : ℝ) + p.c1)))) * x.c4) ≠ (0 : ℝ)) ∧ ((x.c2 ^ (3 : ℕ)) ≠ (0 : ℝ)) := by
  set_option maxHeartbeats 100000 in
    simp only [ValidParameters, ValidO1, ValidO2, ValidO3, ValidO4, map_0, map_1, map_2] at hp hx
    rcases hp with ⟨hp0, hp1, hp2, hp3, hp4, hp5, hp6, hp7, hp8, hp9⟩
    rcases hx with ⟨hx0, hx1, hx2, hx3, hx4, hx5, hx6, hx7, hx8, hx9, hx10, hx11⟩
    try simp only [ValidParameters, ValidO1, ValidO2, ValidO3, ValidO4, map_0, map_1, map_2]
    all_goals repeat' apply And.intro
    all_goals first
      | assumption
      | trivial
      | positivity
theorem preserves_map_1 (p : O0) (x : O2) (hp : ValidParameters p) (hx : ValidO2 p x) : ValidO3 p (map_1 p x) := by
  set_option maxHeartbeats 100000 in
    simp only [ValidParameters, ValidO1, ValidO2, ValidO3, ValidO4, map_0, map_1, map_2] at hp hx
    rcases hp with ⟨hp0, hp1, hp2, hp3, hp4, hp5, hp6, hp7, hp8, hp9⟩
    rcases hx with ⟨hx0, hx1, hx2, hx3, hx4, hx5, hx6, hx7, hx8, hx9, hx10, hx11⟩
    try simp only [ValidParameters, ValidO1, ValidO2, ValidO3, ValidO4, map_0, map_1, map_2]
    all_goals repeat' apply And.intro
    all_goals first
      | assumption
      | trivial
      | positivity
theorem defined_map_2 (p : O0) (x : O3) (hp : ValidParameters p) (hx : ValidO3 p x) : ((x.c9 + x.c10) ≠ (0 : ℝ)) := by
  set_option maxHeartbeats 100000 in
    simp only [ValidParameters, ValidO1, ValidO2, ValidO3, ValidO4, map_0, map_1, map_2] at hp hx
    rcases hp with ⟨hp0, hp1, hp2, hp3, hp4, hp5, hp6, hp7, hp8, hp9⟩
    rcases hx with ⟨hx0, hx1, hx2, hx3, hx4, hx5, hx6, hx7, hx8, hx9, hx10, hx11, hx12, hx13, hx14, hx15, hx16, hx17, hx18, hx19, hx20, hx21, hx22, hx23⟩
    try simp only [ValidParameters, ValidO1, ValidO2, ValidO3, ValidO4, map_0, map_1, map_2]
    all_goals repeat' apply And.intro
    all_goals first
      | assumption
      | trivial
      | positivity
theorem preserves_map_2 (p : O0) (x : O3) (hp : ValidParameters p) (hx : ValidO3 p x) : ValidO4 p (map_2 p x) := by
  set_option maxHeartbeats 100000 in
    simp only [ValidParameters, ValidO1, ValidO2, ValidO3, ValidO4, map_0, map_1, map_2] at hp hx
    rcases hp with ⟨hp0, hp1, hp2, hp3, hp4, hp5, hp6, hp7, hp8, hp9⟩
    rcases hx with ⟨hx0, hx1, hx2, hx3, hx4, hx5, hx6, hx7, hx8, hx9, hx10, hx11, hx12, hx13, hx14, hx15, hx16, hx17, hx18, hx19, hx20, hx21, hx22, hx23⟩
    try simp only [ValidParameters, ValidO1, ValidO2, ValidO3, ValidO4, map_0, map_1, map_2]
    all_goals repeat' apply And.intro
    all_goals first
      | assumption
      | trivial
      | positivity
theorem defined_reference (p : O0) (x : O1) (hp : ValidParameters p) (hx : ValidO1 p x) : ((4 : ℝ) ≠ (0 : ℝ)) ∧ ((((x.c2 ^ (3 : ℕ)) / ((p.c2 * p.c0) * ((Real.pi * ((x.c1 ^ (4 : ℕ)) - (x.c0 ^ (4 : ℕ)))) / (4 : ℝ)))) + (x.c2 / ((((((6 : ℝ) * ((1 : ℝ) + p.c1)) * (((x.c1 ^ (2 : ℕ)) + (x.c0 ^ (2 : ℕ))) ^ (2 : ℕ))) / ((((7 : ℝ) + ((6 : ℝ) * p.c1)) * (((x.c1 ^ (2 : ℕ)) + (x.c0 ^ (2 : ℕ))) ^ (2 : ℕ))) + ((((20 : ℝ) + ((12 : ℝ) * p.c1)) * (x.c0 ^ (2 : ℕ))) * (x.c1 ^ (2 : ℕ))))) * (p.c0 / ((2 : ℝ) * ((1 : ℝ) + p.c1)))) * (Real.pi * ((x.c1 ^ (2 : ℕ)) - (x.c0 ^ (2 : ℕ))))))) ≠ (0 : ℝ)) ∧ (((p.c2 * p.c0) * ((Real.pi * ((x.c1 ^ (4 : ℕ)) - (x.c0 ^ (4 : ℕ)))) / (4 : ℝ))) ≠ (0 : ℝ)) ∧ (((((((6 : ℝ) * ((1 : ℝ) + p.c1)) * (((x.c1 ^ (2 : ℕ)) + (x.c0 ^ (2 : ℕ))) ^ (2 : ℕ))) / ((((7 : ℝ) + ((6 : ℝ) * p.c1)) * (((x.c1 ^ (2 : ℕ)) + (x.c0 ^ (2 : ℕ))) ^ (2 : ℕ))) + ((((20 : ℝ) + ((12 : ℝ) * p.c1)) * (x.c0 ^ (2 : ℕ))) * (x.c1 ^ (2 : ℕ))))) * (p.c0 / ((2 : ℝ) * ((1 : ℝ) + p.c1)))) * (Real.pi * ((x.c1 ^ (2 : ℕ)) - (x.c0 ^ (2 : ℕ))))) ≠ (0 : ℝ)) ∧ (((((7 : ℝ) + ((6 : ℝ) * p.c1)) * (((x.c1 ^ (2 : ℕ)) + (x.c0 ^ (2 : ℕ))) ^ (2 : ℕ))) + ((((20 : ℝ) + ((12 : ℝ) * p.c1)) * (x.c0 ^ (2 : ℕ))) * (x.c1 ^ (2 : ℕ)))) ≠ (0 : ℝ)) ∧ (((2 : ℝ) * ((1 : ℝ) + p.c1)) ≠ (0 : ℝ)) := by
  simp only [ValidParameters, ValidO1] at hp hx
  rcases hp with ⟨hp0, hp1, hp2, hp3, hp4, hp5, hp6, hp7, hp8, hp9⟩
  rcases hx with ⟨hx0, hx1, hx2, hx3, hx4, hx5, hx6, hx7⟩
  have h2 : x.c1 ^ 2 - x.c0 ^ 2 > 0 := by nlinarith
  have h4 : x.c1 ^ 4 - x.c0 ^ 4 > 0 := by
    have hf : x.c1 ^ 4 - x.c0 ^ 4 = (x.c1 ^ 2 - x.c0 ^ 2) * (x.c1 ^ 2 + x.c0 ^ 2) := by ring
    rw [hf]; positivity
  have hpi : Real.pi > 0 := Real.pi_pos
  all_goals repeat' apply And.intro
  all_goals positivity
theorem nonempty_O1 : ∃ p : O0, ∃ x : O1, ValidParameters p ∧ ValidO1 p x := by
  refine ⟨⟨1, 1/4, 3⟩, ⟨1, 2, 1, 1⟩, ?_⟩
  norm_num [ValidParameters, ValidO1]
theorem nonempty_O2 : ∃ p : O0, ∃ x : O2, ValidParameters p ∧ ValidO2 p x := by
  set_option maxHeartbeats 100000 in
    obtain ⟨p, x, hp, hx⟩ := nonempty_O1
    exact ⟨p, map_0 p x, hp, preserves_map_0 p x hp hx⟩
theorem nonempty_O3 : ∃ p : O0, ∃ x : O3, ValidParameters p ∧ ValidO3 p x := by
  set_option maxHeartbeats 100000 in
    obtain ⟨p, x, hp, hx⟩ := nonempty_O2
    exact ⟨p, map_1 p x, hp, preserves_map_1 p x hp hx⟩
theorem nonempty_O4 : ∃ p : O0, ∃ x : O4, ValidParameters p ∧ ValidO4 p x := by
  set_option maxHeartbeats 100000 in
    obtain ⟨p, x, hp, hx⟩ := nonempty_O3
    exact ⟨p, map_2 p x, hp, preserves_map_2 p x hp hx⟩
theorem units_0 : ((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) = ((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_1 : ((((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) + (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) - ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ)))) = ((((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) + (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) - ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ)))) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_2 : (((2 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ))) = (((2 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ))) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_3 : (((0 : Fin 6 → ℚ) + ((2 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)))) = (((2 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ))) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_4 : (((4 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ))) = (((4 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ))) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_5 : ((((0 : Fin 6 → ℚ) + ((4 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ))) - (0 : Fin 6 → ℚ))) = (((4 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ))) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_6 : ((((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) - ((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ) + ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ)))) + ((4 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)))) = (((((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) + (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) - ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ))) + ((2 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)))) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_7 : ((0 : Fin 6 → ℚ)) = ((0 : Fin 6 → ℚ)) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_8 : ((((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) - ((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ) + ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ)))) - ((0 : Fin 6 → ℚ) + (0 : Fin 6 → ℚ)))) = (((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) - ((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ) + ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ))))) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_9 : ((0 : Fin 6 → ℚ)) = (((0 : Fin 6 → ℚ) + (0 : Fin 6 → ℚ))) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_10 : (((0 : Fin 6 → ℚ) + ((2 : ℚ) • ((2 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ))))) = ((((0 : Fin 6 → ℚ) + ((2 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ))) + ((2 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)))) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_11 : (((((0 : Fin 6 → ℚ) + (0 : Fin 6 → ℚ)) + ((2 : ℚ) • ((2 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)))) - ((0 : Fin 6 → ℚ) + ((2 : ℚ) • ((2 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)))))) = ((0 : Fin 6 → ℚ)) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_12 : ((((3 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) - (((0 : Fin 6 → ℚ) + ((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) - ((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ) + ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ))))) + ((4 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ))))) = (((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ) - (((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) + (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) - ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ))))) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_13 : (((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ) - ((((((0 : Fin 6 → ℚ) + (0 : Fin 6 → ℚ)) + ((2 : ℚ) • ((2 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)))) - ((0 : Fin 6 → ℚ) + ((2 : ℚ) • ((2 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ))))) + (((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) - ((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ) + ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ)))) - ((0 : Fin 6 → ℚ) + (0 : Fin 6 → ℚ)))) + ((2 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ))))) = (((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ) - (((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) + (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) - ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ))))) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_14 : (((((0 : Fin 6 → ℚ) + ((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) - ((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ) + ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ))))) + ((4 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ))) - ((3 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)))) = (((((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) + (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) - ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ))) - (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ))) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_15 : (((((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) + (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) - ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ))) + ((2 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)))) = (((((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) + (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) - ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ))) + ((2 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)))) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_16 : (((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ) - (((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) + (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) - ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ))))) = (((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ) - (((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) + (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) - ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ))))) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_17 : (((0 : Fin 6 → ℚ) - ((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ) - (((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) + (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) - ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ)))))) = (((((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) + (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) - ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ))) - (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ))) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_18 : (((((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) + (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) - ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ))) + ((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ) - (((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) + (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) - ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ)))))) = ((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_19 : ((((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) - ((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ) + ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ)))) + (((0 : Fin 6 → ℚ) + ((4 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ))) - (0 : Fin 6 → ℚ)))) = (((((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) + (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) - ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ))) + ((2 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)))) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_20 : ((((3 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) - (((0 : Fin 6 → ℚ) + ((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) - ((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ) + ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ))))) + (((0 : Fin 6 → ℚ) + ((4 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ))) - (0 : Fin 6 → ℚ))))) = (((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ) - ((((((0 : Fin 6 → ℚ) + (0 : Fin 6 → ℚ)) + ((2 : ℚ) • ((2 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)))) - ((0 : Fin 6 → ℚ) + ((2 : ℚ) • ((2 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ))))) + (((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) - ((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ) + ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ)))) - ((0 : Fin 6 → ℚ) + (0 : Fin 6 → ℚ)))) + ((0 : Fin 6 → ℚ) + ((2 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)))))) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_21 : (((0 : Fin 6 → ℚ) - (((3 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) - (((0 : Fin 6 → ℚ) + ((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) - ((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ) + ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ))))) + (((0 : Fin 6 → ℚ) + ((4 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ))) - (0 : Fin 6 → ℚ)))))) = (((((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) + (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) - ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ))) - (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ))) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem units_22 : (((((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) + (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) - ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ))) + (((3 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) - (((0 : Fin 6 → ℚ) + ((![0, 1, 0, 0, 0, 0] : Fin 6 → ℚ) - ((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ) + ((2 : ℚ) • (![0, 0, 1, 0, 0, 0] : Fin 6 → ℚ))))) + (((0 : Fin 6 → ℚ) + ((4 : ℚ) • (![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ))) - (0 : Fin 6 → ℚ)))))) = ((![1, 0, 0, 0, 0, 0] : Fin 6 → ℚ)) := by
  set_option maxHeartbeats 100000 in
    ext i
    fin_cases i <;> norm_num
theorem candidate_equals_reference (p : O0) (x : O1) (hp : ValidParameters p) (hx : ValidO1 p x) : Candidate p x = FrozenReference p x := by
  simp only [ValidParameters, ValidO1] at hp hx
  rcases hp with ⟨hp0, hp1, hp2, hp3, hp4, hp5, hp6, hp7, hp8, hp9⟩
  rcases hx with ⟨hx0, hx1, hx2, hx3, hx4, hx5, hx6, hx7⟩
  have h2 : x.c1 ^ 2 - x.c0 ^ 2 > 0 := by nlinarith
  have h4 : x.c1 ^ 4 - x.c0 ^ 4 > 0 := by
    have hf : x.c1 ^ 4 - x.c0 ^ 4 = (x.c1 ^ 2 - x.c0 ^ 2) * (x.c1 ^ 2 + x.c0 ^ 2) := by ring
    rw [hf]; positivity
  have hpi : Real.pi > 0 := Real.pi_pos
  ext <;> dsimp [Candidate, FrozenReference, map_0, map_1, map_2] <;> first | rfl | (field_simp; ring)
end LeanStaticComposition

namespace LeanStaticComposition
open CategoryTheory
set_option maxHeartbeats 4000000
abbrev Parameters := {p : O0 // ValidParameters p}
theorem identity_O1 (p : O0) (x : O1) (hx : ValidO1 p x) : ValidO1 p (id x) := hx
def family_O1 : FormalGen.StaticFamily Parameters := FormalGen.StaticFamily.ofFamily (fun p => {x : O1 // ValidO1 p.val x})
theorem identity_O2 (p : O0) (x : O2) (hx : ValidO2 p x) : ValidO2 p (id x) := hx
def family_O2 : FormalGen.StaticFamily Parameters := FormalGen.StaticFamily.ofFamily (fun p => {x : O2 // ValidO2 p.val x})
theorem identity_O3 (p : O0) (x : O3) (hx : ValidO3 p x) : ValidO3 p (id x) := hx
def family_O3 : FormalGen.StaticFamily Parameters := FormalGen.StaticFamily.ofFamily (fun p => {x : O3 // ValidO3 p.val x})
theorem identity_O4 (p : O0) (x : O4) (hx : ValidO4 p x) : ValidO4 p (id x) := hx
def family_O4 : FormalGen.StaticFamily Parameters := FormalGen.StaticFamily.ofFamily (fun p => {x : O4 // ValidO4 p.val x})
def admissible_map_0 (p : O0) (hp : ValidParameters p) : {x : O1 // ValidO1 p x} → {y : O2 // ValidO2 p y} := fun x => ⟨map_0 p x.val, preserves_map_0 p x.val hp x.property⟩
theorem left_identity_map_0 (p : O0) (hp : ValidParameters p) : (admissible_map_0 p hp) ∘ id = admissible_map_0 p hp := rfl
theorem right_identity_map_0 (p : O0) (hp : ValidParameters p) : id ∘ (admissible_map_0 p hp) = admissible_map_0 p hp := rfl
def family_map_0 : family_O1 ⟶ family_O2 := FormalGen.StaticFamily.ofMap (fun p => admissible_map_0 p.val p.property)
theorem family_map_0_value (p : Parameters) (x : {x : O1 // ValidO1 p.val x}) : (family_map_0.app ⟨p⟩ x).val = map_0 p.val x.val := rfl
def admissible_map_1 (p : O0) (hp : ValidParameters p) : {x : O2 // ValidO2 p x} → {y : O3 // ValidO3 p y} := fun x => ⟨map_1 p x.val, preserves_map_1 p x.val hp x.property⟩
theorem left_identity_map_1 (p : O0) (hp : ValidParameters p) : (admissible_map_1 p hp) ∘ id = admissible_map_1 p hp := rfl
theorem right_identity_map_1 (p : O0) (hp : ValidParameters p) : id ∘ (admissible_map_1 p hp) = admissible_map_1 p hp := rfl
def family_map_1 : family_O2 ⟶ family_O3 := FormalGen.StaticFamily.ofMap (fun p => admissible_map_1 p.val p.property)
theorem family_map_1_value (p : Parameters) (x : {x : O2 // ValidO2 p.val x}) : (family_map_1.app ⟨p⟩ x).val = map_1 p.val x.val := rfl
def admissible_map_2 (p : O0) (hp : ValidParameters p) : {x : O3 // ValidO3 p x} → {y : O4 // ValidO4 p y} := fun x => ⟨map_2 p x.val, preserves_map_2 p x.val hp x.property⟩
theorem left_identity_map_2 (p : O0) (hp : ValidParameters p) : (admissible_map_2 p hp) ∘ id = admissible_map_2 p hp := rfl
theorem right_identity_map_2 (p : O0) (hp : ValidParameters p) : id ∘ (admissible_map_2 p hp) = admissible_map_2 p hp := rfl
def family_map_2 : family_O3 ⟶ family_O4 := FormalGen.StaticFamily.ofMap (fun p => admissible_map_2 p.val p.property)
theorem family_map_2_value (p : Parameters) (x : {x : O3 // ValidO3 p.val x}) : (family_map_2.app ⟨p⟩ x).val = map_2 p.val x.val := rfl
def candidate_family : family_O1 ⟶ family_O4 := family_map_0 ≫ family_map_1 ≫ family_map_2
theorem candidate_family_value (p : Parameters) (x : {x : O1 // ValidO1 p.val x}) : (candidate_family.app ⟨p⟩ x).val = Candidate p.val x.val := by
  simp only [candidate_family, NatTrans.comp_app, types_comp_apply, family_map_0_value, family_map_1_value, family_map_2_value, Candidate]
def reference_family : family_O1 ⟶ family_O4 := FormalGen.StaticFamily.ofMap (fun p x => ⟨FrozenReference p.val x.val, by
  rw [← candidate_equals_reference p.val x.val p.property x.property]
  rw [← candidate_family_value p x]
  exact (candidate_family.app ⟨p⟩ x).property⟩)
theorem family_commutes : candidate_family = reference_family := by
  apply NatTrans.ext
  funext p x
  apply Subtype.ext
  change (candidate_family.app ⟨p.as⟩ x).val = FrozenReference p.as.val x.val
  rw [candidate_family_value]
  exact candidate_equals_reference p.as.val x.val p.as.property x.property
theorem composition_associative {A B C D : Type} (f : A → B) (g : B → C) (h : C → D) : (h ∘ g) ∘ f = h ∘ (g ∘ f) := rfl
end LeanStaticComposition

#print axioms LeanStaticComposition.ValidParameters
#print axioms LeanStaticComposition.ValidO1
#print axioms LeanStaticComposition.ValidO2
#print axioms LeanStaticComposition.ValidO3
#print axioms LeanStaticComposition.ValidO4
#print axioms LeanStaticComposition.map_0
#print axioms LeanStaticComposition.map_1
#print axioms LeanStaticComposition.map_2
#print axioms LeanStaticComposition.Candidate
#print axioms LeanStaticComposition.FrozenReference
#print axioms LeanStaticComposition.defined_map_0
#print axioms LeanStaticComposition.preserves_map_0
#print axioms LeanStaticComposition.defined_map_1
#print axioms LeanStaticComposition.preserves_map_1
#print axioms LeanStaticComposition.defined_map_2
#print axioms LeanStaticComposition.preserves_map_2
#print axioms LeanStaticComposition.defined_reference
#print axioms LeanStaticComposition.nonempty_O1
#print axioms LeanStaticComposition.nonempty_O2
#print axioms LeanStaticComposition.nonempty_O3
#print axioms LeanStaticComposition.nonempty_O4
#print axioms LeanStaticComposition.units_0
#print axioms LeanStaticComposition.units_1
#print axioms LeanStaticComposition.units_2
#print axioms LeanStaticComposition.units_3
#print axioms LeanStaticComposition.units_4
#print axioms LeanStaticComposition.units_5
#print axioms LeanStaticComposition.units_6
#print axioms LeanStaticComposition.units_7
#print axioms LeanStaticComposition.units_8
#print axioms LeanStaticComposition.units_9
#print axioms LeanStaticComposition.units_10
#print axioms LeanStaticComposition.units_11
#print axioms LeanStaticComposition.units_12
#print axioms LeanStaticComposition.units_13
#print axioms LeanStaticComposition.units_14
#print axioms LeanStaticComposition.units_15
#print axioms LeanStaticComposition.units_16
#print axioms LeanStaticComposition.units_17
#print axioms LeanStaticComposition.units_18
#print axioms LeanStaticComposition.units_19
#print axioms LeanStaticComposition.units_20
#print axioms LeanStaticComposition.units_21
#print axioms LeanStaticComposition.units_22
#print axioms LeanStaticComposition.candidate_equals_reference
#print axioms LeanStaticComposition.Parameters
#print axioms LeanStaticComposition.identity_O1
#print axioms LeanStaticComposition.family_O1
#print axioms LeanStaticComposition.identity_O2
#print axioms LeanStaticComposition.family_O2
#print axioms LeanStaticComposition.identity_O3
#print axioms LeanStaticComposition.family_O3
#print axioms LeanStaticComposition.identity_O4
#print axioms LeanStaticComposition.family_O4
#print axioms LeanStaticComposition.admissible_map_0
#print axioms LeanStaticComposition.left_identity_map_0
#print axioms LeanStaticComposition.right_identity_map_0
#print axioms LeanStaticComposition.family_map_0
#print axioms LeanStaticComposition.family_map_0_value
#print axioms LeanStaticComposition.admissible_map_1
#print axioms LeanStaticComposition.left_identity_map_1
#print axioms LeanStaticComposition.right_identity_map_1
#print axioms LeanStaticComposition.family_map_1
#print axioms LeanStaticComposition.family_map_1_value
#print axioms LeanStaticComposition.admissible_map_2
#print axioms LeanStaticComposition.left_identity_map_2
#print axioms LeanStaticComposition.right_identity_map_2
#print axioms LeanStaticComposition.family_map_2
#print axioms LeanStaticComposition.family_map_2_value
#print axioms LeanStaticComposition.candidate_family
#print axioms LeanStaticComposition.candidate_family_value
#print axioms LeanStaticComposition.reference_family
#print axioms LeanStaticComposition.family_commutes
#print axioms LeanStaticComposition.composition_associative
#print axioms FormalGen.StaticFamily.ofMap_id
#print axioms FormalGen.StaticFamily.ofMap_comp
#print axioms FormalGen.StaticFamily.ofMap_eq
#print axioms FormalGen.StaticFamily.product_fiber
#print axioms FormalGen.StaticFamily.copy
#print axioms FormalGen.StaticFamily.discard
#print axioms FormalGen.StaticFamily.monoidal
#print axioms FormalGen.StaticFamily.symmetric

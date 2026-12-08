import Mathlib.Data.Rat.Defs
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

/- An executable reduction of Supplementary Eqs 2, 4–8. The material and geometry
   are fixed to the example. B/π is rational. cos and sin are exact at both states. -/
namespace Endpoint
inductive State | diagonal | aligned deriving DecidableEq, Repr
inductive Law | free | bonded deriving DecidableEq, Repr
inductive UnitTag | gpa | nm2 | rad
structure Quantity (u : UnitTag) where
  value : ℚ
abbrev OuterWall := {q : Quantity .gpa // 3/2 ≤ q.value}

def cosine : State → ℚ | .diagonal => 3/5 | .aligned => 1
def sine : State → ℚ | .diagonal => 4/5 | .aligned => 0
-- Compliance of a free ply; balanced bonded plies instead share in-plane strains.
def shear : ℚ := 55300/19149
def nu : ℚ := 3/10
def q11 : ℚ := 20 / (1 - nu^2/5)
def q22 : ℚ := q11/5
def q12 : ℚ := nu*q22

def layer (law : Law) (state : State) : ℚ :=
  let c := cosine state
  let s := sine state
  match law with
  | .free => 1 / (c^4/20 + s^4/4 + (1/shear - 2*nu/20)*s^2*c^2)
  | .bonded =>
    let qxx := q11*c^4 + 2*(q12+2*shear)*s^2*c^2 + q22*s^4
    let qyy := q11*s^4 + 2*(q12+2*shear)*s^2*c^2 + q22*c^4
    qxx - nu^2*qyy

theorem matched (s : State) :
    (q11+q22-4*shear)*(sine s)^2*(cosine s)^2 + q12*((sine s)^4+(cosine s)^4) =
    nu*(q11*(sine s)^4 + 2*(q12+2*shear)*(sine s)^2*(cosine s)^2 + q22*(cosine s)^4) := by
  cases s <;> norm_num [cosine, sine, q11, q12, q22, nu, shear]

def wall (law : Law) (s : State) : OuterWall :=
  ⟨⟨3/2 + (layer law s - 3/2)/2⟩, by cases law <;> cases s <;> norm_num [layer, cosine, sine, q11, q12, q22, nu, shear]⟩

-- π times this result is rigidity in N m². Coefficients integrate r³ and g(r)r³
-- across the 20/30/40 mm annulus, multiplying by 10⁹ to convert GPa to Pa.
def sectionOverPi (outer : OuterWall) : Quantity .nm2 :=
  ⟨600*(3/2) + (2489/6)*(outer.val.value - 3/2)⟩

def chain (law : Law) : State → Quantity .nm2 := sectionOverPi ∘ wall law

theorem sectionPositive (e : OuterWall) : 0 < (sectionOverPi e).value := by
  have h := e.property
  dsimp [sectionOverPi]
  linarith

theorem preserves (law : Law) (s : State) : 0 < (chain law s).value :=
  sectionPositive (wall law s)

theorem reference (law : Law) (s : State) :
    (chain law s).value = 900 + 2489/12*(layer law s - 3/2) := by
  dsimp [chain, sectionOverPi, wall]
  ring

theorem ordering (law : Law) : (chain law .diagonal).value < (chain law .aligned).value := by
  cases law <;> norm_num [chain, sectionOverPi, wall, layer, cosine, sine, q11, q12, q22, nu, shear]
end Endpoint

open Endpoint
#print axioms Endpoint.matched
#print axioms Endpoint.preserves
#print axioms Endpoint.reference
#print axioms Endpoint.ordering
#eval toString (chain .bonded .diagonal).value
#eval toString (chain .bonded .aligned).value

import Std

/- San Francisco Planning Code. See Report.html for scope, statutory links,
   exceptions and alternative readings. We test simultaneous compliance only. -/
namespace Further

-- §207.9, Table 207.9, §207(b)(1). Whole square feet, nearest integer,
-- half up. Cross multiplication below avoids floating-point rounding.
def tierThree (area : Nat) : Nat := (50 * area + 21780) / 43560

-- §249.94(c)(4)(A), (d)(1)(A), one interior lot. Give the sponsor
-- the benefit of counting any separately allowed ADUs only toward the floor.
def countsFit (area extra : Nat) : Prop :=
  ∃ ordinary : Nat, 2 ≤ ordinary ∧ ordinary ≤ 4 ∧ tierThree area ≤ ordinary + extra

theorem countCriterion (a e : Nat) : countsFit a e ↔ tierThree a ≤ 4 + e := by
  constructor
  · rintro ⟨n,_,h,k⟩
    omega
  · exact fun h => ⟨4,by decide,by decide,h⟩

theorem threshold (a : Nat) : countsFit a 0 ↔ a ≤ 3920 := by
  rw [countCriterion]
  unfold tierThree
  omega

theorem marcela : tierThree 5235 = 6 ∧ ¬ countsFit 5235 0 ∧
    ¬ countsFit 5235 1 ∧ countsFit 5235 2 := by
  simp only [countCriterion]
  decide

theorem neighbors : tierThree 5148 = 6 ∧ tierThree 4673 = 5 ∧
    tierThree 4700 = 5 ∧ tierThree 3885 = 4 := by decide

-- §317.2(b),(d)(1). old, comparable area, and counted gross area
-- use the same scale. Allow gross area to exceed comparable area.
def sizesFit (old cap : Nat) : Prop :=
  ∃ usable gross : Nat, 9 * old ≤ 10 * usable ∧ usable ≤ gross ∧ gross ≤ cap

theorem sizeCriterion (o c : Nat) : sizesFit o c ↔ 9 * o ≤ 10 * c := by
  constructor
  · rintro ⟨u,g,h,i,j⟩
    omega
  · exact fun h => ⟨c,c,h,by omega,by omega⟩

-- Arbitrary positive subdivisions per square foot. The contradiction
-- persists at every rational precision, including fractions of a square foot.
theorem central (s : Nat) (h : 0 < s) : ¬ sizesFit (4000*s) (3000*s) := by
  rw [sizeCriterion]
  omega

theorem centralThreshold (o : Nat) : sizesFit o 3000 ↔ o ≤ 3333 := by
  rw [sizeCriterion]
  omega

theorem singleRoom (s : Nat) (h : 0 < s) : ¬ sizesFit (400*s) (350*s) := by
  rw [sizeCriterion]
  omega

-- §207.10(c). Four new homes on 3,000 square feet. max(4000,3600)
-- is 4000. Even under the one-large-unit exception, at least one of
-- two distinct replacements must be at or below 4000. Ignore the other
-- two new units entirely, giving the project every advantage.
def twoFit (s a b : Nat) : Prop :=
  ∃ x y : Nat, sizesFit (a*s) x ∧ sizesFit (b*s) y ∧
    (x ≤ 4000*s ∨ y ≤ 4000*s)

theorem twoLarge (s : Nat) (h : 0 < s) : ¬ twoFit s 5000 5000 := by
  rintro ⟨x,y,hx,hy,hcap⟩
  rw [sizeCriterion] at hx hy
  omega

theorem oneLarge : twoFit 1 5000 4000 := by
  refine ⟨4500,3600,?_,?_,Or.inr (by decide)⟩ <;> rw [sizeCriterion] <;> decide

#print axioms countCriterion
#print axioms threshold
#print axioms marcela
#print axioms neighbors
#print axioms sizeCriterion
#print axioms central
#print axioms centralThreshold
#print axioms singleRoom
#print axioms twoLarge
#print axioms oneLarge
end Further

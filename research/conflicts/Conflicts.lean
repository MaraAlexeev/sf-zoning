import Std

/-!
SF Planning Code, 2026 S-97. See docs/findings.html in the repository for sources and scope.
Every theorem is conditional on the stated translation. An empty set of
designs for a requested project does not imply the entire code is inconsistent.
-/
namespace SFStudy

-- §249.94(c)(4)(A). All units are newly built, no ADUs, one lot.
-- fourthRear records where the fourth is built. otherRear allows *any*
-- number of the other homes behind the line. Extra geometric conditions
-- are dropped. Impossibility in this weaker model survives adding them.
def place (n : Nat) (corner fourthRear : Bool) (otherRear : Nat) : Prop :=
  (n = 4 → fourthRear = true) ∧
  (corner = true → fourthRear = false ∧ otherRear = 0)

theorem noFourOnCorner : ¬ ∃ f r, place 4 true f r := by
  simp [place]

-- Exact obstruction for these two implications alone. At n ≠ 4 the
-- Boolean can be set false. This makes no claim of full eligibility.
theorem onlyOverlap (n : Nat) (corner : Bool) :
    (∃ f r, place n corner f r) ↔ n ≠ 4 ∨ corner = false := by
  by_cases h : n = 4 <;> cases corner <;> simp [place,h]

-- Candidate clarification: exempt corners from (i), retaining (ii).
-- A drafter should also clarify the fallback limit of three in (i).
def cornerException (n : Nat) (corner f : Bool) (r : Nat) : Prop :=
  (n = 4 ∧ corner = false → f = true) ∧
  (corner = true → f = false ∧ r = 0)

theorem amendmentWitness : cornerException 4 true false 0 := by
  simp [cornerException]

theorem amendmentPreservesInterior (n r : Nat) (f : Bool) :
    cornerException n false f r ↔ place n false f r := by
  simp [place,cornerException]

-- §415.6(a)(7)(A) and (c)(1)(B), 100 units over five equal floors.
-- Exact floor rule gives one required affordable designation per floor.
-- For a rental majority, these must fit among each floor's rental units.
def floorPossible (rentals : Nat) : Prop :=
  ∃ a : Nat, 100*a = 5*20 ∧ a ≤ rentals

theorem floorCriterion (r : Nat) : floorPossible r ↔ 1 ≤ r := by
  unfold floorPossible
  constructor
  · rintro ⟨a,h,g⟩
    omega
  · exact fun h => ⟨1,by decide,h⟩

theorem ownersOnlyFails : ¬ floorPossible 0 := by
  rw [floorCriterion]
  decide

-- A minimum of two rental slots must move into the two owner-only floors.
theorem atLeastTwo (r4 r5 : Nat) (h : floorPossible r4) (k : floorPossible r5) :
    2 ≤ r4 + r5 := by
  rw [floorCriterion] at h k
  omega

theorem twoSuffice : 19+19+20+1+1 = 60 ∧
    floorPossible 19 ∧ floorPossible 20 ∧ floorPossible 1 := by
  simp [floorCriterion]

-- §415.6(a)(6), (c)(1)(B). Standard five percent, nearest unit,
-- half up. Exact, integer proportionality requires n * a = total * floor.
def quota (n : Nat) := (5*n+50)/100

theorem oneForSmall (n : Nat) (lo : 25 ≤ n) (hi : n ≤ 29) : quota n = 1 := by
  unfold quota
  omega

theorem oneCannotSpan (n floorUnits : Nat) (lo : 25 ≤ n) (hi : n ≤ 29)
    (pos : 0 < floorUnits) (proper : floorUnits < n) :
    ¬ ∃ a : Nat, n*a = quota n * floorUnits := by
  rw [oneForSmall n lo hi, Nat.one_mul]
  rintro ⟨a,h⟩
  cases a with
  | zero => simp at h; omega
  | succ k => rw [Nat.mul_succ] at h; omega

-- Stronger arithmetic stress test. Two floors, two bedroom counts,
-- two bathroom counts. Each group is half of 40 apartments. Assume
-- exact proportionality on each of the three dimensions, separately.
-- Cells a,b,c,d are numbers selected among the ten apartments of each type.
def threeMargins (a b c d : Nat) : Prop :=
  a+b+c+d = 2 ∧ a+b = 1 ∧ a+c = 1 ∧ a+d = 1

theorem parityFailure : ¬ ∃ a b c d, threeMargins a b c d := by
  unfold threeMargins
  omega

-- §249.94(c)(4)(C),(c)(6). Literal carryover of the dwelling-unit
-- increase test to a pure group project on an empty site. The alternative
-- reading replaces that test with bedroom growth for group housing.
def groupTests (carry : Bool) (homes rooms : Nat) : Prop :=
  (carry = true → homes > 0) ∧ rooms > 0 ∧ ¬ (homes > 0 ∧ rooms > 0)

theorem groupLiteral : ¬ ∃ h b, groupTests true h b := by
  simp [groupTests]
  omega

theorem groupAlternative : groupTests false 0 6 := by
  simp [groupTests]

#print axioms noFourOnCorner
#print axioms onlyOverlap
#print axioms amendmentWitness
#print axioms amendmentPreservesInterior
#print axioms floorCriterion
#print axioms ownersOnlyFails
#print axioms atLeastTwo
#print axioms twoSuffice
#print axioms oneForSmall
#print axioms oneCannotSpan
#print axioms parityFailure
#print axioms groupLiteral
#print axioms groupAlternative
end SFStudy

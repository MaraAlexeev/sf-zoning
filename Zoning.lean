import Std

/-!
San Francisco residential zoning pilot, 2026 S-97. See research/README.md for the
source map, legal qualifications, and units. Arithmetic cannot determine
which legal branch applies to a particular property.

Length proofs use natural-number ticks with u ticks per foot. Choosing a
common positive denominator covers any finite list of rational lengths.
k counts properties with at least 15 feet of setback out of n on one face.
Both adjacent buildings qualify as neighbors under §132(a), with measured
setbacks l and r. Assume no alternative regime. Inputs are supplied facts.
-/
namespace SF

def special (u l r k n : Nat) : Prop :=
  4*k > 3*n ∧ l ≥ 15*u ∧ r ≥ 15*u

instance (u l r k n : Nat) : Decidable (special u l r k n) := by
  unfold special
  infer_instance

-- §§209.1, 209.2, 209.4 read in isolation for ordinary two-neighbor cases.
def summaryMin (u l r : Nat) := min (min l r) (10*u)

-- §§132(a),(d), used under §202.1(a). Both expressions are lower bounds
-- on an actual wall position, never upper bounds on a voluntary setback.
def governingMin (u l r k n : Nat) :=
  min (min l r) (if special u l r k n then 15*u else 10*u)

theorem exactDifference (u l r k n : Nat) :
    governingMin u l r k n =
      summaryMin u l r + (if special u l r k n then 5*u else 0) := by
  unfold governingMin summaryMin
  split <;> simp_all [special] <;> omega

theorem discrepancyIff (u l r k n : Nat) (hu : u > 0) :
    summaryMin u l r ≠ governingMin u l r k n ↔ special u l r k n := by
  rw [exactDifference]
  split <;> simp_all <;> omega

theorem decisionFlips (u l r k n wall : Nat) (hu : u > 0) :
    (summaryMin u l r ≤ wall ∧ wall < governingMin u l r k n) ↔
    (special u l r k n ∧ 10*u ≤ wall ∧ wall < 15*u) := by
  unfold governingMin summaryMin
  split <;> simp_all [special] <;> omega

-- §134(c)(1) in RH. Multiply by 10 to retain fractional depths.
-- A positive-depth rectangle fits between the two yard boundaries if
-- its front can meet the floor while leaving both required rear distances.
def Fits (u d f b : Nat) : Prop :=
  0 < b ∧ ∃ x : Nat, f ≤ x ∧ x + b + 15*u ≤ d ∧
                           10*(x + b) + 3*d ≤ 10*d

theorem fitsIff (u d f b : Nat) :
    Fits u d f b ↔ 0 < b ∧ f+b+15*u ≤ d ∧ 10*(f+b) ≤ 7*d := by
  constructor
  · rintro ⟨hb,x,hx,ha,hp⟩
    omega
  · rintro ⟨hb,ha,hp⟩
    exact ⟨hb,f,Nat.le_refl f,ha,by omega⟩

-- Exact boundary. In a continuous model there is positive room precisely
-- above f+15 ft for f ≤ 15 ft. Here the forward result excludes even a
-- single positive rational depth on or below the boundary, at every scale.
theorem noRoom (u d f b : Nat) (h : d ≤ f + 15*u) : ¬ Fits u d f b := by
  rw [fitsIff]
  omega

theorem roomCriterion (u d f : Nat) (hu : u > 0) (hf : f ≤ 15*u) :
    (∃ b, Fits u d f b) ↔ f + 15*u < d := by
  constructor
  · rintro ⟨b,h⟩
    rw [fitsIff] at h
    omega
  · intro h
    refine ⟨1, (fitsIff ..).mpr ?_⟩
    omega

theorem shallowLot (u b : Nat) :
    ¬ Fits u (30*u) (governingMin u (15*u) (15*u) 16 20) b := by
  apply noRoom
  simp [governingMin, special]
  <;> omega

theorem boundaryExamples :
    governingMin 1 15 15 15 20 = 10 ∧ governingMin 1 15 15 16 20 = 15 ∧
    governingMin 1 14 15 16 20 = 10 ∧ 40*30 = 1200 ∧
    Fits 1 30 10 5 ∧ Fits 1 100 15 55 ∧ ¬ Fits 1 100 15 56 ∧
    Fits 1 100 10 60 ∧ ¬ Fits 1 100 10 61 := by
  simp only [fitsIff]
  decide

-- §121(a),(d),(e) numeric screen, rectangular full street frontage.
-- §180(a)(3) simplified for a newly created independent lot with no prior
-- qualifying history or merger, assuming only these width and area minima.
def lotNumbers (w area frontage : Nat) : Prop :=
  20 ≤ w ∧ 1200 ≤ area ∧ 16 ≤ frontage

def substandard (history : Prop) (w area : Nat) : Prop :=
  history ∧ (w < 20 ∨ area < 1200)

-- A strict reading of the §133 introductory scope sentence. Outside means
-- "refer for interpretation", never an automatic zero-yard requirement.
def scheduleCovered (history : Prop) (w area : Nat) : Prop :=
  33 ≤ w ∨ substandard history w area

theorem uncoveredBand (history : Prop) (w area frontage : Nat)
    (h : lotNumbers w area frontage) :
    ¬ scheduleCovered history w area ↔ w < 33 := by
  unfold lotNumbers at h
  unfold scheduleCovered substandard
  omega

-- §133(a), aggregate minimum width only, assuming the schedule applies.
def totalSides (u w : Nat) : Nat :=
  if w < 28*u then 0 else if w < 31*u then w - 25*u
  else if w < 40*u then 6*u else if w < 50*u then 8*u else 10*u

theorem narrowExample :
    lotNumbers 30 (30*60) 30 ∧ ¬ scheduleCovered False 30 (30*60) ∧
    totalSides 1 30 = 5 := by
  simp [lotNumbers, scheduleCovered, substandard, totalSides]

-- §133(a)(2), exact-minimum split only. Each side is positive, one at
-- least 3 feet. A zero-width side is treated as a single-yard layout.
def splitMinimum (u w : Nat) : Prop :=
  ∃ left right : Nat, 0 < left ∧ 0 < right ∧
    (3*u ≤ left ∨ 3*u ≤ right) ∧ left + right = w - 25*u

theorem splitBoundary (u w : Nat) (hu : 0 < u)
    (lo : 28*u ≤ w) (_hi : w < 31*u) :
    splitMinimum u w ↔ 28*u < w := by
  constructor
  · rintro ⟨l,r,hl,hr,hor,he⟩
    omega
  · intro h
    exact ⟨3*u,w-28*u,by omega,by omega,Or.inl (Nat.le_refl _),by omega⟩

-- §133(a)(3)-(5). Using inches, a one-inch gain loses 23 inches at
-- each of two thresholds. No under-33 interpretation is involved.
theorem widthSteps :
    (480 - totalSides 12 480) + 23 = 479 - totalSides 12 479 ∧
    (600 - totalSides 12 600) + 23 = 599 - totalSides 12 599 := by decide

-- §135(d)(1), Table 135A, RH-2, ordinary units using all common space.
-- a is measured in hundredths of a square foot. No rounding assumed.
def commonRule (units a : Nat) : Prop := 133*125*units ≤ a
def commonTable (units a : Nat) : Prop := 100*166*units ≤ a

theorem commonGap (units : Nat) :
    133*125*units = 100*166*units + 25*units := by omega

theorem gardenExample :
    commonTable 2 33200 ∧ ¬ commonRule 2 33200 ∧ commonRule 2 33250 := by
  unfold commonTable commonRule
  decide

-- §132(g),(h), eligible net area, all planted area assumed permeable.
-- Disjoint areas are qualifying plantings, other permeable, and hard surface.
theorem overlapExample :
    ∃ plants other hard : Nat, plants + other + hard = 250 ∧
      5*plants ≥ 250 ∧ 2*(plants+other) ≥ 250 ∧ hard = 125 := by
  exact ⟨50,75,125,by decide⟩

#print axioms exactDifference
#print axioms discrepancyIff
#print axioms decisionFlips
#print axioms fitsIff
#print axioms noRoom
#print axioms roomCriterion
#print axioms shallowLot
#print axioms boundaryExamples
#print axioms uncoveredBand
#print axioms narrowExample
#print axioms splitBoundary
#print axioms widthSteps
#print axioms commonGap
#print axioms gardenExample
#print axioms overlapExample
-- These are conditional comparisons. A plan, address or letter
-- does not establish that the ordinary two-neighbor model governs the lot.
-- A 12 ft voluntary setback can be sufficient. It cannot be the computed
-- minimum in this model, even with fractional measurements.
theorem franciscoMinimum (u l r k n : Nat) (hu : u > 0) :
    governingMin u l r k n ≠ 12*u := by
  unfold governingMin
  split <;> simp_all [special] <;> omega

-- If a different rule supplies the raw depth and §132(d) is still applied
-- as the cap, a 12 ft answer needs BOTH the higher cap and a raw 12 ft.
theorem alternativeDepth (u raw : Nat) (hu : 0 < u) (higher : Bool) :
    min raw (if higher then 15*u else 10*u) = 12*u ↔
      higher = true ∧ raw = 12*u := by
  cases higher <;> simp <;> omega

-- Both direct neighbors remain at least 15 ft. Include the two corners
-- in the denominator. All larger counts than nine also cross the threshold.
theorem colonBlock (u l r k : Nat)
    (hl : l ≥ 15*u) (hr : r ≥ 15*u) :
    governingMin u l r k 11 = (if k ≥ 9 then 15*u else 10*u) := by
  unfold governingMin
  split <;> split <;> simp_all [special] <;> omega

-- Broadway, Edgewood, Springfield. Aggregate widths only. This assumes
-- the schedule applies, leaving the under-33 scope question open.
theorem widthComparisons :
    totalSides 12 599 = 96 ∧ totalSides 12 600 = 120 ∧
    totalSides 12 660 = 120 ∧ totalSides 100 3291 = 600 := by decide

#print axioms franciscoMinimum
#print axioms alternativeDepth
#print axioms colonBlock
#print axioms widthComparisons
end SF

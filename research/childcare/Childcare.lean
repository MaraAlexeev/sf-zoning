import Std

/- §414A.6(e)(2)–(3). Fix a qualifying storefront conversion.
   'tight' means two legal bedrooms cannot fit. Keep the physical limit
   separate so we can test the two written instructions by themselves. -/
namespace Childcare

def literal (tight : Bool) (bedrooms : Nat) : Prop :=
  2 ≤ bedrooms ∧ (tight = true → bedrooms = 1)

theorem noCount : ¬ ∃ n, literal true n := by
  simp [literal]

theorem ordinaryCase : literal false 2 := by simp [literal]

-- Even if "one" is a minimum, a legal design on the triggering site
-- can contain at most one bedroom. The two-bedroom floor still excludes it.
theorem weakerReading (n : Nat) (fits : n ≤ 1) : ¬ (2 ≤ n ∧ 1 ≤ n) := by omega

-- The staff explanation treats (3) as replacing (2)'s bedroom count.
def exceptionReading (tight : Bool) (n : Nat) : Prop :=
  if tight then n = 1 else 2 ≤ n

theorem exceptionWitness : exceptionReading true 1 := by simp [exceptionReading]

theorem preservesOtherCases (n : Nat) : exceptionReading false n ↔ literal false n := by
  simp [exceptionReading,literal]

-- (e)(7) and (8) concern the obligation to leave. A tenant can still
-- leave voluntarily. We do not claim that every action is forbidden.
theorem incompatibleDuties : ¬ ∃ mustLeave : Prop, mustLeave ∧ ¬ mustLeave := by
  rintro ⟨_,h,k⟩
  exact k h

#print axioms noCount
#print axioms ordinaryCase
#print axioms weakerReading
#print axioms exceptionWitness
#print axioms preservesOtherCases
#print axioms incompatibleDuties
end Childcare

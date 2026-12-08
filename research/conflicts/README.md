# Can both rules be true?

[Move the fourth home](https://maraalexeev.github.io/sf-zoning/) · [Read the full analysis](https://maraalexeev.github.io/sf-zoning/findings.html)

On a single corner lot with exactly four new homes under §249.94, let **R** mean that home four is in the rear yard.

- Clause (i) requires **R**.
- Clause (ii) requires **no** home in the yard, which implies **not R**.

The [enacted amendment, page 5](https://sfbos.org/sites/default/files/o0041-24.pdf#page=5) places these instructions in consecutive clauses. No placement satisfies both. Treating the second clause as an implicit exception for corners would resolve the overlap. Other approval routes have different requirements.

## What the checks cover

| Question | Where to look in [Conflicts.lean](Conflicts.lean) |
| --- | --- |
| Can any placement work under both clauses? | `noFourOnCorner`, `onlyOverlap` |
| Would expressly exempting corners resolve this placement conflict while preserving the rule elsewhere? | `amendmentWitness`, `amendmentPreservesInterior` |
| Can two ownership-only floors each supply a required affordable rental? | `floorCriterion` through `twoSuffice` |
| Can a single affordable apartment be divided exactly across multiple floors? | `oneForSmall`, `oneCannotSpan` |
| Can all three exact distribution targets be met in the 40-apartment example? | `parityFailure` |
| What changes if bedroom growth replaces dwelling growth for group housing? | `groupLiteral`, `groupAlternative` |

[check.py](check.py) runs Lean, checks the reported axioms, and uses Z3 to test the chosen constraints. It also tries all 16 corner-lot placement patterns and all 780 pairs in the apartment example. See the [results](verification.txt) and [instructions for running the checks](../../README.md#check-the-math).

The model deliberately leaves out unrelated design requirements. If no solution exists even with those requirements removed, adding more restrictions cannot help. An exception that changes which rules apply can change the answer.

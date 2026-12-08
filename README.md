# The impossible fourth home

**[Try both placements on the San Francisco zoning study page](https://maraalexeev.github.io/sf-zoning/)**

Imagine building exactly four new homes on one corner lot under San Francisco’s Family and Senior Housing Opportunity program. Two consecutive rules in [Planning Code §249.94(c)(4)(A)](https://codelibrary.amlegal.com/codes/san_francisco/latest/sf_planning/0-0-0-68325) give opposite instructions.

| Where does home 4 go? | Rule (i) requires it in the rear yard | Rule (ii) forbids any new home there on a corner lot |
| --- | --- | --- |
| In the rear yard | Passes the placement test | Fails |
| Outside the rear yard, with the other three | Fails | Passes |

Moving any of the other homes into the rear yard also breaks rule (ii). No placement satisfies both clauses literally. These two tests alone leave room for three or five homes outside the yard. Other requirements still apply.

The [2023 ordinance, pp. 8–9](https://sfbos.org/sites/default/files/o0195-23.pdf#page=8) already required the fourth home in the rear yard. The [2024 amendment, p. 5, lines 8–15](https://sfbos.org/sites/default/files/o0041-24.pdf#page=5) retained that requirement and added the corner prohibition.

A reader could treat the corner rule as an implied exception. If that is the intent, the city could explicitly exempt corner lots from both the fourth-home placement requirement and its three-home fallback. This finding is limited to the stated program and project. It does not establish a citywide ban on four homes.

## Housing history

**[What happened after the law changed?](https://maraalexeev.github.io/sf-zoning/history/)** follows eight policy dates from the Eastern Neighborhoods plans to the Family Zoning Plan. Read the arguments people made beforehand, see what we can verify afterward and mark the date on six citywide charts. The page distinguishes evidence about a program from changes across the city.

[Annual data](docs/history/housing.csv) · [Sources, methods and rebuild instructions](research/history/README.md)

## The impossible second bedroom

Imagine an existing storefront where a child-care provider could live and work. Only one legal bedroom fits. To qualify under the ground-floor option, the apartment must meet every listed condition. [Item (2) requires at least two bedrooms. Item (3) calls for one when two cannot fit.](https://sfbos.org/sites/default/files/o0007-19.pdf#page=10)

No count meets both instructions literally. The [pre-vote staff memo](https://commissions.sfplanning.org/cpcpackets/2017-012001PCA.pdf#page=3) describes a sensible exception for conversions. [Read the evidence and a possible fix](https://maraalexeev.github.io/sf-zoning/findings.html#childcare).

## At least six homes. At most four.

Imagine rebuilding the whole lot at **33 Marcela Avenue** without accessory apartments. Near Forest Hill Station, the [transit minimum](https://codelibrary.amlegal.com/codes/san_francisco/latest/sf_planning/0-0-0-72145) works out to six homes. The [same program as the fourth-home example](https://codelibrary.amlegal.com/codes/san_francisco/latest/sf_planning/0-0-0-68325) stops at four on a noncorner lot. Build five and you break both rules.

| Real lot, hypothetical rebuild | Transit minimum | Program maximum |
| --- | ---: | ---: |
| 33 Marcela Avenue | 6 | 4 |
| 150 Magellan Avenue | 6 | 4 |
| 100 Magellan Avenue | 5 | 4 |
| 24 Sola Avenue | 5 | 4 |
| 25 Marcela Avenue, a smaller lot next door | 4 | 4 |

Four of the 13 interior lots we checked have this gap. If the program also lifts the transit minimum, the conflict disappears. Accessory apartments or a different program may change the answer.

[Try all five addresses](https://maraalexeev.github.io/sf-zoning/#forest) · [Read both interpretations](https://maraalexeev.github.io/sf-zoning/findings.html#forest) · [Check the block](research/limits/block2856.csv)

## Too small to replace. Too big to build.

Imagine a rent-controlled apartment of 4,000 square feet in a building demolished two years ago. A new mixed-income building will replace it on the same site in the Central Neighborhoods Large Residence district.

- [The replacement rule](https://codelibrary.amlegal.com/codes/san_francisco/latest/sf_planning/0-0-0-72953) requires one apartment with at least 90% of the old space. That means **at least 3,600 square feet**.
- [The neighborhood rule](https://codelibrary.amlegal.com/codes/san_francisco/latest/sf_planning/0-0-0-65648) caps a new apartment at **3,000 square feet**.

No size meets both. Splitting the space in two still leaves the old home without a comparable replacement. The replacement rule says it applies despite other laws. Whether that displaces the cap matters for an actual application.

[Try a size](https://maraalexeev.github.io/sf-zoning/#replacement) · [Check the assumptions and exceptions](https://maraalexeev.github.io/sf-zoning/findings.html#replacement) · [Reproduce the calculations](research/limits/README.md)

Two variations show the same problem at different scales. In [one four-home project](https://maraalexeev.github.io/sf-zoning/findings.html#two-large), two replacements need the single exception for a large apartment. In [an all-single-room building](https://maraalexeev.github.io/sf-zoning/findings.html#studio), even a small studio needs ten more square feet than any unit can have.

## Affordable housing

- [One affordable apartment across two floors](https://maraalexeev.github.io/sf-zoning/findings.html#fractions). An exact split can demand half an apartment on each floor.
- [Two apartments and 780 possible pairs](https://maraalexeev.github.io/sf-zoning/findings.html#pairs). Every pair misses at least one exact target in a constructed example, even though all targets are whole numbers.
- [An ownership-only floor that needs a rental](https://maraalexeev.github.io/sf-zoning/findings.html#rentals). Changing where two rentals go resolves the conflict in this layout.

These examples assume the standard on-site affordable housing option and exact distribution. Different layouts, compliance options or interpretations may resolve them. The [full analysis](https://maraalexeev.github.io/sf-zoning/findings.html) explains the assumptions, sources and possible fixes.

The earlier [permit study](https://maraalexeev.github.io/sf-zoning/permits.html) compares six real decisions with the written code. [Case notes](research/README.md) and [permit records](research/Cases.csv) distinguish discrepancies in documents from conflicts in the law.

## Check the math

Lean checks the logical arguments. Z3 independently searches for solutions. The new tests also enumerate all 16 rear-yard placement patterns and all 780 apartment pairs. A proof establishes what follows from the translated rules. It cannot decide how a court or planner should interpret them.

| Study | Lean proofs | Python checks | Results |
| --- | --- | --- | --- |
| Fourth home and affordable housing | [13 proofs](research/conflicts/Conflicts.lean) | [16 Z3 checks and enumeration](research/conflicts/check.py) | [Log](research/conflicts/verification.txt) |
| Child-care apartments | [6 proofs](research/childcare/Childcare.lean) | [8 Z3 checks](research/childcare/check.py) | [Log](research/childcare/verification.txt) |
| Forest Hill and replacement apartments | [10 proofs](research/limits/Further.lean) | [18 Z3 checks and parcel calculations](research/limits/check.py) | [Log](research/limits/verification.txt) |
| Earlier zoning and parcel study | [19 proofs](Zoning.lean) | [48 Z3 checks](audit.py) | [Log](verification.txt) |

With Elan installed, run these commands from the repository root. The pinned Lean toolchain uses only the standard library.

```sh
lean -DwarningAsError=true research/conflicts/Conflicts.lean
lean -DwarningAsError=true research/childcare/Childcare.lean
lean -DwarningAsError=true research/limits/Further.lean
lean -DwarningAsError=true Zoning.lean
```

To reproduce all four sets of solver checks and refresh the logs, run the following commands with Python 3. The scripts also run Lean and check the proof dependencies.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python research/conflicts/check.py
.venv/bin/python research/childcare/check.py
.venv/bin/python research/limits/check.py
.venv/bin/python audit.py
```

GitHub Pages serves the [static website](docs/index.html) from `docs/` on `main`. No build step is needed.

Independent research, December 7, 2026. The reference edition is San Francisco Planning Code 2026 S-97. The examples do not determine permit eligibility or estimate how often conflicts arise.

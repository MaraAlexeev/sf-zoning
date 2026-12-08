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

## More findings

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
| Earlier zoning and parcel study | [19 proofs](Zoning.lean) | [48 Z3 checks](audit.py) | [Log](verification.txt) |

With Elan installed, run these commands from the repository root. The pinned Lean toolchain uses only the standard library.

```sh
lean -DwarningAsError=true research/conflicts/Conflicts.lean
lean -DwarningAsError=true Zoning.lean
```

To reproduce both sets of solver checks and refresh the logs, run the following commands with Python 3. The scripts also run Lean and check the proof dependencies.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python research/conflicts/check.py
.venv/bin/python audit.py
```

GitHub Pages serves the [static website](docs/index.html) from `docs/` on `main`. No build step is needed.

Independent research, December 7, 2026. The reference edition is San Francisco Planning Code 2026 S-97. The examples do not determine permit eligibility or estimate how often conflicts arise.

# San Francisco zoning, checked against real decisions

**[Read the one-page study](https://maraalexeev.github.io/sf-zoning/)**

At 875 Francisco Street, an early plan review mentions a 10-foot cap. The signed decision calls 12 feet the required minimum. Under our reading of the ordinary two-neighbor rule, no measurements produce that answer. We have yet to establish which calculation the city used.

We compared six Planning cases with selected provisions of the San Francisco Planning Code. The study distinguishes a disagreement between records, an exception granted to a project, and a contradiction in a rule. We have not established a contradiction in the law or an erroneous permit.

- [Case notes, city records and assumptions](research/README.md)
- [Six case outcomes and associated permits](research/Cases.csv)
- [Lean definitions and proofs](Zoning.lean) and [independent Z3 checks](audit.py)
- [Verification results](verification.txt)

## Reproduce the checks

With Elan installed, run these commands from the repository root. The project pins Lean in `lean-toolchain` and uses only its standard library.

```sh
lean -DwarningAsError=true Zoning.lean
```

For the additional solver checks, install the Python dependency in a virtual environment and run the audit. It also runs Lean, checks the reported proof dependencies, and refreshes `verification.txt`.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python audit.py
```

The four case comparisons are at the end of the Lean file. The remaining proofs explore what happens at the boundaries of selected yard, lot and open-space rules. Each result depends on its encoded assumptions. The code does not determine which law governs a particular application.

The [website](docs/index.html) is static HTML, CSS and a small block-count calculator. GitHub Pages serves `docs/` from `main`.

Independent research, December 7, 2026. The reference edition is 2026 S-97. This is a small, deliberately selected sample and does not estimate the frequency of errors. Check the law in effect for each project before relying on any result.

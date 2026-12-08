# When the minimum exceeds the maximum

[Try the home counts](https://maraalexeev.github.io/sf-zoning/#forest) · [Try the apartment sizes](https://maraalexeev.github.io/sf-zoning/#replacement) · [Read the law and exceptions](https://maraalexeev.github.io/sf-zoning/findings.html#forest)

The properties are real. The rebuilds are hypothetical. The checks ask whether the stated rules can hold together. A different interpretation, exception or project can change the answer.

## Reproduce the checks

Follow the [repository setup](../../README.md#check-the-math). From the repository root run `lean -DwarningAsError=true research/limits/Further.lean` for the proofs or `.venv/bin/python research/limits/check.py` for the full check. The latter verifies proof dependencies, runs Z3, and regenerates [the log](verification.txt) and [the parcel table](block2856.csv) from the included snapshots. No live data requests are needed.

- [Lean](Further.lean) proves the cutoff of 3,921 whole square feet for the Tier 3 minimum to exceed four. The proof lets separately permitted accessory apartments count toward the minimum only. Two could close the gap at 33 Marcela if allowed.
- [Z3](check.py) tests sizes as real numbers, so fractional square feet cannot rescue an impossible example. For four apartments it tries every assignment of two distinct replacement homes.
- The size tests assume ordinary private living space counts toward the applicable area cap. The numerical checks cannot decide legal priority.

## Sources for block 2856

The table lists counts from two to four that satisfy both numerical conditions without accessory apartments. The screen omits the three street junctions. It uses straight-line distances as an estimate and assumes a full residential rebuild. Confirm official boundaries, site eligibility and project history before applying the result to a permit.

parcels.json contains selected fields for block 2856 from the October 2026 DataSF parcel snapshot. roll.json contains the 2025 assessor areas. [City parcel records](https://data.sf.gov/resource/acdm-wktn.json?block_num=2856&active=true) [Assessor lot areas](https://data.sf.gov/resource/wv5m-vpq2.json?%24select=parcel_number,lot_area,closed_roll_year&block=2856&closed_roll_year=2025&%24order=parcel_number)

The assessor map shows the street junctions omitted from the screen. [Block 2856 map](https://sfplanninggis.org/BlockBooks/AssessorBlock2856.pdf)

The stop coordinates in check.py come from the SFMTA stop map. [Forest Hill Station](https://www.sfmta.com/stops/forest-hill-station-15730)

within.json records the SF Planning district containing the search rectangle. [Special district boundary query](https://sfplanninggis.org/arcgiswa/rest/services/PlanningData/MapServer/4/query?geometry=-122.46095,37.7478,-122.4598,37.7491&geometryType=esriGeometryEnvelope&inSR=4326&spatialRel=esriSpatialRelWithin&outFields=name&returnGeometry=false&f=json)

marcela.json records the parcel, zoning, special district and height district at the center of 33 Marcela. A map screen cannot establish permit eligibility. [Zoning at 33 Marcela Avenue](https://sfplanninggis.org/arcgiswa/rest/services/PlanningData/MapServer/identify?geometry=-122.4604587,37.7483326&geometryType=esriGeometryPoint&sr=4326&layers=all:3,4,5,23&mapExtent=-122.462,37.746,-122.458,37.75&imageDisplay=800,800,96&tolerance=0&returnGeometry=false&f=json)

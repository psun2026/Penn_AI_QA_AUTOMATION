# Generate Test Scaffold

Purpose: generate pytest skeleton files from Gherkin feature files.

Inputs:

- Feature files under `data/scenarios/`.
- Generator script: `scripts/generate_from_bdd.py`.

Outputs:

- Pytest files under `tests/<domain>/test_<domain>.py`.

Preview generated code without writing files:

```powershell
python scripts\generate_from_bdd.py --dry-run
```

Generate from all feature files:

```powershell
python scripts\generate_from_bdd.py
```

Generate from one feature file:

```powershell
python scripts\generate_from_bdd.py --input data\scenarios\transactions.feature
```

Overwrite only TODO scaffold files:

```powershell
python scripts\generate_from_bdd.py --overwrite
```

Force replacement of implemented tests:

```powershell
python scripts\generate_from_bdd.py --force
```

Guardrails:

- Use `--dry-run` before writing when existing tests contain implementation.
- Use `--force` only when intentionally replacing implemented code.
- After generation, implement scenario steps through flow fixtures instead of direct page calls.
- Keep assertion values in `data/*.csv` `expected_*` columns; generated tests should only orchestrate steps.

Future skill target:

- Read `data/scenarios/*.feature`, generate or update pytest skeletons, then report which tests still need implementation.

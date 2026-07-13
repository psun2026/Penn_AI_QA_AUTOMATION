# Generate Feature And Data

Purpose: create or update the user-maintained inputs that drive the automation
framework.

Inputs:

- Product behavior or acceptance criteria.
- Existing feature files under `data/scenarios/`.
- Existing CSV data under `data/`.

Outputs:

- Updated `.feature` files under `data/scenarios/`.
- Updated CSV rows under `data/`.

Procedure:

1. Add or update a feature file in `data/scenarios/<domain>.feature`.
2. Write scenario names as stable business outcomes, not implementation steps.
3. Use tags such as `@p0`, `@android`, and `@negative` when they affect execution or reporting.
4. Add or update CSV rows in the matching data file under `data/`.
5. Make `case_id` descriptive enough to identify the pytest parameter.
6. Keep action input fields and `expected_*` assertion fields aligned with fixture and flow expectations.
7. Put user-maintained assertions in CSV, not in tests:

| Column | Use |
| --- | --- |
| `expected_transaction_values` | Pipe-separated values expected in the transaction list |
| `expected_monthly_total` | Amount text expected in the dashboard monthly total |
| `expected_validation_messages` | Pipe-separated alternative validation messages; any one can satisfy the assertion |
| `expected_category_values` | Pipe-separated values expected in the category list |

8. Use `|` when one assertion needs multiple visible values, for example `5.00|Automation Food|BDD test`.
9. Leave a CSV expectation blank only when that scenario does not perform that assertion.
10. Run collection after scaffold or test updates:

```powershell
python -m pytest tests --collect-only -q
```

Quality checks:

- Every scenario has clear Given/When/Then steps.
- Every generated or implemented parametrized test has matching CSV data.
- Every Then/And assertion step has a matching user-maintained `expected_*` CSV value unless it is purely navigational.
- Scenario text avoids page locators, widget names, and low-level automation details.

Future skill target:

- Given a new business scenario, update `data/scenarios/*.feature` and propose matching CSV rows, including `expected_*` assertion columns.

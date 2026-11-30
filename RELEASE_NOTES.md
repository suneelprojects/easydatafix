# EazyDataFix 2.2.0 Release Notes

Released 1 December 2026.

Version 2.2.0 adds opt-in English whole-number words to numeric recipe columns.
Digits, configured currency text and written forms such as `forty thousand`
can become the same numeric value. Known typos need explicit, reviewable mappings.

## Install

```bash
pip install --upgrade eazydatafix==2.2.0
```

## Example

```python
import eazydatafix as edf

rule = edf.ColumnRule(
    dtype="integer",
    number_words="en",
    currency_symbols=("₹",),
    category_mapping={"fourthy thousabd": "forty thousand"},
    on_error="quarantine",
)
recipe = edf.PipelineRecipe(columns={"amount": rule}, detailed_audit=True)
pipeline = edf.Pipeline(recipe)
plan = pipeline.preview("amounts.csv")
print(plan.result.report())
# Apply only after reviewing the preview.
result = pipeline.apply("amounts.csv", plan)
```

`40000`, `₹40,000`, `forty thousand` and the explicitly mapped `fourthy thousabd`
become `40000`. Unknown typos retain source-value evidence and follow the
configured reject, preserve or quarantine policy. Existing preview/apply,
before/after audits, JSON/YAML replay and CLI workflows are reused.

## Scope and compatibility

- Disabled by default; existing recipe inputs and convenience APIs keep their behaviour.
- English cardinal whole numbers, descending short-scale groups through quintillion,
  tens-unit hyphens, British “and”, and leading minus/negative are supported.
- Lakh/crore, decimal words, ordinals, mixed digit-word forms and fuzzy typo
  correction are not supported. Existing integer limits and float semantics apply.
- No new dependencies. The lighter base install from 2.1.0 is retained.
- Recipes saved by 2.2.0 include the new field and need 2.2.0 or later to load.

Run `python examples/number_words_pipeline.py` from a checkout for a synthetic demo.
See [the recipe guide](docs/pipeline_recipes.md#english-number-words) and
[migration notes](MIGRATION_GUIDE.md).

---

# EazyDataFix 2.1.0 Release Notes

Version 2.1.0 is a packaging, documentation, and examples release. The v2
recipe API and existing v1 convenience APIs are unchanged.

The base install is now lighter: `pip install eazydatafix` no longer includes
`matplotlib` or `reportlab`. Plotting and PDF reports use the optional
`reports` extra. A Colab quickstart notebook and a Power BI sales example are
included, and the PyPI listing now describes pandas, CSV/Excel cleaning,
Power BI exports, and Indian ₹ / day-first date handling.

## Install

```bash
pip install --upgrade eazydatafix==2.1.0
```

Optional extras:

```bash
pip install "eazydatafix[reports]==2.1.0"
pip install "eazydatafix[yaml]==2.1.0"
pip install "eazydatafix[all]==2.1.0"
```

`eazydatafix[all]` installs `reports` together with `ml`, `openai`, `parquet`,
and `yaml`. It does not install development tools.

## Packaging

- `matplotlib` and `reportlab` moved from the base install to `eazydatafix[reports]`.
- `AssessmentReport.to_pdf(...)` and Agentic EDA PNG charts raise `ImportError`
  with that install command when the extra is missing.
- Profiling, controlled cleaning, recipes, and the Analysis Ready, ML Ready,
  and Power BI Ready workflows do not need the extra. HTML, JSON, Markdown,
  CSV, and Excel assessment reports still work without it.
- An Agentic EDA export that recommends charts does need `reports`, because
  chart generation runs before the report files are written.

## Examples and documentation

- `notebooks/quickstart.ipynb` installs the package and walks through profile,
  preview, apply, save, and replay.
- `examples/power_bi_ready/` is a messy sales file, a saved Power BI recipe,
  and a script that exports typed tables, a date dimension, and a change log.
- README and PyPI metadata now emphasize pandas, CSV/Excel cleaning, Power BI
  exports, and Indian ₹ / day-first date handling.

See [MIGRATION_GUIDE.md](MIGRATION_GUIDE.md) for the 2.1 packaging note.

---

# EazyDataFix 2.0.0 Release Notes

Version 2.0.0 adds versioned preparation recipes, explicit column conversion,
preview/apply review plans, transformation evidence, reusable ML inference
artifacts and recipe-enabled command-line workflows. Existing v1 APIs retain
their defaults and return types.

Install with `pip install --upgrade eazydatafix==2.0.0`.
For YAML recipes use `pip install 'eazydatafix[yaml]==2.0.0'`.

## New features

- Versioned JSON/YAML recipes with strict schema validation and no executable config.
- Declared string, integer, number, boolean, date and category conversions.
- Explicit numeric separators, currency tokens, date formats and category mappings.
- Preserve, reject or quarantine invalid conversions with source-value evidence.
- Preview, select stages and apply with source, recipe and output integrity checks.
- Transformation counts, dtype changes, bounded examples and optional detailed audits.
- Common reports and gated data exports across Analysis Ready, ML Ready and Power BI Ready.
- Recipe-bound ML inference artifacts using training-fitted preprocessing parameters.
- Multi-table Power BI recipes with existing key, relationship and date-table validation.
- CLI recipe previews, named tables, exports and readiness exit codes.
- CSV/Excel token preservation and duplicate-heading validation before inference.

Existing profiling, assessment, cleaning, contracts, EDA, reporting and v1 readiness
APIs remain available. See [MIGRATION_GUIDE.md](MIGRATION_GUIDE.md) for adoption guidance.

See [the recipe guide](docs/pipeline_recipes.md) for runnable examples, compatibility
and scope. Browser Studio integration, streaming, SQL connectors and persistent
cross-process approval plans remain future work. Review plans currently live in
the Python process; recipes and ML artifacts can be saved and reloaded.

---

# EazyDataFix 1.4.1 Release Notes

EazyDataFix 1.4.1 is a maintenance release for reproducible source packages
and clean development installs. The Analysis Ready, ML Ready, and Power BI
Ready public APIs remain unchanged from 1.4.0.

## Reliability and packaging

- Source distributions include `employees.csv` and every Python/CSV test
  fixture required to run the packaged test suite.
- The new `dev` extra installs pytest, Ruff, Black, build, and Twine.
- The deprecated pandas categorical dtype check now uses `CategoricalDtype`.
- Python 3.10, 3.11, 3.12, and 3.13 remain supported.

## Install

```bash
pip install eazydatafix==1.4.1
```

Optional integrations:

```bash
pip install "eazydatafix[ml]==1.4.1"
pip install "eazydatafix[parquet]==1.4.1"
```

---

# EazyDataFix 1.4.0 Release Notes

EazyDataFix 1.4.0 is the transformation-first release. It turns the stable v1
data-quality foundation into explicit Analysis Ready, ML Ready, and Power BI
Ready workflows while preserving existing public APIs.

## Analysis Ready

- Composes assessment, controlled cleaning, preparation, and validation.
- Returns before/after scores, changes, warnings, and readiness diagnostics.
- Detects constant, nearly empty, invalid, and inconsistent category fields.
- Supports opt-in date-part derivation and non-destructive outlier flags.
- Preserves the existing `analysis_ready(...)` DataFrame return contract.

## ML Ready

- Requires an explicit supervised target and splits data before fitting learned
  transformations.
- Fits numeric/categorical imputation, encoding, and optional scaling using
  training rows only.
- Detects identifiers, constant fields, high cardinality, unsupported dates,
  target leakage, class imbalance, and unseen test categories.
- Produces reusable JSON preprocessing artifacts with optional scikit-learn
  interoperability through the `ml` extra.
- Never trains, ranks, predicts with, or evaluates a machine-learning model.

## Power BI Ready

- Accepts a single dataset or an ordered mapping of model tables.
- Produces collision-free Power BI field names and compatible field types.
- Flattens record-valued fields and safely serializes repeating collections.
- Validates candidate keys, relationship fields and types, cardinality, and
  orphan keys.
- Optionally generates a continuous canonical date table with fiscal fields.
- Exports CSV, Excel, and optional Parquet tables with a deterministic JSON
  readiness report.
- Does not generate `.pbix` files, dashboards, visuals, or DAX measures.

## Transformation and compatibility

- Numeric text, currency, percentage, boolean, and date conversion now runs
  through the controlled cleaning pipeline with confidence thresholds.
- Identifier, email, phone, and leading-zero values remain protected.
- Caller-owned DataFrames remain unchanged across the readiness workflows.
- The public Python and CLI APIs remain backward compatible with v1.0.0.
- Python 3.10, 3.11, 3.12, and 3.13 are supported.

## Install

```bash
pip install eazydatafix==1.4.0
```

Optional integrations:

```bash
pip install "eazydatafix[ml]==1.4.0"
pip install "eazydatafix[parquet]==1.4.0"
```

See [MIGRATION_GUIDE.md](MIGRATION_GUIDE.md) for the stable v1 compatibility
contract.

---

# EazyDataFix 1.0.0 Release Notes

EazyDataFix 1.0.0 stabilizes the public API while preserving every v0.5.0
workflow. It adds controlled cleaning, feature-readiness reports, data
contracts, and a production CLI without introducing an LLM requirement.

## Stable workflows

- `edf.run(...)` composes profile, assessment, controlled cleaning, and EDA.
- Dry-run cleaning, column rules, and before/after change records make fixes
  auditable.
- `edf.prepare_with_report(...)` provides deterministic preparation details.
- `edf.infer_schema(...)` and `edf.validate_contract(...)` give pipelines
  explicit schema and quality pass/fail results.
- The `edf` CLI supports JSON/YAML configuration, batch processing, logs, and
  deterministic exit codes.

See [MIGRATION_GUIDE.md](MIGRATION_GUIDE.md) for compatibility guidance.

---

# EazyDataFix 0.5.0 Release Notes

EazyDataFix 0.5.0 adds optional, evidence-cited AI narratives to completed
deterministic Agentic EDA workflows. Calculated metrics remain authoritative,
existing non-AI workflows remain unchanged, and no API key or AI dependency is
required unless the narrative feature is used.

## Optional grounded AI narratives

`edf.generate_agentic_eda_narrative(...)` converts a completed
`AgenticEDAResult` into a concise, business-facing narrative. Providers receive
an immutable compact evidence brief rather than the raw dataset, and every
claim must cite evidence IDs supplied by EazyDataFix.

```python
import eazydatafix as edf
from eazydatafix.narratives import OpenAINarrativeProvider

workflow = edf.run_agentic_eda("employees.csv")
provider = OpenAINarrativeProvider(model="your-openai-model")

narrative = edf.generate_agentic_eda_narrative(workflow, provider)

report = edf.export_agentic_eda_report(
    workflow,
    output_dir="eda-report",
    formats=["html", "json", "markdown"],
    narrative=narrative,
)
```

The narrative layer is provider-neutral. The built-in OpenAI Responses API
adapter is optional and installed through the `openai` extra.

## Grounding and integrity guardrails

- Every claim must cite supplied deterministic evidence.
- Unknown, duplicate, missing, or malformed citations are rejected.
- Invented numbers, unsupported causal language, and insufficient lexical
  support are rejected before a narrative result is returned.
- Evidence is immutable while a provider runs.
- A SHA-256 workflow fingerprint prevents a narrative generated for one
  workflow from being attached to another.
- HTML and Markdown reports include an evidence-reference section for human
  review.

These checks are deterministic guardrails, not proof that AI-written text is
semantically true. Narratives should still be reviewed before they are used for
decisions.

## Compatibility

- Python 3.10, 3.11, 3.12, and 3.13 are supported.
- No existing public APIs were removed or renamed.
- Deterministic EDA, reporting, notebook export, and approval checkpoints do
  not require an LLM or API key.
- Narrative generation does not rerun or modify the deterministic workflow.
- Caller-owned DataFrames remain unmodified.

## Install

```bash
pip install eazydatafix==0.5.0
```

Install the optional OpenAI adapter with:

```bash
pip install "eazydatafix[openai]==0.5.0"
```

Parquet support remains optional:

```bash
pip install "eazydatafix[parquet]==0.5.0"
```

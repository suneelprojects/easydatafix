"""Preview English amount words and explicit typo mappings without changing input."""

import pandas as pd

import eazydatafix as edf


def main() -> None:
    """Show successful conversions, before/after evidence and an unknown typo."""
    source = pd.DataFrame(
        {
            "record_id": ["A", "B", "C", "D", "E"],
            "amount": [40000, "₹40,000", "forty thousand", "fourthy thousabd", "fourty thosand"],
        }
    )
    recipe = edf.PipelineRecipe(
        name="reviewed_number_words",
        detailed_audit=True,
        columns={
            "amount": edf.ColumnRule(
                dtype="integer",
                number_words="en",
                currency_symbols=("₹",),
                category_mapping={"fourthy thousabd": "forty thousand"},
                on_error="quarantine",
            )
        },
    )
    pipeline = edf.Pipeline(recipe)
    plan = pipeline.preview(source)
    print("Proposed output:")
    print(plan.result.dataset.to_string(index=False))
    print("Unrecognised source rows:")
    print(plan.result.rejected_rows["data"].to_string(index=False))
    print("Review evidence:")
    print(plan.result.report())
    # In an interactive application, ask the reviewer to approve this plan first.
    result = pipeline.apply(source, plan)
    print("Applied output:")
    print(result.dataset.to_string(index=False))


if __name__ == "__main__":
    main()

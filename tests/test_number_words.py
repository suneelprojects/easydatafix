"""Opt-in cardinal parsing, approved corrections and existing pipeline evidence."""

from dataclasses import replace

import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

import eazydatafix as edf
from eazydatafix.cli import main
from eazydatafix.pipeline.conversion import ExplicitConverter
from eazydatafix.pipeline.number_words import parse_english_integer


@pytest.mark.parametrize(
    "text,expected",
    [
        ("zero", 0),
        ("negative zero", 0),
        ("one", 1),
        ("nineteen", 19),
        ("twenty-one", 21),
        ("NINETY NINE", 99),
        ("one hundred", 100),
        ("one hundred and five", 105),
        ("nine hundred ninety-nine", 999),
        ("forty thousand", 40000),
        ("  forty\tthousand  ", 40000),
        ("minus forty thousand", -40000),
        ("one thousand and one", 1001),
        ("one thousand one hundred and one", 1101),
        ("one million two hundred thirty-four thousand five hundred sixty-seven", 1234567),
        ("two billion three million four thousand five", 2003004005),
        ("one trillion", 10**12),
        ("one quadrillion", 10**15),
        ("nine quintillion", 9 * 10**18),
    ],
)
def test_english_cardinal_grammar(text, expected):
    assert parse_english_integer(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "",
        "minus",
        "and one",
        "one and",
        "one two",
        "twenty ten",
        "zero one",
        "one zero",
        "one hundred zero",
        "hundred",
        "hundred one",
        "ten hundred",
        "one hundred hundred",
        "one hundred and",
        "one thousand thousand",
        "one thousand one million",
        "one million and one thousand",
        "one thousand zero",
        "one thousand and",
        "forty thousabd",
        "fourthy thousand",
        "forty,thousand",
        "twenty--one",
        "one-hundred",
        "twenty-one-two",
        "forty thousand rupees",
        "about forty thousand",
        "forty thousand only",
        "forty thousand or fifty thousand",
        "four point five",
        "one lakh",
        "one crore",
        "40 thousand",
        "₹forty thousand",
        "forty thousand%",
        "one; DROP TABLE",
        "one " * 200,
    ],
)
def test_unknown_or_ambiguous_phrases_are_not_guessed(text):
    assert parse_english_integer(text) is None


@pytest.mark.parametrize("dtype", ["integer", "number"])
def test_mixed_amounts_require_explicit_typo_mapping(dtype):
    source = pd.Series([40000, "₹40,000", "forty thousand", "fourthy thousabd", None])
    rule = edf.ColumnRule(
        dtype=dtype,
        number_words="en",
        currency_symbols=("₹",),
        category_mapping={"fourthy thousabd": "forty thousand"},
    )
    result = ExplicitConverter.convert(source, rule)
    assert not result.invalid.any()
    assert result.values.iloc[:4].tolist() == [40000] * 4
    assert pd.isna(result.values.iloc[4])
    assert result.values.equals(ExplicitConverter.convert(result.values, rule).values)
    unmapped = ExplicitConverter.convert(source, replace(rule, category_mapping={}))
    assert unmapped.invalid.tolist() == [False, False, False, True, False]
    disabled = ExplicitConverter.convert(source, replace(rule, number_words=None))
    assert disabled.invalid.tolist() == [False, False, True, True, False]


def test_percent_currency_and_declared_separators_compose():
    rule = edf.ColumnRule(
        dtype="number",
        number_words="en",
        percentage=True,
        currency_symbols=("₹",),
        decimal_separator=",",
        thousands_separator=".",
    )
    result = ExplicitConverter.convert(
        pd.Series(["twenty-five%", "₹forty thousand", "1.234,50", "0,25", None]), rule
    )
    assert not result.invalid.any()
    assert result.values.iloc[:4].tolist() == [0.25, 40000, 1234.5, 0.25]


def test_integer_words_keep_exactness_and_overflow_policy():
    source = pd.Series(
        [
            "nine quadrillion seven trillion one hundred ninety-nine billion two hundred "
            "fifty-four million seven hundred forty thousand nine hundred ninety-three",
            "ten quintillion",
            "negative ten quintillion",
        ]
    )
    result = ExplicitConverter.convert(source, edf.ColumnRule(dtype="integer", number_words="en"))
    assert result.values.iloc[0] == 9007199254740993
    assert result.invalid.tolist() == [False, True, True]


@pytest.mark.parametrize(
    "kwargs",
    [
        {"number_words": True, "dtype": "number"},
        {"number_words": "en-IN", "dtype": "integer"},
        {"number_words": "en"},
        {"number_words": "en", "dtype": "string"},
        {"number_words": "en", "dtype": "boolean"},
    ],
)
def test_invalid_word_rules_fail_at_configuration(kwargs):
    with pytest.raises((ValueError, TypeError)):
        edf.ColumnRule(**kwargs)


def _recipe(policy="reject"):
    return edf.PipelineRecipe(
        columns={
            "amount": edf.ColumnRule(
                dtype="integer",
                number_words="en",
                currency_symbols=("₹",),
                on_error=policy,
                category_mapping={"fourthy thousabd": "forty thousand"},
            )
        },
        detailed_audit=True,
    )


def test_review_apply_replay_and_before_after_evidence():
    source = pd.DataFrame(
        {
            "id": ["A", "B", "C", "D"],
            "amount": ["40000", "₹40,000", "forty thousand", "fourthy thousabd"],
        }
    )
    original = source.copy(deep=True)
    pipeline = edf.Pipeline(_recipe())
    plan = pipeline.preview(source)
    assert plan.result.is_ready
    result = pipeline.apply(source, plan)
    assert result.dataset.amount.tolist() == [40000] * 4
    assert_frame_equal(source, original)
    assert_frame_equal(plan.result.dataset, result.dataset)
    assert_frame_equal(result.dataset, pipeline.run(result.dataset).dataset)
    audit = next(change for change in result.changes if change.step == "column:amount")
    assert any(
        item["before"] == "fourthy thousabd" and item["after"] == 40000 for item in audit.details
    )


@pytest.mark.parametrize("policy", ["reject", "preserve", "quarantine"])
def test_unmapped_typos_keep_original_failure_evidence(policy):
    source = pd.DataFrame(
        {
            "record_id": ["A", "B", "C"],
            "amount": ["forty thousand", "fourty thousand", "₹40,000"],
        }
    )
    result = edf.Pipeline(_recipe(policy)).run(source)
    issue = next(item for item in result.issues if item.code == "conversion_failed")
    assert issue.count == 1
    assert issue.samples[0]["value"] == "fourty thousand"
    assert issue.samples[0]["row_position"] == 1
    if policy == "quarantine":
        assert result.dataset.amount.tolist() == [40000, 40000]
        assert result.rejected_rows["data"].amount.tolist() == ["fourty thousand"]
    else:
        assert result.dataset.amount.tolist() == source.amount.tolist()
    if policy == "reject":
        assert not result.is_ready


@pytest.mark.parametrize("suffix", ["json", "yaml"])
def test_recipe_serialization_and_cli(tmp_path, suffix):
    path = tmp_path / f"recipe.{suffix}"
    recipe = _recipe()
    recipe.save(path)
    loaded = edf.PipelineRecipe.load(path)
    assert loaded == recipe
    source = tmp_path / "amounts.csv"
    pd.DataFrame({"amount": ["forty thousand", "₹40,000", "fourthy thousabd"]}).to_csv(
        source, index=False
    )
    output = tmp_path / "output"
    assert main([str(source), "--recipe", str(path), "--export-dir", str(output)]) == 0
    assert list(output.rglob("*.csv"))

import pandas as pd
import pytest

from generate_dataset import COLUMNS, SCENARIOS, generate


def test_columns_and_files(tmp_path):
    table = generate(40, tmp_path, "base", seed=7, workers=1)
    assert list(table.columns) == COLUMNS
    assert len(table) == 40
    assert all((tmp_path / "images" / name).exists() for name in table["filename"])
    assert table.isna().sum().sum() == 0


def test_determinism(tmp_path):
    first = generate(30, tmp_path / "a", "mild", seed=3, workers=1)
    second = generate(30, tmp_path / "b", "mild", seed=3, workers=1)
    pd.testing.assert_frame_equal(first, second)


def test_label_stage_consistency(tmp_path):
    table = generate(200, tmp_path, "base", seed=11, workers=1)
    assert (table.loc[table["label"] == 0, "tumor_stage"] == 0).all()
    assert table.loc[table["label"] == 1, "tumor_stage"].between(1, 4).all()


@pytest.mark.parametrize("scenario", sorted(SCENARIOS))
def test_every_scenario_runs(tmp_path, scenario):
    assert len(generate(10, tmp_path, scenario, seed=5, workers=1)) == 10


def test_unknown_scenario(tmp_path):
    with pytest.raises(ValueError):
        generate(5, tmp_path, "extreme", workers=1)

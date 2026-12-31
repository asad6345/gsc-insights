from pathlib import Path

import pytest

from gsc_insights import cannibalization, low_ctr, read_rows, striking_distance, write_report

SAMPLE = Path(__file__).parents[1] / "examples" / "sample.csv"


@pytest.fixture
def rows():
    return read_rows(SAMPLE)


def test_numbers(rows):
    assert rows[0]["impressions"] == 2000
    assert rows[0]["ctr"] == pytest.approx(0.02)


def test_striking_distance(rows):
    assert [r["query"] for r in striking_distance(rows, 700)] == [
        "technical seo audit", "technical seo checklist"]


def test_low_ctr(rows):
    found = low_ctr(rows, 100)
    assert [r["query"] for r in found] == ["crawl budget"]
    assert found[0]["missed_clicks"] == 75


def test_cannibalization(rows):
    assert {r["page"] for r in cannibalization(rows, 100)} == {
        "https://example.com/checklist", "https://example.com/blog/checklist"}


def test_export_without_pages(tmp_path):
    f = tmp_path / "q.csv"
    f.write_text("Top queries,Clicks,Impressions,CTR,Position\nseo,1,10,10%,5\n")
    rows = read_rows(f)
    assert cannibalization(rows, 1) == []
    write_report({"x": rows}, tmp_path / "out.csv")


def test_missing_column(tmp_path):
    f = tmp_path / "q.csv"
    f.write_text("Query,Clicks\nseo,1\n")
    with pytest.raises(ValueError):
        read_rows(f)


from src.csv_reader import read_csv_records


def test_read_valid_csv(tmp_path):

    csv_file = tmp_path / "test.csv"

    csv_file.write_text(
        "resource,metric_name,collected_at,value\n"
        "Router1,CPU Usage,2026-12-24T10:00:00+00:00,45.5\n",
        encoding="utf-8"
    )

    records = list(read_csv_records(csv_file))

    assert len(records) == 1
    assert records[0]["resource"] == "Router1"
    assert records[0]["value"] == 45.5


def test_invalid_record_is_skipped(tmp_path):

    csv_file = tmp_path / "test.csv"

    csv_file.write_text(
        "resource,metric_name,collected_at,value\n"
        "Router99,CPU Usage,2026-12-24T10:00:00+00:00,45.5\n",
        encoding="utf-8"
    )

    records = list(read_csv_records(csv_file))

    assert len(records) == 0


def test_missing_csv_file(tmp_path):

    csv_file = tmp_path / "missing.csv"

    try:
        list(read_csv_records(csv_file))
        assert False, "Expected FileNotFoundError"

    except FileNotFoundError:
        assert True


def test_invalid_csv_header(tmp_path):

    csv_file = tmp_path / "wrong.csv"

    csv_file.write_text(
        "device,metric,value\n",
        encoding="utf-8"
    )

    try:
        list(read_csv_records(csv_file))
        assert False, "Expected ValueError"

    except ValueError as error:
        assert "Invalid CSV headers" in str(error)

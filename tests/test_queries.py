import duckdb
import pytest
from scripts.olah_data import ringkas
from src import queries as q


@pytest.fixture
def con(tmp_path):
    obs, st, out = (str(tmp_path / f) for f in ("o.parquet", "s.parquet", "c.parquet"))
    duckdb.sql(f"""COPY (SELECT * FROM (VALUES
        ('A', 'x', TIMESTAMP '2023-01-01', 10.0, 80, 1.0), ('A', 'x', TIMESTAMP '2024-01-01', 12.0, 90, 3.0))
        t(country, station_id, time_utc, temperature_c, relative_humidity_pct, wind_speed_ms)) TO '{obs}'""")
    duckdb.sql(f"COPY (SELECT 'x' station_id, 'Kota' AS name, 0.0 latitude, 0.0 longitude) TO '{st}'")
    ringkas(obs, st, out)
    return q.koneksi(out)


def test_agregasi_per_tahun(con):
    assert q.agregasi(con, ["tahun"], ["A"], (2023, 2024))["suhu"].to_list() == [10.0, 12.0]


def test_filter_kosong(con):
    assert q.agregasi(con, ["tahun"], [], (2023, 2024)).height == 0


def test_evaluasi_model(con):
    assert q.evaluasi_model(con)["rmse_model"][0] == pytest.approx(2.0)

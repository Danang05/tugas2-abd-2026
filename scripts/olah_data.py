"""Ringkas fmichonneau/hourly-weather (GHCNh, ~46 juta baris) menjadi Parquet olahan."""
from pathlib import Path
import duckdb

REPO = "hf://datasets/fmichonneau/hourly-weather@v2026.12/demo"


def ringkas(obs, stasiun, tujuan):
    """Satu baris per stasiun, tahun, bulan, jam, kategori. Jumlah dan kuadrat disimpan agar rata-rata dan RMSE tetap eksak."""
    duckdb.sql(f"""COPY (
        SELECT o.country AS negara, s.name AS stasiun, s.latitude, s.longitude,
            year(time_utc) AS tahun, month(time_utc) AS bulan, hour(time_utc) AS jam,
            CASE WHEN temperature_c < 0 THEN 'Beku (<0)' WHEN temperature_c < 15 THEN 'Dingin (0-15)'
                 WHEN temperature_c < 27 THEN 'Sedang (15-27)' ELSE 'Panas (>=27)' END AS kategori,
            count(*) AS n, sum(temperature_c::DOUBLE) AS suhu_sum, sum(pow(temperature_c::DOUBLE, 2)) AS suhu_sq,
            max(temperature_c::DOUBLE) AS suhu_maks,
            sum(relative_humidity_pct) AS lembap_sum, count(relative_humidity_pct) AS lembap_n,
            sum(wind_speed_ms::DOUBLE) AS angin_sum, count(wind_speed_ms) AS angin_n
        FROM read_parquet('{obs}') o JOIN read_parquet('{stasiun}') s USING (station_id)
        WHERE temperature_c IS NOT NULL
        GROUP BY ALL
    ) TO '{tujuan}' (FORMAT parquet, COMPRESSION zstd)""")


if __name__ == "__main__":
    Path("data").mkdir(exist_ok=True)
    duckdb.sql("SET memory_limit='2GB'")
    ringkas(f"{REPO}/observations/*/*.parquet", f"{REPO}/stations.parquet", "data/cuaca.parquet")
    print(duckdb.sql("SELECT count(*) baris, sum(n) observasi FROM 'data/cuaca.parquet'"))

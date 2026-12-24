"""Kueri DuckDB berparameter untuk dashboard cuaca."""
import duckdb
import polars as pl

GRUP = ["tahun", "bulan", "jam", "negara", "stasiun", "latitude", "longitude", "kategori"]


def _df(hasil):
    ubah = getattr(hasil, "to_arrow_table", None) or hasil.fetch_arrow_table
    return pl.from_arrow(ubah())


def koneksi(sumber: str) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    aman = sumber.replace("'", "''")
    con.execute(f"CREATE TABLE cuaca AS SELECT * FROM read_parquet('{aman}')")
    return con


def agregasi(con, grup: list[str], negara: list[str], tahun: tuple[int, int]):
    """Ringkasan per kombinasi kolom di `grup` (hanya nama yang terdaftar di GRUP)."""
    kolom = ", ".join(GRUP[GRUP.index(g)] for g in grup)
    pilih = kolom + "," if kolom else ""
    akhir = "GROUP BY ALL ORDER BY ALL" if kolom else ""
    return _df(con.execute(f"""SELECT {pilih} CAST(sum(n) AS BIGINT) AS jumlah, sum(suhu_sum) / sum(n) AS suhu,
        max(suhu_maks) AS suhu_maks, sum(lembap_sum) / sum(lembap_n) AS lembap, sum(angin_sum) / sum(angin_n) AS angin
        FROM cuaca WHERE list_contains(?, negara) AND tahun BETWEEN ? AND ? {akhir}""", [negara, *tahun]))


def daftar_negara(con) -> list[str]:
    return [r[0] for r in con.execute("SELECT DISTINCT negara FROM cuaca ORDER BY 1").fetchall()]


def evaluasi_model(con, tahun_uji: int = 2024):
    """Klimatologi (rata-rata stasiun, bulan, jam) vs baseline rata-rata stasiun, diuji pada tahun_uji."""
    return _df(con.execute("""WITH latih AS (SELECT * FROM cuaca WHERE tahun < ?),
        k AS (SELECT negara, stasiun, bulan, jam, sum(suhu_sum) / sum(n) p FROM latih GROUP BY ALL),
        d AS (SELECT negara, stasiun, sum(suhu_sum) / sum(n) p0 FROM latih GROUP BY ALL)
        SELECT negara,
            sqrt(sum(suhu_sq - 2 * p * suhu_sum + n * p * p) / sum(n)) AS rmse_model,
            sqrt(sum(suhu_sq - 2 * p0 * suhu_sum + n * p0 * p0) / sum(n)) AS rmse_baseline
        FROM cuaca JOIN k USING (negara, stasiun, bulan, jam) JOIN d USING (negara, stasiun)
        WHERE tahun = ? GROUP BY negara ORDER BY rmse_model""", [tahun_uji, tahun_uji]))

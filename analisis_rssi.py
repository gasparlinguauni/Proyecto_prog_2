from pathlib import Path
import numpy as np
import pandas as pd

RUTA_CSV_DEFAULT = "espectro.csv"
UMBRAL_DEFECTO_DBM = -85.0


def calcular_estadisticas(potencias: np.ndarray) -> dict[str, float]:
    arr = np.asarray(potencias, dtype=float)
    arr = arr[~np.isnan(arr)]
    if arr.size == 0:
        return {
            "muestras": 0.0,
            "promedio_dbm": np.nan,
            "mediana_dbm": np.nan,
            "desvio_dbm": np.nan,
            "p95_dbm": np.nan,
            "min_dbm": np.nan,
            "max_dbm": np.nan,
            "promedio_lineal_dbm": np.nan,
        }

    potencias_mw = 10.0 ** (arr / 10.0)
    promedio_lineal_dbm = float(10.0 * np.log10(np.mean(potencias_mw)))

    return {
        "muestras": float(arr.size),
        "promedio_dbm": float(np.mean(arr)),
        "mediana_dbm": float(np.median(arr)),
        "desvio_dbm": float(np.std(arr, ddof=1)) if arr.size > 1 else 0.0,
        "p95_dbm": float(np.percentile(arr, 95)),
        "min_dbm": float(np.min(arr)),
        "max_dbm": float(np.max(arr)),
        "promedio_lineal_dbm": promedio_lineal_dbm,
    }


def analizar_csv(
    ruta_csv: str | Path = RUTA_CSV_DEFAULT,
    canales_base: list[str] | None = None,
    frecuencias_base: list[float] | None = None,
    umbral_dbm: float = UMBRAL_DEFECTO_DBM,
    ventana: int = 5,
) -> dict:
    path = Path(ruta_csv)
    if not path.exists():
        raise FileNotFoundError(f"No se encontró el archivo: {path}")

    df = pd.read_csv(path)
    df.columns = [str(c).strip().lower() for c in df.columns]

    requeridas = {"timestamp", "canal", "frecuencia_mhz", "potencia_dbm", "estado_sensor"}
    faltantes = requeridas - set(df.columns)
    if faltantes:
        raise ValueError(
            f"Faltan columnas en espectro.csv: {', '.join(sorted(faltantes))}. "
            f"Columnas encontradas: {list(df.columns)}"
        )

    total_filas = len(df)
    df["canal"] = df["canal"].astype(str).str.strip().str.upper()
    df["estado_sensor"] = df["estado_sensor"].astype(str).str.strip().str.upper()

    pot_str = df["potencia_dbm"].astype(str).str.strip().str.replace(",", ".", regex=False)
    freq_str = df["frecuencia_mhz"].astype(str).str.strip().str.replace(",", ".", regex=False)

    df["potencia_num"] = pd.to_numeric(pot_str, errors="coerce")
    df["frecuencia_num"] = pd.to_numeric(freq_str, errors="coerce")
    df["timestamp_dt"] = pd.to_datetime(df["timestamp"], errors="coerce")

    # 1. Eliminar duplicados
    antes_dup = len(df)
    if df["timestamp_dt"].notna().any():
        df = df.drop_duplicates(subset=["timestamp_dt", "canal"], keep="first")
    else:
        df = df.drop_duplicates(keep="first")
    duplicados_removidos = antes_dup - len(df)

    # 2. Excluir mediciones inválidas: estado != OK, potencia faltante o == -999
    mask_valida = (
        (df["estado_sensor"] == "OK")
        & df["potencia_num"].notna()
        & (df["potencia_num"] != -999.0)
        & df["canal"].notna()
        & (df["canal"] != "")
        & (df["canal"] != "NAN")
    )
    invalidos_removidos = int((~mask_valida).sum())
    df_validos = df[mask_valida].copy()

    if df_validos["timestamp_dt"].notna().any():
        df_validos = df_validos.sort_values(["canal", "timestamp_dt"])

    canales_detectados = sorted(df_validos["canal"].unique().tolist())
    canales = (
        canales_base
        if canales_base and not canales_detectados
        else (canales_detectados if canales_detectados else (canales_base or [f"C{i:02d}" for i in range(1, 13)]))
    )

    frecuencias: list[float] = []
    series: dict[str, np.ndarray] = {}
    estadisticas_canales: dict[str, dict] = {}
    anomalias: list[str] = []

    for idx, canal in enumerate(canales):
        sub = df_validos[df_validos["canal"] == canal]
        serie = sub["potencia_num"].to_numpy(dtype=float)
        series[canal] = serie

        freq_vals = sub["frecuencia_num"].dropna()
        if not freq_vals.empty:
            freq = float(freq_vals.iloc[0])
        elif frecuencias_base and idx < len(frecuencias_base):
            freq = float(frecuencias_base[idx])
        else:
            freq = round(433.100 + 0.100 * idx, 3)
        frecuencias.append(freq)

        stats = calcular_estadisticas(serie)
        if ventana > 1 and len(serie) >= ventana:
            suavizada = np.convolve(serie, np.ones(ventana) / ventana, mode="same")
        else:
            suavizada = serie

        ocupadas = int(np.sum(suavizada > umbral_dbm))
        validas_count = int(len(serie))
        ocupacion_pct = float((ocupadas / validas_count) * 100.0) if validas_count > 0 else 0.0

        obs = "Normal"
        invalidos_canal = int(((df["canal"] == canal) & (~mask_valida)).sum())

        if ocupacion_pct >= 50.0:
            obs = "Ocupación persistente"
            anomalias.append(f"{canal}: ocupación persistente ({ocupacion_pct:.1f}%)")
        elif validas_count > 0 and np.max(serie) > umbral_dbm + 20.0 and ocupacion_pct < 20.0:
            obs = "Picos aislados"
            anomalias.append(f"{canal}: picos aislados (máx {np.max(serie):.1f} dBm)")
        elif invalidos_canal > 0:
            obs = "Mediciones inválidas"

        if invalidos_canal > 0:
            anomalias.append(f"{canal}: mediciones inválidas ({invalidos_canal})")

        stats.update({
            "frecuencia_mhz": freq,
            "validas": validas_count,
            "ocupadas": ocupadas,
            "ocupacion_pct": ocupacion_pct,
            "observacion": obs,
        })
        estadisticas_canales[canal] = stats

    potencias_globales = (
        np.concatenate([series[c] for c in canales if len(series[c]) > 0])
        if any(len(series[c]) > 0 for c in canales)
        else np.array([], dtype=float)
    )

    return {
        "total_filas": total_filas,
        "duplicados_removidos": duplicados_removidos,
        "invalidos_removidos": invalidos_removidos,
        "canales": canales,
        "frecuencias": frecuencias,
        "series": series,
        "potencias": potencias_globales,
        "estadisticas_globales": calcular_estadisticas(potencias_globales),
        "estadisticas_canales": estadisticas_canales,
        "anomalias": anomalias,
    }


def main(ruta_csv: str | Path = RUTA_CSV_DEFAULT) -> None:
    res = analizar_csv(ruta_csv)
    g = res["estadisticas_globales"]
    print(f"Filas leídas        : {res['total_filas']}")
    print(f"Duplicados quitados : {res['duplicados_removidos']}")
    print(f"Inválidos quitados  : {res['invalidos_removidos']}")
    print(f"Válidas totales     : {int(g['muestras'])}")
    print(f"Promedio global     : {g['promedio_dbm']:.2f} dBm")
    for canal in res["canales"]:
        st = res["estadisticas_canales"][canal]
        print(
            f"{canal} ({st['frecuencia_mhz']:.3f} MHz) | "
            f"Válidas: {st['validas']} | "
            f"Prom: {st['promedio_dbm']:.1f} dBm | "
            f"Ocup: {st['ocupacion_pct']:.1f}% | "
            f"{st['observacion']}"
        )
if __name__ == "__main__":
    import sys

    ruta = sys.argv[1] if len(sys.argv) > 1 else RUTA_CSV_DEFAULT
    main(ruta)
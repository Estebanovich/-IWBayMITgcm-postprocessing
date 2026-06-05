"""
regenerar_espectros_psd.py
--------------------------
Genera TODOS los archivos NPZ de series de tiempo + PSD para las
variables de la tesis:

  Eta   → npz_out/{scen}_series.npz           + {scen}_espectros.npz
  W     → npz_out/{scen}_W_W{d}m_series.npz   + {scen}_W_W{d}m_espectros.npz
  Temp  → npz_out/{scen}_Temp_T{d}m_series.npz + {scen}_Temp_T{d}m_espectros.npz
  UV    → npz_out/{scen}_UV_UV{d}m_series.npz  + {scen}_UV_UV{d}m_espectros.npz

Convenciones PSD (Welch/Parseval + Hann):
  Eta  → m² Hz⁻¹       (Espectros.ipynb aplica ×3600 al graficar)
  W    → m² s⁻² cph⁻¹
  Temp → °C² cph⁻¹
  UV rotario CW/CCW → m² s⁻² cph⁻¹

Modos de ejecución:
  python regenerar_espectros_psd.py            # genera TODO desde MNC
  python regenerar_espectros_psd.py --regen    # solo regenera PSD desde series ya guardadas
  python regenerar_espectros_psd.py --vars eta w temp uv  # solo variables indicadas
"""

import argparse
import json
import resource
import sys
from pathlib import Path

# MITgcmutils abre todos los tiles NC con mmap simultáneamente.
# Con 8 tiles × 2 etapas × 2 (bay/nobay) ≈ 40 FDs por escenario;
# el límite por defecto de macOS (256) puede agotarse rápido en entornos conda.
try:
    _soft, _hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    resource.setrlimit(resource.RLIMIT_NOFILE, (min(4096, _hard), _hard))
except Exception:
    pass

import numpy as np
from scipy.signal import detrend, get_window

# ── ruta al directorio de módulos auxiliares ────────────────────────────────
_BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(_BASE))

from MIT_DatProcesW import (
    _close_mnc,
    _concat_time_and_data,
    _get_RC,
    _get_time_from_nc,
    _read_var_concat_3d,
    _select_k_for_depth,
    cargar_datos_mitgcm_etapas,
    get_iwbay_paths,
    make_stations_from_grid,
)

# ══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ══════════════════════════════════════════════════════════════════════════════

NPZ_DIR        = _BASE / "npz_out"
DEPTHS_M       = [110.0, 250.0]
TMIN_HORAS     = 27.0
J_CENTRO       = 315
RADIO          = 50
STAGE_PATTERNS = ("state.0000000000.t*.nc", "state.0000007200.t*.nc")
GRID_PATTERN   = "grid.t*.nc"

# ══════════════════════════════════════════════════════════════════════════════
# PSD HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def compute_psd_welch(signal, dt_s, cph=True):
    """PSD Welch/Parseval con ventana Hann.

    Args:
        signal : array 1-D (anomalía ya calculada)
        dt_s   : intervalo de muestreo en segundos
        cph    : True → var² cph⁻¹ (×3600); False → var² Hz⁻¹

    Returns:
        freq_cph, psd
    """
    N   = len(signal)
    win = get_window("hann", N, fftbins=True)
    U_w = float((win ** 2).sum())
    Y   = np.fft.rfft(detrend(signal, type="linear") * win)
    psd = (np.abs(Y) ** 2) / (U_w * (1.0 / dt_s))
    if cph:
        psd *= 3600.0
    return np.fft.rfftfreq(N, d=dt_s) * 3600.0, psd


def compute_rotary_psd(u, v, dt_s):
    """Espectro rotatorio Welch/Parseval (Hann window).

    Destrende u y v, calcula FFT completa de u + i·v y separa:
      CCW (f > 0)  y  CW (|f|, desde f < 0).

    Returns:
        freq_cph : frecuencias positivas en cph
        psd_ccw  : PSD antihorario  [var² cph⁻¹]
        psd_cw   : PSD horario      [var² cph⁻¹]
    """
    N   = len(u)
    win = get_window("hann", N, fftbins=True)
    U_w = float((win ** 2).sum())
    z   = detrend(u, type="linear") + 1j * detrend(v, type="linear")
    Z   = np.fft.fft(z * win)
    f   = np.fft.fftfreq(N, d=dt_s) * 3600.0          # cph, completo
    psd = np.abs(Z) ** 2 / (U_w * (1.0 / dt_s)) * 3600.0

    pos = np.where(f > 0)[0]
    neg = np.where(f < 0)[0][::-1]   # reversed → |f| crece igual que pos
    return f[pos], psd[pos], psd[neg]


# ══════════════════════════════════════════════════════════════════════════════
# MNC READING HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def _time_cut_idx(t, tmin_horas):
    tmin_seg = tmin_horas * 3600.0
    return int(np.where(t >= tmin_seg)[0][0]) if np.any(t >= tmin_seg) else 0


def _build_meta(var, scen, outdir_bay, outdir_nobay, t_cut, stations_list, extra=None):
    meta = {
        "var": var,
        "scenario": str(scen),
        "paths": {"bay": str(outdir_bay), "nobay": str(outdir_nobay)},
        "tmin_horas": float(TMIN_HORAS),
        "dt_seconds": float(t_cut[1] - t_cut[0]) if len(t_cut) > 1 else None,
        "stations": stations_list,
    }
    if extra:
        meta.update(extra)
    return json.dumps(meta, ensure_ascii=False)


def _read_eta_concat(nc_list, j, i):
    """Lee y concatena Eta[:, j, i] para listas de NC multi-etapa."""
    times, series = [], []
    for nc in nc_list:
        t   = _get_time_from_nc(nc)
        arr = np.array(nc.variables["Eta"][:, j, i], dtype=float)
        times.append(t)
        series.append(arr)
    return _concat_time_and_data(times, series)


def _read_Uc_concat(nc_list, k, j, i):
    """Uc = 0.5·(U[...,i] + U[...,i-1]) centrado en celda i."""
    times, series = [], []
    for nc in nc_list:
        t    = _get_time_from_nc(nc)
        varU = nc.variables["U"]
        if i > 0:
            arr = 0.5 * (np.array(varU[:, k, j, i],   dtype=float) +
                         np.array(varU[:, k, j, i-1], dtype=float))
        else:
            arr = np.array(varU[:, k, j, 0], dtype=float)
        times.append(t)
        series.append(arr)
    return _concat_time_and_data(times, series)


def _read_Vc_concat(nc_list, k, j, i):
    """Vc = 0.5·(V[...,j,:] + V[...,j-1,:]) centrado en celda j."""
    times, series = [], []
    for nc in nc_list:
        t    = _get_time_from_nc(nc)
        varV = nc.variables["V"]
        if j > 0:
            arr = 0.5 * (np.array(varV[:, k, j,   i], dtype=float) +
                         np.array(varV[:, k, j-1, i], dtype=float))
        else:
            arr = np.array(varV[:, k, 0, i], dtype=float)
        times.append(t)
        series.append(arr)
    return _concat_time_and_data(times, series)


def _load_mnc(outdir_bay, outdir_nobay):
    return cargar_datos_mitgcm_etapas(
        Path(outdir_bay),
        Path(outdir_nobay),
        stage_patterns=STAGE_PATTERNS,
        grid_pattern=GRID_PATTERN,
    )


# ══════════════════════════════════════════════════════════════════════════════
# SERIES GENERATORS  (leen MNC → guardan series + espectros)
# ══════════════════════════════════════════════════════════════════════════════

def generar_eta_series(scen, outdir_bay, outdir_nobay, data=None):
    """Genera {scen}_series.npz y {scen}_espectros.npz."""
    if data is None:
        data = _load_mnc(outdir_bay, outdir_nobay)

    t         = np.array(data["time"], dtype=float)
    stations  = make_stations_from_grid(data["gr_bay"], j_centro=J_CENTRO, radio=RADIO)
    idx0      = _time_cut_idx(t, TMIN_HORAS)
    t_cut     = t[idx0:]
    t_h       = t_cut / 3600.0
    dt_s      = float(t_cut[1] - t_cut[0]) if len(t_cut) > 1 else 1.0

    series_npz, espec_npz, meta_st = {}, {}, []
    for st in stations:
        i_st, j_st, label, color = st
        _, eb = _read_eta_concat(data["nc_bay_list"],   j_st, i_st)
        _, en = _read_eta_concat(data["nc_nobay_list"], j_st, i_st)
        eb_c, en_c = eb[idx0:], en[idx0:]
        diff  = eb_c - en_c

        series_npz[f"{label}_t_horas"]   = t_h
        series_npz[f"{label}_eta_diff"]  = diff
        series_npz[f"{label}_eta_bay"]   = eb_c
        series_npz[f"{label}_eta_nobay"] = en_c

        freq_cph, psd = compute_psd_welch(diff, dt_s, cph=False)  # m² Hz⁻¹
        _, psd_bay    = compute_psd_welch(eb_c, dt_s, cph=False)
        _, psd_nobay  = compute_psd_welch(en_c, dt_s, cph=False)
        espec_npz[f"{label}_freq_cph"]  = freq_cph
        espec_npz[f"{label}_PSD"]       = psd
        espec_npz[f"{label}_PSD_bay"]   = psd_bay
        espec_npz[f"{label}_PSD_nobay"] = psd_nobay

        meta_st.append({"label": str(label), "i": int(i_st), "j": int(j_st), "color": color})

    meta_json = _build_meta("Eta", scen, outdir_bay, outdir_nobay, t_cut, meta_st)
    series_npz["meta_json"] = np.array(meta_json)
    espec_npz["meta_json"]  = np.array(meta_json)

    NPZ_DIR.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(NPZ_DIR / f"{scen}_series.npz",    **series_npz)
    np.savez_compressed(NPZ_DIR / f"{scen}_espectros.npz", **espec_npz)
    print(f"  [Eta]  → {scen}_series.npz  ({len(stations)} estaciones)")


def generar_W_series(scen, outdir_bay, outdir_nobay, data=None):
    """Genera {scen}_W_W{d}m_series.npz y _espectros.npz para cada profundidad."""
    if data is None:
        data = _load_mnc(outdir_bay, outdir_nobay)

    t        = np.array(data["time"], dtype=float)
    stations = make_stations_from_grid(data["gr_bay"], j_centro=J_CENTRO, radio=RADIO)
    idx0     = _time_cut_idx(t, TMIN_HORAS)
    t_cut    = t[idx0:]
    t_h      = t_cut / 3600.0
    dt_s     = float(t_cut[1] - t_cut[0]) if len(t_cut) > 1 else 1.0

    for d in DEPTHS_M:
        k, z_ref    = _select_k_for_depth(data["gr_bay"], d)
        keyW        = f"W{int(round(d))}m"
        series_npz, espec_npz, meta_st = {}, {}, []

        for st in stations:
            i_st, j_st, label, color = st
            _, wb = _read_var_concat_3d(data["nc_bay_list"],   "W", k, j_st, i_st)
            _, wn = _read_var_concat_3d(data["nc_nobay_list"], "W", k, j_st, i_st)
            wb_c, wn_c = wb[idx0:], wn[idx0:]
            diff  = wb_c - wn_c

            series_npz[f"{label}_t_horas"]       = t_h
            series_npz[f"{label}_{keyW}"]        = diff
            series_npz[f"{label}_{keyW}_bay"]    = wb_c
            series_npz[f"{label}_{keyW}_nobay"]  = wn_c

            freq_cph, psd = compute_psd_welch(diff, dt_s, cph=True)  # m² s⁻² cph⁻¹
            _, psd_bay    = compute_psd_welch(wb_c, dt_s, cph=True)
            _, psd_nobay  = compute_psd_welch(wn_c, dt_s, cph=True)
            espec_npz[f"{label}_freq_cph"]          = freq_cph
            espec_npz[f"{label}_PSD_{keyW}"]        = psd
            espec_npz[f"{label}_PSD_{keyW}_bay"]    = psd_bay
            espec_npz[f"{label}_PSD_{keyW}_nobay"]  = psd_nobay

            meta_st.append({"label": str(label), "i": int(i_st), "j": int(j_st), "color": color})

        extra     = {"depth_m": float(d), "z_ref": float(z_ref), "k_index": int(k)}
        meta_json = _build_meta("W", scen, outdir_bay, outdir_nobay, t_cut, meta_st, extra)
        series_npz["meta_json"] = np.array(meta_json)
        espec_npz["meta_json"]  = np.array(meta_json)

        np.savez_compressed(NPZ_DIR / f"{scen}_W_{keyW}_series.npz",    **series_npz)
        np.savez_compressed(NPZ_DIR / f"{scen}_W_{keyW}_espectros.npz", **espec_npz)
        print(f"  [W]    → {scen}_W_{keyW}_series.npz  ({len(stations)} estaciones, z≈{abs(z_ref):.0f}m)")


def generar_Temp_series(scen, outdir_bay, outdir_nobay, data=None):
    """Genera {scen}_Temp_T{d}m_series.npz y _espectros.npz para cada profundidad."""
    if data is None:
        data = _load_mnc(outdir_bay, outdir_nobay)

    # Detecta nombre de variable de temperatura en el archivo
    sample_nc = data["nc_bay_list"][0]
    varname_T = next(
        (v for v in ("Temp", "THETA", "theta", "T") if v in sample_nc.variables),
        None,
    )
    if varname_T is None:
        print(f"  [Temp] SKIP {scen}: variable de temperatura no encontrada en MNC")
        return

    t        = np.array(data["time"], dtype=float)
    stations = make_stations_from_grid(data["gr_bay"], j_centro=J_CENTRO, radio=RADIO)
    idx0     = _time_cut_idx(t, TMIN_HORAS)
    t_cut    = t[idx0:]
    t_h      = t_cut / 3600.0
    dt_s     = float(t_cut[1] - t_cut[0]) if len(t_cut) > 1 else 1.0

    for d in DEPTHS_M:
        k, z_ref  = _select_k_for_depth(data["gr_bay"], d)
        keyT      = f"T{int(round(d))}m"
        series_npz, espec_npz, meta_st = {}, {}, []

        for st in stations:
            i_st, j_st, label, color = st
            _, tb = _read_var_concat_3d(data["nc_bay_list"],   varname_T, k, j_st, i_st)
            _, tn = _read_var_concat_3d(data["nc_nobay_list"], varname_T, k, j_st, i_st)
            tb_c, tn_c = tb[idx0:], tn[idx0:]
            diff  = tb_c - tn_c

            series_npz[f"{label}_t_horas"]      = t_h
            series_npz[f"{label}_{keyT}"]       = diff
            series_npz[f"{label}_{keyT}_bay"]   = tb_c
            series_npz[f"{label}_{keyT}_nobay"] = tn_c

            freq_cph, psd = compute_psd_welch(diff, dt_s, cph=True)  # °C² cph⁻¹
            _, psd_bay    = compute_psd_welch(tb_c, dt_s, cph=True)
            _, psd_nobay  = compute_psd_welch(tn_c, dt_s, cph=True)
            espec_npz[f"{label}_freq_cph"]         = freq_cph
            espec_npz[f"{label}_PSD_{keyT}"]       = psd
            espec_npz[f"{label}_PSD_{keyT}_bay"]   = psd_bay
            espec_npz[f"{label}_PSD_{keyT}_nobay"] = psd_nobay

            meta_st.append({"label": str(label), "i": int(i_st), "j": int(j_st), "color": color})

        extra     = {"depth_m": float(d), "z_ref": float(z_ref), "k_index": int(k),
                     "varname_T": varname_T}
        meta_json = _build_meta("Temp", scen, outdir_bay, outdir_nobay, t_cut, meta_st, extra)
        series_npz["meta_json"] = np.array(meta_json)
        espec_npz["meta_json"]  = np.array(meta_json)

        np.savez_compressed(NPZ_DIR / f"{scen}_Temp_{keyT}_series.npz",    **series_npz)
        np.savez_compressed(NPZ_DIR / f"{scen}_Temp_{keyT}_espectros.npz", **espec_npz)
        print(f"  [Temp] → {scen}_Temp_{keyT}_series.npz  ({len(stations)} estaciones, z≈{abs(z_ref):.0f}m)")


def generar_UV_series(scen, outdir_bay, outdir_nobay, data=None):
    """Genera {scen}_UV_UV{d}m_series.npz (U+V) y _espectros.npz (CW+CCW rotario)."""
    if data is None:
        data = _load_mnc(outdir_bay, outdir_nobay)

    t        = np.array(data["time"], dtype=float)
    stations = make_stations_from_grid(data["gr_bay"], j_centro=J_CENTRO, radio=RADIO)
    idx0     = _time_cut_idx(t, TMIN_HORAS)
    t_cut    = t[idx0:]
    t_h      = t_cut / 3600.0
    dt_s     = float(t_cut[1] - t_cut[0]) if len(t_cut) > 1 else 1.0

    for d in DEPTHS_M:
        k, z_ref = _select_k_for_depth(data["gr_bay"], d)
        keyUV    = f"UV{int(round(d))}m"
        keyU     = f"U{int(round(d))}m"
        keyV     = f"V{int(round(d))}m"
        series_npz, espec_npz, meta_st = {}, {}, []

        for st in stations:
            i_st, j_st, label, color = st

            # U centrado (de-staggered en x)
            _, ub = _read_Uc_concat(data["nc_bay_list"],   k, j_st, i_st)
            _, un = _read_Uc_concat(data["nc_nobay_list"], k, j_st, i_st)
            ub_c, un_c = ub[idx0:], un[idx0:]
            du    = ub_c - un_c

            # V centrado (de-staggered en y)
            _, vb = _read_Vc_concat(data["nc_bay_list"],   k, j_st, i_st)
            _, vn = _read_Vc_concat(data["nc_nobay_list"], k, j_st, i_st)
            vb_c, vn_c = vb[idx0:], vn[idx0:]
            dv    = vb_c - vn_c

            series_npz[f"{label}_t_horas"]      = t_h
            series_npz[f"{label}_{keyU}"]       = du
            series_npz[f"{label}_{keyV}"]       = dv
            series_npz[f"{label}_{keyU}_bay"]   = ub_c
            series_npz[f"{label}_{keyV}_bay"]   = vb_c
            series_npz[f"{label}_{keyU}_nobay"] = un_c
            series_npz[f"{label}_{keyV}_nobay"] = vn_c

            # Espectros rotatorios CW/CCW
            freq_cph, psd_ccw, psd_cw = compute_rotary_psd(du, dv, dt_s)
            _, ccw_bay,   cw_bay   = compute_rotary_psd(ub_c, vb_c, dt_s)
            _, ccw_nobay, cw_nobay = compute_rotary_psd(un_c, vn_c, dt_s)
            espec_npz[f"{label}_freq_cph"]             = freq_cph
            espec_npz[f"{label}_PSD_CCW_{keyUV}"]      = psd_ccw
            espec_npz[f"{label}_PSD_CW_{keyUV}"]       = psd_cw
            espec_npz[f"{label}_PSD_CCW_{keyUV}_bay"]  = ccw_bay
            espec_npz[f"{label}_PSD_CW_{keyUV}_bay"]   = cw_bay
            espec_npz[f"{label}_PSD_CCW_{keyUV}_nobay"]= ccw_nobay
            espec_npz[f"{label}_PSD_CW_{keyUV}_nobay"] = cw_nobay

            meta_st.append({"label": str(label), "i": int(i_st), "j": int(j_st), "color": color})

        extra     = {"depth_m": float(d), "z_ref": float(z_ref), "k_index": int(k)}
        meta_json = _build_meta("UV", scen, outdir_bay, outdir_nobay, t_cut, meta_st, extra)
        series_npz["meta_json"] = np.array(meta_json)
        espec_npz["meta_json"]  = np.array(meta_json)

        np.savez_compressed(NPZ_DIR / f"{scen}_UV_{keyUV}_series.npz",    **series_npz)
        np.savez_compressed(NPZ_DIR / f"{scen}_UV_{keyUV}_espectros.npz", **espec_npz)
        print(f"  [UV]   → {scen}_UV_{keyUV}_series.npz  ({len(stations)} estaciones, z≈{abs(z_ref):.0f}m)")


# ══════════════════════════════════════════════════════════════════════════════
# PSD REGENERATORS  (series ya guardadas → recomputa espectros)
# ══════════════════════════════════════════════════════════════════════════════

def _regen_psd(series_path, espec_path, channels, cph=True):
    """
    Regenera un archivo de espectros leyendo las series ya guardadas.

    channels : lista de (sig_key_fn, psd_store_fn)
        sig_key_fn(label) → clave del campo en series_npz (e.g. '{label}_eta_diff')
        psd_store_fn(label, freq, psd, out) → guarda en el dict `out`
    Los canales ausentes en el NPZ se omiten silenciosamente (p.ej. series
    antiguas sin las claves _bay/_nobay).
    """
    if not series_path.exists():
        print(f"  [SKIP] {series_path.name} no encontrado")
        return

    data     = np.load(series_path, allow_pickle=True)
    meta     = json.loads(str(data["meta_json"]))
    dt_s     = float(meta["dt_seconds"])
    stations = meta["stations"]

    out = {}
    for st in stations:
        label = st["label"]
        for sig_key_fn, psd_store_fn in channels:
            sig_key = sig_key_fn(label)
            if sig_key not in data:
                continue
            signal        = data[sig_key].astype(float)
            freq_cph, psd = compute_psd_welch(signal, dt_s, cph=cph)
            psd_store_fn(label, freq_cph, psd, out)

    out["meta_json"] = data["meta_json"]
    np.savez(espec_path, **out)
    print(f"  [regen] → {espec_path.name}  ({len(stations)} estaciones)")


def regenerar_eta_psd(scen):
    """Recalcula PSD de Eta (diff + bay + nobay) desde series existentes."""
    _regen_psd(
        series_path = NPZ_DIR / f"{scen}_series.npz",
        espec_path  = NPZ_DIR / f"{scen}_espectros.npz",
        channels = [
            (lambda lbl: f"{lbl}_eta_diff",
             lambda lbl, f, p, out: out.update({f"{lbl}_freq_cph": f, f"{lbl}_PSD": p})),
            (lambda lbl: f"{lbl}_eta_bay",
             lambda lbl, f, p, out: out.update({f"{lbl}_PSD_bay": p})),
            (lambda lbl: f"{lbl}_eta_nobay",
             lambda lbl, f, p, out: out.update({f"{lbl}_PSD_nobay": p})),
        ],
        cph=False,   # m² Hz⁻¹ (el notebook multiplica ×3600)
    )


def regenerar_W_psd(scen, depth_tag):
    """Recalcula PSD de W (diff + bay + nobay) desde series existentes. depth_tag: 'W110m'."""
    _regen_psd(
        series_path = NPZ_DIR / f"{scen}_W_{depth_tag}_series.npz",
        espec_path  = NPZ_DIR / f"{scen}_W_{depth_tag}_espectros.npz",
        channels = [
            (lambda lbl: f"{lbl}_{depth_tag}",
             lambda lbl, f, p, out: out.update({f"{lbl}_freq_cph": f, f"{lbl}_PSD_{depth_tag}": p})),
            (lambda lbl: f"{lbl}_{depth_tag}_bay",
             lambda lbl, f, p, out: out.update({f"{lbl}_PSD_{depth_tag}_bay": p})),
            (lambda lbl: f"{lbl}_{depth_tag}_nobay",
             lambda lbl, f, p, out: out.update({f"{lbl}_PSD_{depth_tag}_nobay": p})),
        ],
        cph=True,    # m² s⁻² cph⁻¹
    )


def regenerar_Temp_psd(scen, depth_m):
    """Recalcula PSD de Temp desde series existentes."""
    keyT = f"T{int(round(depth_m))}m"
    _regen_psd(
        series_path = NPZ_DIR / f"{scen}_Temp_{keyT}_series.npz",
        espec_path  = NPZ_DIR / f"{scen}_Temp_{keyT}_espectros.npz",
        channels = [
            (lambda lbl: f"{lbl}_{keyT}",
             lambda lbl, f, p, out: out.update({f"{lbl}_freq_cph": f, f"{lbl}_PSD_{keyT}": p})),
            (lambda lbl: f"{lbl}_{keyT}_bay",
             lambda lbl, f, p, out: out.update({f"{lbl}_PSD_{keyT}_bay": p})),
            (lambda lbl: f"{lbl}_{keyT}_nobay",
             lambda lbl, f, p, out: out.update({f"{lbl}_PSD_{keyT}_nobay": p})),
        ],
        cph=True,    # °C² cph⁻¹
    )


def regenerar_UV_psd(scen, depth_m):
    """Recalcula PSD rotario CW/CCW de UV desde series existentes."""
    keyUV = f"UV{int(round(depth_m))}m"
    keyU  = f"U{int(round(depth_m))}m"
    keyV  = f"V{int(round(depth_m))}m"
    series_path = NPZ_DIR / f"{scen}_UV_{keyUV}_series.npz"
    espec_path  = NPZ_DIR / f"{scen}_UV_{keyUV}_espectros.npz"

    if not series_path.exists():
        print(f"  [SKIP] {series_path.name} no encontrado")
        return

    data     = np.load(series_path, allow_pickle=True)
    meta     = json.loads(str(data["meta_json"]))
    dt_s     = float(meta["dt_seconds"])
    stations = meta["stations"]

    out = {}
    for st in stations:
        label = st["label"]
        # diff (U/V ya son diferencias) + bay + nobay si las claves existen
        for suf, ku, kv in (("", keyU, keyV),
                            ("_bay",   f"{keyU}_bay",   f"{keyV}_bay"),
                            ("_nobay", f"{keyU}_nobay", f"{keyV}_nobay")):
            uk, vk = f"{label}_{ku}", f"{label}_{kv}"
            if uk not in data or vk not in data:
                if suf == "":
                    print(f"  [WARN] Claves '{uk}'/'{vk}' no en {series_path.name}")
                continue
            u, v = data[uk].astype(float), data[vk].astype(float)
            freq_cph, psd_ccw, psd_cw = compute_rotary_psd(u, v, dt_s)
            out[f"{label}_freq_cph"]             = freq_cph
            out[f"{label}_PSD_CCW_{keyUV}{suf}"] = psd_ccw
            out[f"{label}_PSD_CW_{keyUV}{suf}"]  = psd_cw

    out["meta_json"] = data["meta_json"]
    np.savez(espec_path, **out)
    print(f"  [regen UV] → {espec_path.name}  ({len(stations)} estaciones)")


# ══════════════════════════════════════════════════════════════════════════════
# ORCHESTRATOR
# ══════════════════════════════════════════════════════════════════════════════

def main(vars_to_run=None, regen_only=False, scen_filter=None):
    if vars_to_run is None:
        vars_to_run = {"eta", "w", "temp", "uv"}

    paths_info = get_iwbay_paths()
    scenarios  = paths_info["scenarios"]
    if scen_filter:
        scenarios = {k: v for k, v in scenarios.items() if k in set(scen_filter)}
        if not scenarios:
            print(f"[ERROR] Ningún escenario coincide con {scen_filter}. "
                  f"Disponibles: {list(paths_info['scenarios'])}")
            return
    NPZ_DIR.mkdir(parents=True, exist_ok=True)

    if regen_only:
        print("\n═══ Modo --regen: recalculando PSD desde series existentes ═══\n")
        for scen in scenarios:
            print(f"── {scen} ──")
            if "eta" in vars_to_run:
                regenerar_eta_psd(scen)
            if "w" in vars_to_run:
                for d in DEPTHS_M:
                    regenerar_W_psd(scen, f"W{int(round(d))}m")
            if "temp" in vars_to_run:
                for d in DEPTHS_M:
                    regenerar_Temp_psd(scen, d)
            if "uv" in vars_to_run:
                for d in DEPTHS_M:
                    regenerar_UV_psd(scen, d)
        print("\nListo.")
        return

    print("\n═══ Generando series + espectros desde archivos MNC ═══\n")
    for scen, base_path in scenarios.items():
        outdir_bay   = Path(base_path) / "run_expand"
        outdir_nobay = Path(base_path) / "run_expand_nobay"

        print(f"── {scen} ──")
        print(f"   bay:   {outdir_bay}")
        print(f"   nobay: {outdir_nobay}")

        data = None   # garantiza que el finally siempre puede inspeccionar data
        try:
            data = _load_mnc(outdir_bay, outdir_nobay)

            if "eta" in vars_to_run:
                generar_eta_series(scen, outdir_bay, outdir_nobay, data)
            if "w" in vars_to_run:
                generar_W_series(scen, outdir_bay, outdir_nobay, data)
            if "temp" in vars_to_run:
                generar_Temp_series(scen, outdir_bay, outdir_nobay, data)
            if "uv" in vars_to_run:
                generar_UV_series(scen, outdir_bay, outdir_nobay, data)

        except FileNotFoundError as exc:
            print(f"  [ERROR] No se encontraron archivos MNC: {exc}")
        except Exception as exc:
            print(f"  [ERROR] {type(exc).__name__}: {exc}")
        finally:
            # Se ejecuta siempre: cierra todos los FDs que haya logrado abrir,
            # aunque _load_mnc haya fallado a mitad.
            if data is not None:
                _close_mnc(data.get("gr_bay"))
                for nc in data.get("nc_bay_list", []):
                    _close_mnc(nc)
                for nc in data.get("nc_nobay_list", []):
                    _close_mnc(nc)

        print()

    print("Listo. Archivos NPZ guardados en:", NPZ_DIR)


# ══════════════════════════════════════════════════════════════════════════════
# CLI
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Genera o regenera NPZ de series y espectros para la tesis IWBay."
    )
    parser.add_argument(
        "--regen",
        action="store_true",
        help="Solo regenera los archivos de espectros desde las series ya guardadas "
             "(no lee MNC).",
    )
    parser.add_argument(
        "--vars",
        nargs="+",
        choices=["eta", "w", "temp", "uv"],
        default=["eta", "w", "temp", "uv"],
        help="Variables a procesar (default: todas).",
    )
    parser.add_argument(
        "--scenarios",
        nargs="+",
        default=None,
        help="Escenarios a procesar (default: todos los de get_iwbay_paths). "
             "Ej: --scenarios linear_2xwind",
    )
    args = parser.parse_args()
    main(vars_to_run=set(args.vars), regen_only=args.regen, scen_filter=args.scenarios)

# -*- coding: utf-8 -*-
"""
baro_tools.py (v2.1)
Guarda UN solo NPZ por estación (por variable) con TODA la columna:
  - t : (nt,)
  - RC : (nz,) niveles (centros, negativos) ALINEADOS a los datos
  - barotropica : (nt,) promedio vertical de TODA la columna (ponderado drF & hFac)
  - baroclinica : (nt, nz) anomalía respecto al barotrópico

Incluye colocalización (U,V,W) y ALINEACIÓN robusta de vectores verticales (RC, drF, hFac)
a la dimensión real de los datos (corrige casos nz_vec != nz_data).
"""
from __future__ import annotations
from pathlib import Path
import numpy as np

# Importa helpers del script del usuario
from MIT_DatProcesW import (
    cargar_datos_mitgcm_etapas,
    make_stations_from_grid,
    _get_time_from_nc,
    _concat_time_and_data,
)

# ========= Helpers grid/métricas =========
def _get_RC_drF(gr):
    if 'RC' in gr.variables:
        RC = np.array(gr.variables['RC'][:], dtype=float).squeeze()
    elif 'Z' in gr.variables:
        RC = np.array(gr.variables['Z'][:], dtype=float).squeeze()
    else:
        raise KeyError("No encontré 'RC'/'Z' en grid.")
    if RC.ndim > 1:
        RC = RC[..., 0, 0]

    if 'drF' in gr.variables:
        drF = np.array(gr.variables['drF'][:], dtype=float).squeeze()
        if drF.ndim > 1:
            drF = drF[..., 0, 0]
    else:
        drF = None  # permitimos None; luego alineamos con ones si falta

    return RC, drF

def _get_hfac(gr, name):
    return np.array(gr.variables[name][:], dtype=float) if name in gr.variables else None

def _align_vertical(vec, nz_target, name="vec"):
    """
    Alinea un vector vertical 1D (o None) a longitud nz_target.
    - Si vec is None -> devuelve None.
    - Si tamaños difieren por >1, recorta o rellena por borde (edge) y advierte.
    """
    if vec is None:
        return None
    vec = np.asarray(vec, dtype=float).squeeze()
    if vec.ndim != 1:
        vec = vec.reshape(-1)
    n = vec.size
    if n == nz_target:
        return vec
    if n > nz_target:
        # recortar niveles superiores para igualar longitud
        # (preferible mantener niveles superiores/menos profundos)
        return vec[:nz_target]
    # n < nz_target: rellenar con el último valor (edge) para no romper pesos
    out = np.empty(nz_target, dtype=float)
    out[:n] = vec
    out[n:] = vec[-1]
    return out

# ========= Colocalización =========
def _collocate_U_to_center(U_tzyxp1, j, i):
    nxp1 = U_tzyxp1.shape[-1]
    i0 = max(0, min(i, nxp1 - 2))
    return 0.5 * (U_tzyxp1[:, :, j, i0] + U_tzyxp1[:, :, j, i0 + 1])  # (nt, nz)

def _collocate_V_to_center(V_tzy1x, j, i):
    nyp1 = V_tzy1x.shape[-2]
    j0 = max(0, min(j, nyp1 - 2))
    return 0.5 * (V_tzy1x[:, :, j0, i] + V_tzy1x[:, :, j0 + 1, i])  # (nt, nz)

def _collocate_W_to_center(W_tzlyx, j, i):
    return 0.5 * (W_tzlyx[:, :-1, j, i] + W_tzlyx[:, 1:, j, i])  # (nt, nz)

def _collocated_hfac_for_U(hfacW_znyx, j, i):
    if hfacW_znyx is None: return None
    nz, ny, nx = hfacW_znyx.shape
    i0 = max(0, min(i, nx - 1))
    i1 = min(i0 + 1, nx - 1)
    return 0.5 * (hfacW_znyx[:, j, i0] + hfacW_znyx[:, j, i1])  # (nz,)

def _collocated_hfac_for_V(hfacS_znyx, j, i):
    if hfacS_znyx is None: return None
    nz, ny, nx = hfacS_znyx.shape
    j0 = max(0, min(j, ny - 1))
    j1 = min(j0 + 1, ny - 1)
    return 0.5 * (hfacS_znyx[:, j0, i] + hfacS_znyx[:, j1, i])  # (nz,)

def _hfac_for_W(hfacC_znyx, j, i):
    if hfacC_znyx is None: return None
    return hfacC_znyx[:, j, i]  # (nz,)

# ========= Promedio barotrópico columna completa =========
def _barotropic_full_column_collocated(A_tk, drF, hfac_k=None):
    """
    A_tk: (nt, nz); drF:(nz,) o None; hfac_k:(nz,) opcional
    Devuelve serie barotrópica (nt,) ponderada por drF y máscara hFac.
    """
    nz = A_tk.shape[1]
    if drF is None:
        w = np.ones(nz, dtype=float)
    else:
        w = np.asarray(drF, dtype=float).copy()
        w = _align_vertical(w, nz, name="drF")
    if hfac_k is not None:
        h = _align_vertical(hfac_k, nz, name="hfac")
        w *= np.clip(h, 0.0, 1.0)
    if not np.any(w > 0):
        return np.full(A_tk.shape[0], np.nan)
    num = np.nansum(A_tk * w[None, :], axis=1)
    den = np.nansum(np.where(np.isfinite(A_tk), w[None, :], 0.0), axis=1)
    den = np.where(den > 0, den, np.nan)
    return num / den  # (nt,)

# ========= Guardado por escenario: UN NPZ por estación =========
def guardar_baro_fullcol_por_estacion(
    scenario_label: str,
    outdir_bay: Path,
    outdir_nobay: Path,
    save_dir: Path = Path("./npz_baro_full"),
    varname: str = "U",                # 'U','V','W'
    j_centro: int = 315,
    radio: int = 50,
    stage_patterns=("state.0000000000.t*.nc", "state.0000007200.t*.nc"),
):
    """
    Para cada estación, guarda UN archivo NPZ con:
      t:(nt,), RC:(nz,), barotropica:(nt,), baroclinica:(nt,nz)
    """
    data = cargar_datos_mitgcm_etapas(outdir_bay, outdir_nobay, stage_patterns=stage_patterns)
    gr = data["gr_bay"]
    stations = make_stations_from_grid(gr, j_centro=j_centro, radio=radio)

    RC_raw, drF_raw = _get_RC_drF(gr)
    hfacW = _get_hfac(gr, 'HFacW')
    hfacS = _get_hfac(gr, 'HFacS')
    hfacC = _get_hfac(gr, 'HFacC')

    outdir = Path(save_dir) / scenario_label
    outdir.mkdir(parents=True, exist_ok=True)

    for i, j, label, *_ in stations:
        times, perfiles = [], []
        hcol = None

        for nc in data["nc_bay_list"]:
            t = _get_time_from_nc(nc)

            if varname.upper().startswith('U'):
                U = np.array(nc.variables['U'][:], dtype=float)  # (nt, nz, ny, nx+1)
                Acol = _collocate_U_to_center(U, j, i)           # (nt, nz)
                if hcol is None:
                    hcol = _collocated_hfac_for_U(hfacW, j, i) if hfacW is not None else None

            elif varname.upper().startswith('V'):
                V = np.array(nc.variables['V'][:], dtype=float)  # (nt, nz, ny+1, nx)
                Acol = _collocate_V_to_center(V, j, i)           # (nt, nz)
                if hcol is None:
                    hcol = _collocated_hfac_for_V(hfacS, j, i) if hfacS is not None else None

            elif varname.upper().startswith('W'):
                W = np.array(nc.variables['W'][:], dtype=float)  # (nt, nz+1, ny, nx)
                Acol = _collocate_W_to_center(W, j, i)           # (nt, nz)
                if hcol is None:
                    hcol = _hfac_for_W(hfacC, j, i) if hfacC is not None else None
            else:
                raise ValueError("varname debe ser 'U', 'V' o 'W'.")

            times.append(t)
            perfiles.append(Acol)

        if not times:
            continue

        T, Aall = _concat_time_and_data(times, perfiles)  # (nt,), (nt,nz)
        nz_data = Aall.shape[1]

        # Alinear métricas verticales a los datos
        RC = _align_vertical(RC_raw, nz_data, name="RC")
        drF = _align_vertical(drF_raw if drF_raw is not None else np.ones_like(RC), nz_data, name="drF")
        hcol_aligned = _align_vertical(hcol, nz_data, name="hfac") if hcol is not None else None

        # Barotrópica (full columna) y baroclínica
        bt = _barotropic_full_column_collocated(Aall, drF, hcol_aligned)  # (nt,)
        BC_all = Aall - bt[:, None]                                       # (nt,nz)

        outpath = outdir / f"{varname}_{label}_baroFULL.npz"
        np.savez(outpath, t=T, RC=RC, barotropica=bt, baroclinica=BC_all)
        print(f"[OK] {scenario_label} • {varname} • {label} → {outpath}")

def procesar_varios_escenarios_baro_fullcol(
    scenarios: dict,
    subdir_bay: str = "run_expand/mnc_00*",
    subdir_nobay: str = "run_expand_nobay/mnc_00*",
    save_dir: Path = Path("./npz_baro_full"),
    varnames=("U","W"),  # incluye "V" si lo necesitas
    j_centro: int = 315,
    radio: int = 50,
    stage_patterns=("state.0000000000.t*.nc", "state.0000007200.t*.nc"),
):
    for scen_label, base in scenarios.items():
        print(f"\n=== Escenario: {scen_label} ===")
        outdir_bay = Path(base) / subdir_bay
        outdir_nobay = Path(base) / subdir_nobay
        for vn in varnames:
            guardar_baro_fullcol_por_estacion(
                scenario_label=scen_label,
                outdir_bay=outdir_bay,
                outdir_nobay=outdir_nobay,
                save_dir=save_dir,
                varname=vn,
                j_centro=j_centro,
                radio=radio,
                stage_patterns=stage_patterns,
            )

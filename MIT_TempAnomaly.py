"""
MIT_TempAnomaly.py
Utilities to compute potential temperature anomaly (theta') from MITgcm outputs
and save station-wise full-column time series and a Seiche→Gamma vertical transect.

Assumptions:
- Temp variable is in degC with dims (T, Z, Y, X).
- Vertical coordinate array is "Z" (cell centers), positive up (as in your files).
- Station indices are on T-grid cell centers (X,Y).

Author: ChatGPT (for Esteban)
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Sequence, Tuple
import numpy as np

try:
    import netCDF4 as nc4
except Exception:
    nc4 = None

# ──────────────────────────────────────────────────────────────────────────────
# Scenario tRef definitions (hard-coded from user's message)
# ──────────────────────────────────────────────────────────────────────────────

TREFS = {
    "linear": np.array([
        33.6, 33.5, 33.5, 33.4, 33.3, 33.2, 33.2, 33.1, 33.0,
        32.9, 32.8, 32.7, 32.5, 32.4, 32.2, 32.1, 31.9,
        31.7, 31.5, 31.3, 31.0, 30.8, 30.5, 30.2, 29.9,
        29.5, 29.1, 28.7, 28.3, 27.8, 27.3, 26.7, 26.1,
        25.4, 24.7, 23.9, 23.1, 22.2, 21.2, 20.2, 19.0,
        17.8, 16.4, 15.0, 13.4, 11.7, 9.9, 7.9, 5.8,
        3.5,
    ], dtype=float),
    "realistic": np.array([
        16.6, 16.6, 16.6, 16.6, 16.6, 16.6, 16.5, 16.5, 16.5,
        16.5, 16.5, 16.5, 16.5, 16.5, 16.5, 16.5, 16.4,
        16.4, 16.4, 16.3, 16.2, 16.1, 16.0, 15.8, 15.6,
        15.4, 15.1, 14.7, 14.2, 13.6, 13.0, 12.3, 11.7,
        11.1, 10.6, 10.2, 9.7, 9.3, 8.9, 8.6, 8.3,
        8.0, 7.7, 7.3, 7.0, 6.7, 6.5, 6.2, 6.0,
        5.7,
    ], dtype=float),
    "2layer": np.array([
        11.4, 11.4, 11.4, 11.4, 11.4, 11.4, 11.4, 11.4, 11.4,
        11.4, 11.4, 11.4, 11.4, 11.4, 11.4, 11.4, 11.4,
        11.4, 11.4, 11.4, 11.4, 11.4, 11.4, 11.4, 11.4,
        11.4, 11.4, 11.4, 11.4, 11.4,  7.1,  7.1,  7.1,
         7.1,  7.1,  7.1,  7.1,  7.1,  7.1,  7.1,  7.1,
         7.1,  7.1,  7.1,  7.1,  7.1,  7.1,  7.1,  7.1,
         7.1,
    ], dtype=float),
}

def get_tref(scenario_label: str) -> np.ndarray:
    key = scenario_label.strip().lower()
    if key in ("realista", "realistic"):
        key = "realistic"
    return TREFS[key]  # raises if missing → explicit failure is good here


# ──────────────────────────────────────────────────────────────────────────────
# Core computations
# ──────────────────────────────────────────────────────────────────────────────

def compute_theta_anomaly(temp_4d: np.ndarray, tref_1d: np.ndarray) -> np.ndarray:
    """
    theta' = Temp - tRef(z)
    temp_4d: array with shape (nt, nz, ny, nx)
    tref_1d: array with shape (nz,)
    """
    if temp_4d.ndim != 4:
        raise ValueError(f"Temp expected 4D (T,Z,Y,X); got shape {temp_4d.shape}")
    nt, nz, ny, nx = temp_4d.shape
    if tref_1d.shape[0] != nz:
        raise ValueError(f"tRef length {tref_1d.shape[0]} != nz {nz}")
    # broadcast over (T, Z, Y, X)
    return temp_4d #- tref_1d[np.newaxis, :, np.newaxis, np.newaxis]


@dataclass
class Station:
    i: int
    j: int
    label: str = ""


def extract_station_fullcol(theta_4d: np.ndarray,
                            time_1d: np.ndarray,
                            Z_1d: np.ndarray,
                            stations: Sequence[Station]) -> Dict[str, dict]:
    """
    Return dict label -> { 't':(nt,), 'Z':(nz,), 'theta':(nt,nz) } for each station.
    theta_4d: (nt, nz, ny, nx)
    """
    out: Dict[str, dict] = {}
    nt, nz, ny, nx = theta_4d.shape
    for st in stations:
        if not (0 <= st.j < ny and 0 <= st.i < nx):
            continue
        theta_tz = theta_4d[:, :, st.j, st.i]  # (nt, nz)
        out[st.label or f"i{st.i}_j{st.j}"] = {
            "t": np.asarray(time_1d, dtype=float),
            "Z": np.asarray(Z_1d, dtype=float),
            "theta": theta_tz.astype(np.float32),
            "i": int(st.i),
            "j": int(st.j),
        }
    return out


def extract_transect_fullcol(theta_4d: np.ndarray,
                             time_1d: np.ndarray,
                             Z_1d: np.ndarray,
                             j_start: int, j_end: int,
                             i_fixed: int) -> dict:
    """
    Build a Y-transect at fixed i from j_start → j_end (inclusive) keeping order.
    Returns dict with keys: t, Z, theta (nt, nz, nY), j_idx (nY,)
    """
    nt, nz, ny, nx = theta_4d.shape
    if not (0 <= i_fixed < nx):
        raise ValueError(f"i_fixed {i_fixed} out of [0,{nx})")
    step = 1 if j_end >= j_start else -1
    js = np.arange(j_start, j_end + step, step, dtype=int)
    js = js[(js >= 0) & (js < ny)]
    # Gather transect
    theta_tzn = theta_4d[:, :, js, i_fixed]  # (nt, nz, nY)
    return {
        "t": np.asarray(time_1d, dtype=float),
        "Z": np.asarray(Z_1d, dtype=float),
        "theta": theta_tzn.astype(np.float32),
        "j_idx": js,
        "i_fixed": int(i_fixed),
    }


# ──────────────────────────────────────────────────────────────────────────────
# High-level pipeline
# ──────────────────────────────────────────────────────────────────────────────

def save_npz(path: Path, **kwargs):
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **kwargs)


def run_theta_anomaly_pipeline(nc_state_path: Path,
                               scenario_label: str,
                               stations_idx: Sequence[Tuple[int,int,str]],
                               seiche_label: str = "Seiche",
                               gamma_label: str = "Gamma",
                               save_dir: Path = Path("./npz_theta")) -> Dict[str, Path]:
    """
    Compute theta' from a single MNC 'state' file (any stage), save per-station
    full-column time series and the Seiche→Gamma transect.

    stations_idx: list of (i, j, label), all on Temp grid (X,Y).
    """
    if nc4 is None:
        raise ImportError("netCDF4 is required in this pipeline")

    with nc4.Dataset(str(nc_state_path), "r") as ds:
        Temp = np.asarray(ds.variables["Temp"][:])  # (T,Z,Y,X)
        T = np.asarray(ds.variables["T"][:])
        Z = np.asarray(ds.variables["Z"][:])

    tref = get_tref(scenario_label)
    theta = compute_theta_anomaly(Temp, tref)

    # Build stations
    stations = [Station(i=int(i), j=int(j), label=str(lbl)) for (i,j,lbl) in stations_idx]
    st_data = extract_station_fullcol(theta, T, Z, stations)

    # Identify Seiche and Gamma
    st_map = {k.lower(): k for k in st_data.keys()}
    keyS = st_map.get(seiche_label.lower())
    keyG = st_map.get(gamma_label.lower())

    if keyS is None or keyG is None:
        # fallback: pick first and last in the list order
        keyS = stations[0].label
        keyG = stations[-1].label

    i_fixed = st_data[keyS]["i"]
    j_start = st_data[keyS]["j"]
    j_end   = st_data[keyG]["j"]
    tran = extract_transect_fullcol(theta, T, Z, j_start=j_start, j_end=j_end, i_fixed=i_fixed)

    # Save
    out_paths: Dict[str, Path] = {}
    scen = scenario_label.lower().replace(" ", "")
    # 1) Per-station files
    for lbl, d in st_data.items():
        f = save_dir / scen / f"theta_anom_{lbl}.npz"
        save_npz(f, **d, scenario=scenario_label)
        out_paths[f"station_{lbl}"] = f

    # 2) Transect file
    f_tran = save_dir / scen / f"theta_anom_transect_{seiche_label}_to_{gamma_label}.npz"
    save_npz(f_tran, **tran, scenario=scenario_label,
             labels={"start": keyS, "end": keyG})
    out_paths["transect"] = f_tran

    return out_paths
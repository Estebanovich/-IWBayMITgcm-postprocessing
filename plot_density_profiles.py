#!/usr/bin/env python3
"""
plot_density_profiles.py
========================
Figura de perfiles de densidad ρ(z) para los tres escenarios IWBay,
muestreados en la ubicación de la estación C (i=280, j=265).

Densidad calculada con la EOS lineal de MITgcm (mismo método que
energy_flux_IWBay.py):
    ρ = rhoNil · (1 − tAlpha·(T−tRef) + sBeta·(S−sRef))

Se grafica Δρ(z) = ρ(z) − ρ(z_superficie) para que todos los
escenarios compartan el mismo origen (Δρ=0 en superficie),
dado que el escenario realista tiene salinidad ≈33.6 y densidades
absolutas ~1024 kg/m³, mientras que los otros (~997 kg/m³).

Uso:
    /opt/anaconda3/bin/python3 plot_density_profiles.py
"""

import glob
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from netCDF4 import Dataset

# ── Rutas base ────────────────────────────────────────────────────────
BASE_K = Path("/Volumes/ESTEBAN_MIT/MITgcm/verification")
BASE_L = Path("/Volumes/Esteban_SSD/Maestría/MITgcm/verification")

FIGS_DIR = Path(__file__).resolve().parent / "figs"
FIGS_DIR.mkdir(exist_ok=True)

# ── Configuración de escenarios ───────────────────────────────────────
SCENARIOS = {
    "realistic": dict(
        base   = BASE_K / "BayIW_Rectan" / "run_expand",
        tRef   = 16.582,
        sRef   = 33.6,   # refSalt del notebook (S de superficie constante)
        tAlpha = 2e-4,
        sBeta  = 7.4e-4,
        rhoNil = 999.8,
        label  = "Realista\n(feb. climatológico)",
        color  = "#1f77b4",   # azul
        ls     = "-",
        lw     = 2.0,
    ),
    "2layer": dict(
        base   = BASE_K / "BayIW_Rectan_2layer" / "run_expand",
        tRef   = 11.4,
        sRef   = 0.0,
        tAlpha = 2e-4,
        sBeta  = 0.0,
        rhoNil = 999.8,
        label  = "Dos capas\n(perfil escalonado)",
        color  = "#ff7f0e",   # naranja
        ls     = "--",
        lw     = 2.2,
    ),
    "linear": dict(
        base   = BASE_L / "BayIW_Rectan_linear" / "run_expand",
        tRef   = 33.6,   # TREF del notebook (T_superficie del perfil lineal)
        sRef   = 0.0,
        tAlpha = 2e-4,
        sBeta  = 0.0,
        rhoNil = 999.8,
        label  = "Lineal\n($N^2$ uniforme)",
        color  = "#2ca02c",   # verde
        ls     = "-.",
        lw     = 2.2,
    ),
}

MNC_GLOB   = "mnc_000*"
STAGE_GLOB = "state.0000000000.t*.nc"
GRID_GLOB  = "grid.t*.nc"

# Estación C: iC = nx//2 = 280, jC = j_centro − radio = 315 − 50 = 265
I_C = 280
J_C = 265

# Profundidades de referencia (m)
H_BAY   = 164.0   # fondo de la bahía
H_OCEAN = 577.0   # fondo del océano (máximo del dominio)


# ══════════════════════════════════════════════════════════════════════
# Utilidades
# ══════════════════════════════════════════════════════════════════════
def eos_linear(T, S, tRef, sRef, tAlpha, sBeta, rhoNil):
    return rhoNil * (1.0 - tAlpha * (T - tRef) + sBeta * (S - sRef))


def find_station_tile(run_dir, i_global, j_global):
    """
    Encuentra el archivo de tile que contiene (i_global, j_global)
    y devuelve (filepath, j_local, i_local).

    Requiere cargar TODOS los archivos de estado para construir el mapa
    completo de tiles (igual que build_tile_map en energy_flux_IWBay.py).
    """
    all_files = []
    for d in sorted(glob.glob(str(run_dir / MNC_GLOB))):
        all_files.extend(sorted(glob.glob(str(Path(d) / STAGE_GLOB))))

    if not all_files:
        raise FileNotFoundError(f"No se encontraron archivos {STAGE_GLOB} en {run_dir}")

    tiles = []
    for f in all_files:
        with Dataset(f) as ds:
            X = ds.variables["X"][:].data.copy()
            Y = ds.variables["Y"][:].data.copy()
        tiles.append({"file": f, "X": X, "Y": Y})

    X_global = np.unique(np.concatenate([t["X"] for t in tiles]))
    Y_global = np.unique(np.concatenate([t["Y"] for t in tiles]))

    for t in tiles:
        j0 = int(np.searchsorted(Y_global, t["Y"][0]))
        i0 = int(np.searchsorted(X_global, t["X"][0]))
        ny = len(t["Y"]); nx = len(t["X"])
        if i0 <= i_global < i0 + nx and j0 <= j_global < j0 + ny:
            return t["file"], j_global - j0, i_global - i0

    raise ValueError(
        f"No se encontró el tile con (i={i_global}, j={j_global}) en {run_dir}"
    )


def read_profile_t0(run_dir, i_global, j_global):
    """
    Lee el perfil vertical de Temp y S en t=0 en (i_global, j_global).
    Retorna (Z_m, T_prof, S_prof) con Z_m positivo hacia abajo.
    """
    filepath, j_loc, i_loc = find_station_tile(run_dir, i_global, j_global)

    # Tomar el archivo del mismo directorio que tiene el tiempo correcto
    mnc_dir  = Path(filepath).parent
    all_files = sorted(glob.glob(str(mnc_dir / STAGE_GLOB)))

    # Abrir el primer archivo del stage (T[0] = 0 s)
    f = all_files[0]
    with Dataset(f) as ds:
        Z    = ds.variables["Z"][:].data.copy()         # (nz,) negativos
        T_all = ds.variables["Temp"][:].data.copy()     # (nt, nz, ny, nx)
        S_all = ds.variables["S"][:].data.copy()

    # t=0 es el primer paso de tiempo
    T_prof = T_all[0, :, j_loc, i_loc]
    S_prof = S_all[0, :, j_loc, i_loc]
    Z_m    = -Z   # positivo hacia abajo

    return Z_m, T_prof, S_prof


# ══════════════════════════════════════════════════════════════════════
# Generar figura
# ══════════════════════════════════════════════════════════════════════
def make_figure():
    fig, ax = plt.subplots(figsize=(6.5, 8))

    rho_profiles = {}

    for scen_name, cfg in SCENARIOS.items():
        if not cfg["base"].exists():
            print(f"[SKIP] {scen_name}: {cfg['base']} no disponible")
            continue

        try:
            Z_m, T_prof, S_prof = read_profile_t0(cfg["base"], I_C, J_C)
        except Exception as e:
            print(f"[ERROR] {scen_name}: {e}")
            continue

        rho = eos_linear(
            T_prof, S_prof,
            tRef=cfg["tRef"], sRef=cfg["sRef"],
            tAlpha=cfg["tAlpha"], sBeta=cfg["sBeta"],
            rhoNil=cfg["rhoNil"],
        )

        depth_axis = -Z_m   # negativo: superficie en 0, fondo en -H

        ax.plot(
            rho, depth_axis,
            color=cfg["color"], ls=cfg["ls"], lw=cfg["lw"],
            label=cfg["label"],
        )

        rho_profiles[scen_name] = {
            "Z_m": Z_m, "rho": rho,
            "depth_axis": depth_axis,
        }

        print(f"{scen_name:10s}: ρ_sup={rho[0]:.4f}  ρ_fondo={rho[-1]:.4f}  "
              f"Δρ={rho[-1]-rho[0]:.4f} kg/m³")

    # Líneas horizontales de referencia
    ax.axhline(-H_BAY,   color="gray",  ls=":",  lw=1.2,
               label=f"Fondo bahía ({H_BAY:.0f} m)")
    ax.axhline(-H_OCEAN, color="black", ls=":",  lw=1.2,
               label=f"Fondo océano ({H_OCEAN:.0f} m)")

    # Formato
    ax.set_xlabel(r"$\rho$  (kg m$^{-3}$)", fontsize=13)
    ax.set_ylabel("Profundidad (m)", fontsize=13)
    ax.set_title(r"Perfiles de densidad $\rho(z)$  —  $t = 0$",
                 fontsize=14, fontweight="bold")

    ax.set_ylim(-H_OCEAN - 20, 5)
    ax.legend(fontsize=10, framealpha=0.9, loc="lower right")
    ax.grid(True, alpha=0.25, color="gray")
    ax.tick_params(labelsize=11)

    fig.tight_layout()

    out = FIGS_DIR / "doc_density_profiles.png"
    fig.savefig(out, dpi=200, bbox_inches="tight",
                facecolor="white", edgecolor="none")
    plt.close(fig)
    print(f"\n[OK] Guardado: {out}")
    return str(out)


if __name__ == "__main__":
    make_figure()

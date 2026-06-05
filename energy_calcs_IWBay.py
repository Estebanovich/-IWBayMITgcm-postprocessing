#!/usr/bin/env python
"""
energy_calcs_IWBay.py
=====================
Calcula series de tiempo de energía para los tres escenarios IWBay
(dos capas, realista, lineal), análogo a energy_calcs_baroclinic.py
del paper SVB (Ramírez-Musalem et al.).

Para cada escenario calcula bay y nobay:
  KE    = 0.5 * rho0 * ∫∫∫ (u² + v² + w²) dV          [J]
  PE_BT = 0.5 * rho0 * g * ∫∫ η² dA                   [J]  barotropa (SSH)
  APE   = g * ∫∫∫ ρ_anom · z  dV                       [J]  baroclinica

La densidad para APE se obtiene de la EOS lineal del modelo:
  ρ = rhoNil * (1 - tAlpha*(T − tRef) + sBeta*(S − sRef))
  ρ_anom = ρ − rhoNil

Salida
------
npz_energy/
  2layer_energy_series.npz
  realistic_energy_series.npz
  linear_energy_series.npz

Cada archivo contiene:
  t_seconds, t_horas,
  ke_bay, ke_nobay,
  pe_bt_bay, pe_bt_nobay,
  ape_bay, ape_nobay,
  meta_json

Uso
---
  /opt/anaconda3/bin/python energy_calcs_IWBay.py
"""

import sys
from pathlib import Path
import numpy as np

# Agrega el directorio del script al path para importar MIT_DatProcesW
sys.path.insert(0, str(Path(__file__).resolve().parent))
from MIT_DatProcesW import guardar_energy_series_npz_etapas

# ─── Rutas base ───────────────────────────────────────────────
BASE_KARINA = Path("/Volumes/ESTEBAN_MIT/MITgcm/verification")
BASE_LINEAR = Path("/Volumes/Esteban_SSD/Maestría/MITgcm/verification")

SAVE_DIR  = Path(__file__).resolve().parent / "npz_energy"
KE_RHO_DIR = Path(__file__).resolve().parent / "npz_ke_rho"

# ─── Patrones de archivos ─────────────────────────────────────
STAGE_PATTERNS = (
    "state.0000000000.t*.nc",   # Etapa 1: forzado
    "state.0000007200.t*.nc",   # Etapa 2: libre
)

# ─── Parámetros físicos ───────────────────────────────────────
G     = 9.81    # m/s²
RHO_NIL = 999.8   # kg/m³  (rhoNil en PARM01/data de los experimentos IWBay)

# ─── Dominios de integración ──────────────────────────────────
# Océano profundo: toda la columna bajo la bahía (ny 0:323, nz 0:34)
# Bahía          : región de la bahía (ny 323:348, ni 273:285)
REGIONS = {
    "deep": dict(
        nz_sel  = slice(0, 34),    # niveles verticales (hasta ~500 m)
        y_slice = slice(0, 323),   # toda la fila sur del dominio
        x_slice = slice(None),     # todo el ancho
    ),
    "bay": dict(
        nz_sel  = slice(0, 34),
        y_slice = slice(323, 348), # filas de la bahía rectangular
        x_slice = slice(273, 285), # columnas de la bahía
    ),
}

# ─── Configuración por escenario ──────────────────────────────
# tRef y sRef deben coincidir con los de PARM01 en el archivo 'data'
# (verificados contra los datos del modelo).

# Dos capas: T uniforme 11.4 °C, sin salinidad
SCENARIOS = {
    "2layer": dict(
        base    = BASE_KARINA / "BayIW_Rectan_2layer",
        tRef    = 11.4,            # escalar — mismo nivel de referencia
        sRef    = 0.0,
        tAlpha  = 2e-4,
        sBeta   = 0.0,
        rhoNil  = RHO_NIL,
        available = True,
    ),
    # Realista: T y S del perfil climatológico de febrero
    "realistic": dict(
        base    = BASE_KARINA / "BayIW_Rectan",
        tRef    = 16.582,          # escalar (tRef uniforme en PARM01)
        sRef    = None,            # leer sRef desde data si se necesita
        tAlpha  = 2e-4,
        sBeta   = 7.4e-4,
        rhoNil  = RHO_NIL,
        available = True,
    ),
    # Lineal: en disco externo — ajustar ruta si está disponible
    "linear": dict(
        base    = BASE_LINEAR / "BayIW_Rectan_linear",
        tRef    = 11.4,            # verificar contra data file del escenario
        sRef    = 0.0,
        tAlpha  = 2e-4,
        sBeta   = 0.0,
        rhoNil  = RHO_NIL,
        available = (BASE_LINEAR / "BayIW_Rectan_linear").exists(),
    ),
}

# ─── Bucle principal ──────────────────────────────────────────
def main():
    SAVE_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Guardando resultados en: {SAVE_DIR}\n")

    for scen_name, cfg in SCENARIOS.items():
        if not cfg["available"]:
            print(f"[SKIP] {scen_name}: ruta no disponible ({cfg['base']})\n")
            continue

        print(f"{'='*60}")
        print(f"Escenario: {scen_name}")
        print(f"  base: {cfg['base']}")

        for region_name, region_kw in REGIONS.items():
            print(f"\n  Región: {region_name}")
            out_name = f"{scen_name}_{region_name}_energy_series.npz"

            # KE pre-calculado con densidad completa ρ = ρ_ref + ρ_anom
            ke_npz = KE_RHO_DIR / f"{scen_name}_KErho_{region_name}_region.npz"
            if not ke_npz.exists():
                print(f"  [AVISO] No se encontró KE pre-calculado: {ke_npz}")
                print(f"          Se usará KE con ρ₀ constante (aproximación de Boussinesq).")
                ke_npz = None

            try:
                guardar_energy_series_npz_etapas(
                    scenario_root   = cfg["base"],
                    scenario_label  = scen_name,
                    tRef_vec        = cfg["tRef"],
                    sRef_vec        = cfg.get("sRef"),
                    tAlpha          = cfg["tAlpha"],
                    sBeta           = cfg["sBeta"],
                    rhoNil          = cfg["rhoNil"],
                    subdir_bay      = "run_expand",
                    subdir_nobay    = "run_expand_nobay",
                    mnc_glob        = "mnc_00*",
                    stage_patterns  = STAGE_PATTERNS,
                    grid_pattern    = "grid.t*.nc",
                    nz_sel          = region_kw["nz_sel"],
                    y_slice         = region_kw["y_slice"],
                    x_slice         = region_kw["x_slice"],
                    ny_block        = 64,
                    rho0            = cfg["rhoNil"],
                    g               = G,
                    save_dir        = SAVE_DIR,
                    out_name        = out_name,
                    ke_npz_path     = ke_npz,
                )
            except Exception as exc:
                print(f"  [ERROR] {scen_name}/{region_name}: {exc}")

    print("\n[Listo] energy_calcs_IWBay.py completado.")


if __name__ == "__main__":
    main()

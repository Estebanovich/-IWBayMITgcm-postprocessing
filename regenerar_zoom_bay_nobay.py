"""
regenerar_zoom_bay_nobay.py
---------------------------
Genera los cubos zoom 2D (tiempo × Y × X) por separado para CON bahía
(run_expand) y SIN bahía (run_expand_nobay) — NO la diferencia — para que
`mapas_psd_dominio_bay_vs_nobay.py` pueda mapear la PSD por banda en cada caso.

Variables (las que consume mapas_psd_dominio):
    Eta  (superficie)   → {scen}_Eta_zoom_sfc_{src}.npz
    W    (z≈110 m)      → {scen}_W_zoom_z110m_{src}.npz
    Temp (z≈110 m)      → {scen}_Temp_zoom_z110m_{src}.npz
    U,V  (z≈110 m)      → {scen}_U_zoom_z110m_{src}.npz / {scen}_V_..._{src}.npz

src ∈ {bay, nobay}. Mismos parámetros geométricos que mapas_psd_dominio.py
(X_sym=150, Y_cut=420, tmin_horas=0) para que los slices J0..I1 coincidan.

Uso:
    python regenerar_zoom_bay_nobay.py                       # todo
    python regenerar_zoom_bay_nobay.py --vars eta w          # subset
    python regenerar_zoom_bay_nobay.py --source bay          # solo un caso
"""
import argparse
import resource
import sys
from pathlib import Path

try:
    _soft, _hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    resource.setrlimit(resource.RLIMIT_NOFILE, (min(4096, _hard), _hard))
except Exception:
    pass

_BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(_BASE))

from MIT_DatProcesW import (
    get_iwbay_paths,
    guardar_zoom_2d_npz,
    guardar_zoom_vel_unstagger_npz,
)

NPZ_DIR        = _BASE / "npz_out"
TMIN_HORAS     = 0.0          # mapas aplica su propio corte t≥27 h al cargar
X_SYM, Y_CUT   = 150, 420
DEPTH_M        = 110.0
STAGE_PATTERNS = ("state.0000000000.t*.nc", "state.0000007200.t*.nc")
SCENARIOS      = ["2layer", "linear", "realistic", "linear_2xwind"]


def _gen_scalar(scen, outdir_bay, outdir_nobay, varname, depth_m, source):
    guardar_zoom_2d_npz(
        scenario_label=scen,
        outdir_bay=outdir_bay,
        outdir_nobay=outdir_nobay,
        varname=varname,
        depth_m=depth_m,
        source=source,
        tmin_horas=TMIN_HORAS,
        save_dir=NPZ_DIR,
        stage_patterns=STAGE_PATTERNS,
        X_sym=X_SYM, Y_cut=Y_CUT,
    )


def _gen_vel(scen, outdir_bay, outdir_nobay, varname, source):
    guardar_zoom_vel_unstagger_npz(
        scenario_label=scen,
        outdir_bay=outdir_bay,
        outdir_nobay=outdir_nobay,
        varname=varname,
        depth_m=DEPTH_M,
        source=source,
        tmin_horas=TMIN_HORAS,
        save_dir=NPZ_DIR,
        stage_patterns=STAGE_PATTERNS,
        X_sym=X_SYM, Y_cut=Y_CUT,
    )


def main(vars_to_run, sources, scen_filter=None):
    paths   = get_iwbay_paths()
    scen_p  = paths["scenarios"]
    bay_dir, nobay_dir = paths["bay_dir"], paths["nobay_dir"]
    NPZ_DIR.mkdir(parents=True, exist_ok=True)

    scen_list = [s for s in SCENARIOS if (not scen_filter or s in set(scen_filter))]
    for scen in scen_list:
        outdir_bay   = Path(scen_p[scen]) / bay_dir
        outdir_nobay = Path(scen_p[scen]) / nobay_dir
        print(f"── {scen} ──")
        for src in sources:
            print(f"  [source={src}]")
            try:
                if "eta" in vars_to_run:
                    _gen_scalar(scen, outdir_bay, outdir_nobay, "Eta", None, src)
                if "w" in vars_to_run:
                    _gen_scalar(scen, outdir_bay, outdir_nobay, "W", DEPTH_M, src)
                if "temp" in vars_to_run:
                    _gen_scalar(scen, outdir_bay, outdir_nobay, "Temp", DEPTH_M, src)
                if "uv" in vars_to_run:
                    _gen_vel(scen, outdir_bay, outdir_nobay, "U", src)
                    _gen_vel(scen, outdir_bay, outdir_nobay, "V", src)
            except FileNotFoundError as exc:
                print(f"  [ERROR] MNC no encontrado: {exc}")
            except Exception as exc:
                print(f"  [ERROR] {type(exc).__name__}: {exc}")
        print()

    print("Listo. Cubos zoom guardados en:", NPZ_DIR)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Genera cubos zoom bahía/sin-bahía por separado.")
    ap.add_argument("--vars", nargs="+", default=["eta", "w", "temp", "uv"],
                    choices=["eta", "w", "temp", "uv"])
    ap.add_argument("--source", nargs="+", default=["bay", "nobay"],
                    choices=["bay", "nobay"])
    ap.add_argument("--scenarios", nargs="+", default=None,
                    help="Escenarios a procesar (default: todos). Ej: --scenarios linear_2xwind")
    args = ap.parse_args()
    main(set(args.vars), args.source, scen_filter=args.scenarios)

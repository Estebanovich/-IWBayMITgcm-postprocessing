"""
visualizar_espectros_metodologia.py
Series de tiempo + PSD para Δη, ΔT, Δw, Δu/Δv
Variables y estaciones definidas en metodología de tesis.
"""
from __future__ import annotations
import sys
import json
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import detrend, get_window
from pathlib import Path

BASE_DIR = Path("/Volumes/ESTEBAN_MIT/MITgcm/verification/Output_IWBay")
sys.path.insert(0, str(BASE_DIR))

from MIT_Data_Processig import comparar_escenarios_en_estacion
from MIT_DatProcesW import plot_anom_timeseries_and_spectrum_across_scenarios

# ══ CONFIGURATION ══════════════════════════════════════════════════════════════

NPZ_OUT_DIR   = BASE_DIR / "npz_out"
NPZ_BARO_DIR  = BASE_DIR / "npz_baro_full"
FIGS_DIR      = BASE_DIR / "figs" / "espectros_metodologia"
FIGS_DIR.mkdir(parents=True, exist_ok=True)

SCENARIOS     = ["linear", "2layer", "realistic"]
STATIONS      = ["Seiche", "A", "B", "C"]
DEPTHS        = [110.0, 250.0]

SEICHE_CPH    = 0.2495
CORIOLIS_F    = 0.0322
XLIM_CPH      = (0.0, 0.5)

SCENARIO_COLORS    = {"linear": "#1f77b4", "2layer": "#ff7f0e", "realistic": "#2ca02c"}
SCENARIO_LINESTYLE = {"linear": "-",        "2layer": "--",      "realistic": "-."}

# Rutas NPZ de Δη
ETA_SERIES_NPZ = {s: NPZ_OUT_DIR / f"{s}_series.npz"    for s in SCENARIOS}
ETA_ESPEC_NPZ  = {s: NPZ_OUT_DIR / f"{s}_espectros.npz" for s in SCENARIOS}

# Rutas NPZ de ΔT y ΔUV (flat, profundidad fija)
# Tags de profundidad usados en los nombres de archivo: 110m → "T110m", 250m → "T250m"
_DEPTH_TAG = {110.0: "110m", 250.0: "250m"}

def _temp_npz(scen: str, depth: float) -> Path:
    tag = _DEPTH_TAG[depth]
    return NPZ_OUT_DIR / f"{scen}_Temp_T{tag}_series.npz"

def _uv_npz(scen: str, depth: float) -> Path:
    tag = _DEPTH_TAG[depth]
    return NPZ_OUT_DIR / f"{scen}_UV_UV{tag}_series.npz"

def baro_path(scen: str, var: str, label: str) -> Path:
    return NPZ_BARO_DIR / scen / f"{var}_{label}_baroFULL.npz"


# ── helpers de espectros ──────────────────────────────────────────────────────

def _hann_psd(y: np.ndarray, dt_s: float) -> tuple[np.ndarray, np.ndarray]:
    """Devuelve (f_cph, PSD) usando ventana Hann. Unidades: [y]² cph⁻¹."""
    N   = len(y)
    win = get_window("hann", N, fftbins=True)
    U_w = float((win ** 2).sum())
    Y   = np.fft.rfft(y * win)
    PSD = (np.abs(Y) ** 2) / (U_w * (1.0 / dt_s)) * 3600.0
    f   = np.fft.rfftfreq(N, d=dt_s) * 3600.0
    return f, PSD


# ══ FIGURA 1 — Δη series + PSD ═════════════════════════════════════════════════

def fig1_eta():
    """Fig. 1: Δη series temporales + PSD — todas las estaciones, comparación de escenarios."""
    escenarios_npz = {
        scen: {
            "series":    str(ETA_SERIES_NPZ[scen]),
            "espectros": str(ETA_ESPEC_NPZ[scen]),
        }
        for scen in SCENARIOS
        if ETA_SERIES_NPZ[scen].exists() and ETA_ESPEC_NPZ[scen].exists()
    }
    if not escenarios_npz:
        print("[fig1_eta] No se encontraron NPZ de Δη. Saltar.")
        return

    for stn in STATIONS:
        comparar_escenarios_en_estacion(
            escenarios_npz=escenarios_npz,
            estacion_label=stn,
            seiche_freq_cph=SEICHE_CPH,
            coriolis_f=CORIOLIS_F,
            xlim_cph=XLIM_CPH,
            scenario_colors=SCENARIO_COLORS,
            titulo_suffix=f"Estación {stn}",
        )
        plt.savefig(FIGS_DIR / f"fig1_eta_{stn}.pdf", bbox_inches="tight")
        plt.close()


# ══ FIGURA 2 — ΔT series + PSD (flat NPZ) ══════════════════════════════════════

def fig2_temperatura():
    """Fig. 2: ΔT series + PSD — los 3 escenarios, por estación y profundidad."""
    depth_tag = {110.0: "T110m", 250.0: "T250m"}

    for stn in STATIONS:
        for depth in DEPTHS:
            tag = depth_tag[depth]
            # cargar series de los escenarios disponibles
            series = {}
            for scen in SCENARIOS:
                p = _temp_npz(scen, depth)
                if not p.exists():
                    continue
                d = np.load(p, allow_pickle=True)
                t_key = f"{stn}_t_horas"
                v_key = f"{stn}_{tag}"
                if t_key not in d.files or v_key not in d.files:
                    print(f"[fig2] {scen} {stn} {depth}m: claves no encontradas en {p.name}")
                    continue
                series[scen] = {
                    "t": np.asarray(d[t_key], dtype=float),
                    "y": np.asarray(d[v_key], dtype=float),
                }

            if not series:
                print(f"[fig2] No datos para {stn} {depth}m. Saltar.")
                continue

            fig, (ax_ts, ax_sp) = plt.subplots(2, 1, figsize=(10, 7), sharex=False)

            for scen, sd in series.items():
                t_h = sd["t"]
                y   = detrend(sd["y"], type="linear")
                dt_s = float(np.median(np.diff(t_h))) * 3600.0
                f_cph, PSD = _hann_psd(y, dt_s)

                col = SCENARIO_COLORS.get(scen, "k")
                ls  = SCENARIO_LINESTYLE.get(scen, "-")
                ax_ts.plot(t_h, y,   color=col, ls=ls, lw=1.3, label=scen)
                ax_sp.plot(f_cph, PSD, color=col, ls=ls, lw=1.3, label=scen)

            ax_ts.set_xlabel("Tiempo (h)")
            ax_ts.set_ylabel("ΔT (°C)")
            ax_ts.set_title(f"ΔT — estación {stn} — z≈{depth:.0f} m")
            ax_ts.legend(fontsize=8); ax_ts.grid(ls=":")

            # set log scale after plotting so matplotlib sees the data range
            if any(line.get_ydata().max() > 0 for line in ax_sp.get_lines()):
                ax_sp.set_yscale("log")
            ax_sp.axvline(SEICHE_CPH, color="k",    ls="--", lw=0.8, label="seiche")
            ax_sp.axvline(CORIOLIS_F, color="gray", ls="--", lw=0.8, label="f₀")
            ax_sp.set_xlim(*XLIM_CPH)
            ax_sp.set_xlabel("Frecuencia (cph)")
            ax_sp.set_ylabel("PSD(ΔT) [°C² cph⁻¹]")
            ax_sp.legend(fontsize=8); ax_sp.grid(True, which="both", ls=":")
            fig.tight_layout()
            fig.savefig(FIGS_DIR / f"fig2_temp_{stn}_{int(depth)}m.pdf", bbox_inches="tight")
            plt.close(fig)


# ══ FIGURA 3 — Δw baroclinica series + PSD ═════════════════════════════════════

def _plot_w_baroclinico_ts_psd(
    scenario_paths: dict[str, Path],
    station_label: str,
    depth_m: float = 110.0,
    freq_cph_max: float = 0.5,
    seiche_freq_cph: float = SEICHE_CPH,
    coriolis_cph: float = CORIOLIS_F,
) -> plt.Figure:
    """Series temporales + PSD de la componente baroclinica de Δw a profundidad fija."""
    fig, (ax_ts, ax_sp) = plt.subplots(2, 1, figsize=(10, 7), sharex=False)

    for scen, path in scenario_paths.items():
        if not Path(path).exists():
            continue
        d   = np.load(path, allow_pickle=True)
        t_s = np.asarray(d["t"],           dtype=float)
        RC  = np.asarray(d["RC"],          dtype=float)
        bc  = np.asarray(d["baroclinica"], dtype=float)

        kz   = int(np.argmin(np.abs(RC + abs(depth_m))))
        zref = float(RC[kz])
        t_h  = t_s / 3600.0
        y    = detrend(bc[:, kz], type="linear")

        dt_s = float(np.median(np.diff(t_s))) if len(t_s) > 1 else 1.0
        f_cph, PSD = _hann_psd(y, dt_s)

        col = SCENARIO_COLORS.get(scen, "k")
        ls  = SCENARIO_LINESTYLE.get(scen, "-")
        ax_ts.plot(t_h, y,    color=col, ls=ls, lw=1.3, label=f"{scen} (z≈{abs(zref):.0f}m)")
        ax_sp.plot(f_cph, PSD, color=col, ls=ls, lw=1.3, label=scen)

    ax_ts.set_xlabel("Tiempo (h)")
    ax_ts.set_ylabel("Δw baroclinico (m s⁻¹)")
    ax_ts.set_title(f"Δw baroclinico — estación {station_label} — z≈{depth_m:.0f} m")
    ax_ts.legend(fontsize=8); ax_ts.grid(ls=":")

    ax_sp.set_yscale("log")
    ax_sp.axvline(seiche_freq_cph, color="k",    ls="--", lw=0.8, label="seiche")
    ax_sp.axvline(coriolis_cph,    color="gray", ls="--", lw=0.8, label="f₀")
    ax_sp.set_xlim(0, freq_cph_max)
    ax_sp.set_xlabel("Frecuencia (cph)")
    ax_sp.set_ylabel("PSD(Δw) [m² s⁻² cph⁻¹]")
    ax_sp.legend(fontsize=8); ax_sp.grid(True, which="both", ls=":")
    fig.tight_layout()
    return fig


def fig3_w_baroclinico():
    """Fig. 3: Δw baroclinica series + PSD — todos los escenarios, por estación."""
    for stn in STATIONS:
        for depth in DEPTHS:
            paths = {
                s: baro_path(s, "W", stn)
                for s in SCENARIOS
                if baro_path(s, "W", stn).exists()
            }
            if not paths:
                print(f"[fig3] No NPZ para W_{stn}. Saltar.")
                continue
            fig = _plot_w_baroclinico_ts_psd(paths, stn, depth_m=depth)
            fig.savefig(FIGS_DIR / f"fig3_w_{stn}_{int(depth)}m.pdf", bbox_inches="tight")
            plt.close(fig)


# ══ FIGURA 4 — Espectros rotatorios Δu+iΔv (flat UV NPZ) ══════════════════════

def _plot_rotary_ts_psd(
    station_label: str,
    depth_m: float = 110.0,
    freq_cph_max: float = 0.5,
    seiche_freq_cph: float = SEICHE_CPH,
    coriolis_cph: float = CORIOLIS_F,
) -> plt.Figure:
    """PSD rotatorio CW (f<0) y CCW (f>0) de la velocidad Δu+iΔv (flat NPZ)."""
    depth_tag = {110.0: "110m", 250.0: "250m"}
    tag = depth_tag[depth_m]
    u_key = f"{station_label}_U{tag}"
    v_key = f"{station_label}_V{tag}"
    t_key = f"{station_label}_t_horas"

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.set_yscale("log")

    for scen in SCENARIOS:
        p = _uv_npz(scen, depth_m)
        if not p.exists():
            continue
        d = np.load(p, allow_pickle=True)
        if t_key not in d.files or u_key not in d.files or v_key not in d.files:
            print(f"[fig4] {scen} {station_label} {depth_m}m: claves no encontradas")
            continue

        t_h = np.asarray(d[t_key], dtype=float)
        U   = detrend(np.asarray(d[u_key], dtype=float), type="linear")
        V   = detrend(np.asarray(d[v_key], dtype=float), type="linear")
        N   = len(U)
        dt_s = float(np.median(np.diff(t_h))) * 3600.0

        win  = get_window("hann", N, fftbins=True)
        U_w  = float((win ** 2).sum())
        W_c  = np.fft.fft((U + 1j * V) * win)
        f_s  = np.fft.fftfreq(N, d=dt_s)
        f_cph = f_s * 3600.0
        PSD  = np.abs(W_c) ** 2 / (U_w * (1.0 / dt_s)) * 3600.0

        pos   = f_cph > 0
        neg   = f_cph < 0
        f_ccw =  f_cph[pos]
        f_cw  =  np.abs(f_cph[neg][::-1])
        p_ccw =  PSD[pos]
        p_cw  =  PSD[neg][::-1]

        col = SCENARIO_COLORS.get(scen, "k")
        ax.plot(f_cw,  p_cw,  color=col, ls="-",  lw=1.4, label=f"{scen} CW")
        ax.plot(f_ccw, p_ccw, color=col, ls="--", lw=1.0, alpha=0.75, label=f"{scen} CCW")

    ax.axvline(seiche_freq_cph, color="k",    ls=":", lw=0.8, label="seiche")
    ax.axvline(coriolis_cph,    color="gray", ls=":", lw=0.8, label="f₀")
    ax.set_xlim(0, freq_cph_max)
    ax.set_xlabel("Frecuencia (cph)")
    ax.set_ylabel("PSD(Δu+iΔv) [m² s⁻² cph⁻¹]")
    ax.set_title(f"Espectros rotatorios CW/CCW — estación {station_label} — z≈{depth_m:.0f} m")
    ax.legend(fontsize=8, ncols=2); ax.grid(True, which="both", ls=":")
    fig.tight_layout()
    return fig


def fig4_rotary_uv():
    """Fig. 4: Espectros rotatorios Δu+iΔv — todos los escenarios, por estación."""
    for stn in STATIONS:
        fig = _plot_rotary_ts_psd(stn, depth_m=DEPTHS[0])
        fig.savefig(FIGS_DIR / f"fig4_rotary_{stn}_{int(DEPTHS[0])}m.pdf", bbox_inches="tight")
        plt.close(fig)


# ══ MAIN ═══════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import matplotlib
    matplotlib.use("Agg")

    print("fig1: Δη series + PSD")
    fig1_eta()
    print("fig2: ΔT series + PSD")
    fig2_temperatura()
    print("fig3: Δw baroclinica series + PSD")
    fig3_w_baroclinico()
    print("fig4: espectros rotatorios CW/CCW")
    fig4_rotary_uv()
    print("Figuras guardadas en:", FIGS_DIR)

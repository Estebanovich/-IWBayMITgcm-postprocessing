# Visualización de Series Temporales y Espectros — Metodología de Tesis

> **Para ejecución agentiva:** usa `superpowers:executing-plans` o `superpowers:subagent-driven-development`.
> Los pasos usan sintaxis de checkbox (`- [ ]`) para rastrear progreso.

**Goal:** Crear o refactorizar un script Python `visualizar_espectros_metodologia.py` que produzca figuras publication-ready de series de tiempo + PSD para las 5 variables de la metodología (Δη, Δw, Δu/Δv, ΔT) en las estaciones definidas, comparando los 3 escenarios.

**Architecture:** Un script orquestador que reutiliza funciones existentes de `MIT_DatProcesW.py` y `MIT_Data_Processig.py`, más dos funciones nuevas para Δw baroclinica y espectros rotatorios. 4 figuras multi-panel, una por variable. Todo configurable desde un bloque CONFIGURATION al inicio del script.

**Tech Stack:** Python 3.11+, numpy, matplotlib, scipy.signal (`detrend`, `get_window`). Funciones existentes: `MIT_DatProcesW.plot_anom_timeseries_and_spectrum_across_scenarios`, `MIT_DatProcesW.comparar_escenarios_W_en_todas_estaciones_combinado`, `MIT_Data_Processig.comparar_escenarios_en_estacion`.

---

## Mapa de archivos

| Archivo | Acción | Responsabilidad |
|---|---|---|
| `visualizar_espectros_metodologia.py` | **Crear** | Script orquestador principal |
| `MIT_DatProcesW.py` | Solo leer | Fuente de funciones de graficado existentes |
| `MIT_Data_Processig.py` | Solo leer | `comparar_escenarios_en_estacion` para Δη |
| `npz_out/{scen}_series.npz` | Leer | Series temporales de Δη por estación |
| `npz_out/{scen}_espectros.npz` | Leer | PSD de Δη (Hz⁻¹; ploteo aplica ×3600) |
| `npz_theta/{scen}_hovThetaAnom_*.npz` | Leer | ΔT Hovmöller: `anom (nt,nz,nst)`, `t_horas`, `RC` |
| `npz_baro_full/{scen}/W_{label}_baroFULL.npz` | Leer | Δw columna completa: `baroclinica (nt,nz)`, `t`, `RC` |
| `npz_baro_full/{scen}/U_{label}_baroFULL.npz` | Leer | Δu columna completa |
| `npz_baro_full/{scen}/V_{label}_baroFULL.npz` | Leer | Δv columna completa |
| `figs/espectros_metodologia/` | Crear | Directorio de salida de figuras |

---

## Constantes físicas y configuración

```
SEICHE_CPH  = 0.2495      # frecuencia dominante del seiche (obs.)
CORIOLIS_F  = 0.0322      # frecuencia inercial f₀ (cph)
BAND_NI     = (0.028, 0.060)  # banda inercial (cph)
BAND_SEICHE = (0.220, 0.280)  # banda del seiche (cph)
XLIM_CPH    = (0.0, 0.5)  # eje frecuencia en figuras
DEPTHS      = [110.0, 250.0]  # profundidades objetivo
STATIONS    = ['Seiche', 'A', 'B', 'C','Omega']
stations = [
        {"label":"Seiche", "i":int(iS1), "j":int(jS1), "color":"#9d02d7"},{"label":"A",      "i":int(iA), "j":int(jA), "color":"#ea5f94"},
        {"label":"B",      "i":int(iB), "j":int(jB), "color":"#0000ff"},
        {"label":"C",      "i":int(iC), "j":int(jC), "color":"#fa8775"},
        {"label":"Omega", "i":int(iO), "j":int(jO), "color":"cyan"},]
SCENARIO_COLORS = {'linear': '#1f77b4', '2layer': '#ff7f0e', 'realistic': '#2ca02c'}
LINESTYLES  = {'linear': '-', '2layer': '--', 'realistic': '-.'}
```

---

## Task 1: Bloque CONFIGURATION y esqueleto del script

**Files:**
- Create: `visualizar_espectros_metodologia.py`

- [ ] **Step 1: Crear el esqueleto con el bloque de configuración**

```python
"""
visualizar_espectros_metodologia.py
Series de tiempo + PSD para Δη, ΔT, Δw, Δu/Δv
Variables y estaciones definidas en metodología de tesis.
"""
from __future__ import annotations
import os
import sys
import json
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import detrend, get_window
from pathlib import Path

# ── directorio de este script ─────────────────────────────────────────
BASE_DIR = Path("/Volumes/ESTEBAN_MIT/MITgcm/verification/Output_IWBay")
sys.path.insert(0, str(BASE_DIR))

# ── imports de funciones existentes ──────────────────────────────────
from MIT_Data_Processig import comparar_escenarios_en_estacion
from MIT_DatProcesW import (
    plot_anom_timeseries_and_spectrum_across_scenarios,
    plot_anom_timeseries_and_spectrum_all_stations,
)

# ══ CONFIGURATION ════════════════════════════════════════════════════════════

NPZ_OUT_DIR   = BASE_DIR / "npz_out"
NPZ_THETA_DIR = BASE_DIR / "npz_theta"
NPZ_BARO_DIR  = BASE_DIR / "npz_baro_full"
FIGS_DIR      = BASE_DIR / "figs" / "espectros_metodologia"
FIGS_DIR.mkdir(parents=True, exist_ok=True)

SCENARIOS     = ["linear", "2layer", "realistic"]
STATIONS      = ["Seiche", "A", "B", "C"]
DEPTHS        = [110.0, 250.0]   # profundidades objetivo en metros

SEICHE_CPH    = 0.2495
CORIOLIS_F    = 0.0322
XLIM_CPH      = (0.0, 0.5)

SCENARIO_COLORS    = {"linear": "#1f77b4", "2layer": "#ff7f0e", "realistic": "#2ca02c"}
SCENARIO_LINESTYLE = {"linear": "-",       "2layer": "--",       "realistic": "-."}

# ── Rutas NPZ de Δη (ya existen) ─────────────────────────────────────
ETA_SERIES_NPZ  = {s: NPZ_OUT_DIR / f"{s}_series.npz"   for s in SCENARIOS}
ETA_ESPEC_NPZ   = {s: NPZ_OUT_DIR / f"{s}_espectros.npz" for s in SCENARIOS}

# ── Rutas NPZ de ΔT Hovmöller ─────────────────────────────────────────
# Patrón esperado: npz_theta/{scen}_hovThetaAnom_bay_Temp.npz
# Si no existen para un escenario, hay que generarlos (ver Task 2 notas).
THETA_HOV_NPZ = {
    s: NPZ_THETA_DIR / f"{s}_hovThetaAnom_bay_Temp.npz"
    for s in SCENARIOS
}

# ── Rutas NPZ de baroclinica (W, U, V) ────────────────────────────────
# Patrón: npz_baro_full/{scen}/{var}_{label}_baroFULL.npz
def baro_path(scen: str, var: str, label: str) -> Path:
    return NPZ_BARO_DIR / scen / f"{var}_{label}_baroFULL.npz"


if __name__ == "__main__":
    fig1_eta()
    fig2_temperatura()
    fig3_w_baroclinico()
    fig4_rotary_uv()
    print("Figuras guardadas en:", FIGS_DIR)
```

- [ ] **Step 2: Verificar que las rutas NPZ existen**

```bash
python - <<'EOF'
from pathlib import Path
BASE = Path("/Volumes/ESTEBAN_MIT/MITgcm/verification/Output_IWBay")
for scen in ["linear","2layer","realistic"]:
    for fpath in [
        BASE / "npz_out" / f"{scen}_series.npz",
        BASE / "npz_out" / f"{scen}_espectros.npz",
        BASE / "npz_theta" / f"{scen}_hovThetaAnom_bay_Temp.npz",
    ]:
        status = "OK" if fpath.exists() else "MISSING"
        print(f"[{status}] {fpath.name}")
    for stn in ["Seiche","A","B","C"]:
        for var in ["W","U","V"]:
            p = BASE / "npz_baro_full" / scen / f"{var}_{stn}_baroFULL.npz"
            status = "OK" if p.exists() else "MISSING"
            print(f"  [{status}] {p.relative_to(BASE)}")
EOF
```

Expected: todos los `npz_out` y `npz_baro_full` muestran OK. Si algún `npz_theta` dice MISSING, ver Task 2 nota sobre generación.

- [ ] **Step 3: Commit esqueleto**

```bash
git add visualizar_espectros_metodologia.py
git commit -m "feat: esqueleto script visualizacion espectros metodologia"
```

---

## Task 2: Figura 1 — Δη series + PSD

**Files:**
- Modify: `visualizar_espectros_metodologia.py`

**Fuente de datos:** `npz_out/{scen}_series.npz` y `npz_out/{scen}_espectros.npz`
**Función existente:** `MIT_Data_Processig.comparar_escenarios_en_estacion`

- [ ] **Step 1: Implementar `fig1_eta()`**

Añadir al script:

```python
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
```

- [ ] **Step 2: Ejecutar y verificar que genera PDFs**

```bash
cd /Volumes/ESTEBAN_MIT/MITgcm/verification/Output_IWBay
python -c "
import visualizar_espectros_metodologia as v
v.fig1_eta()
"
```
Expected: crea `figs/espectros_metodologia/fig1_eta_Seiche.pdf`, `fig1_eta_A.pdf`, etc. Verificar que los picos de seiche a 0.2495 cph son visibles.

- [ ] **Step 3: Commit**

```bash
git add visualizar_espectros_metodologia.py
git commit -m "feat: fig1_eta series + PSD Δη por estación"
```

---

## Task 3: Figura 2 — ΔT series + PSD (z ≈ 110 m y 250 m)

**Files:**
- Modify: `visualizar_espectros_metodologia.py`

**Fuente de datos:** `npz_theta/{scen}_hovThetaAnom_bay_Temp.npz`
**Keys en NPZ:** `t_horas (nt,)`, `RC (nz,)`, `anom (nt, nz, nst)`, `labels`, `colors`, `meta_json`
**Función existente:** `plot_anom_timeseries_and_spectrum_across_scenarios` (MIT_DatProcesW, línea 7871)

> **Nota sobre NPZ faltantes:** Si `{scen}_hovThetaAnom_bay_Temp.npz` no existe para un escenario, generarlo con:
> ```python
> from MIT_DatProcesW import guardar_theta_anoma_npz_escenario_unico
> guardar_theta_anoma_npz_escenario_unico(
>     nc_paths_bay   = sorted(Path(BAY_DIR).glob("mnc_00*/state.*.t*.nc")),
>     nc_paths_nobay = sorted(Path(NOBAY_DIR).glob("mnc_00*/state.*.t*.nc")),
>     scenario_label = "linear",
>     stations       = STATIONS_IDX,   # lista de Station(i,j,label)
>     save_dir       = str(NPZ_THETA_DIR),
> )
> ```
> Requiere los directorios MNC del modelo en disco.

- [ ] **Step 1: Implementar `fig2_temperatura()`**

```python
def fig2_temperatura():
    """Fig. 2: ΔT series + PSD — todos los escenarios, por estación, z ≈ 110 y 250 m."""
    # mapa {scen: npz_path} con solo los que existen
    theta_map = {
        s: str(THETA_HOV_NPZ[s])
        for s in SCENARIOS
        if THETA_HOV_NPZ[s].exists()
    }
    if not theta_map:
        print("[fig2_temperatura] No se encontraron NPZ de ΔT. Saltar.")
        return

    for stn in STATIONS:
        for depth in DEPTHS:
            try:
                plot_anom_timeseries_and_spectrum_across_scenarios(
                    scenario_npz_map=theta_map,
                    station=stn,
                    depth_m=depth,
                    apply_hann=True,
                    freq_cph_max=XLIM_CPH[1],
                    seiche_freq_cph=SEICHE_CPH,
                )
                plt.savefig(
                    FIGS_DIR / f"fig2_temp_{stn}_{int(depth)}m.pdf",
                    bbox_inches="tight",
                )
                plt.close()
            except Exception as exc:
                print(f"[fig2] {stn} {depth}m error: {exc}")
```

- [ ] **Step 2: Ejecutar y verificar**

```bash
python -c "
import visualizar_espectros_metodologia as v
v.fig2_temperatura()
"
```
Expected: PDFs en `figs/espectros_metodologia/fig2_temp_*.pdf`. Verificar que hay picos en la banda inercial (0.03–0.06 cph) y en el seiche (0.25 cph).

- [ ] **Step 3: Commit**

```bash
git add visualizar_espectros_metodologia.py
git commit -m "feat: fig2_temperatura ΔT series + PSD"
```

---

## Task 4: Figura 3 — Δw baroclinica series + PSD

**Files:**
- Modify: `visualizar_espectros_metodologia.py`

**Fuente de datos:** `npz_baro_full/{scen}/W_{label}_baroFULL.npz`
**Keys:** `t (nt,)` en segundos, `RC (nz,)` en metros (negativos), `barotropica (nt,)`, `baroclinica (nt, nz)`

Nueva función `_plot_w_baroclinico_ts_psd` que replica el patrón de `plot_anom_timeseries_and_spectrum_across_scenarios` pero para el formato baroFULL.

- [ ] **Step 1: Implementar `_plot_w_baroclinico_ts_psd()` y `fig3_w_baroclinico()`**

```python
def _plot_w_baroclinico_ts_psd(
    scenario_paths: dict[str, Path],   # {scen: path_to_W_{label}_baroFULL.npz}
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
        d    = np.load(path, allow_pickle=True)
        t_s  = np.asarray(d["t"], dtype=float)          # segundos
        RC   = np.asarray(d["RC"], dtype=float)          # negativos
        bc   = np.asarray(d["baroclinica"], dtype=float) # (nt, nz)

        # profundidad más cercana
        kz  = int(np.argmin(np.abs(RC + abs(depth_m))))
        zref = float(RC[kz])
        t_h  = t_s / 3600.0
        y    = bc[:, kz]
        y    = detrend(y, type="linear")

        # PSD Welch/Parseval (Hann window)
        N    = len(y)
        dt_s = float(np.median(np.diff(t_s))) if N > 1 else 1.0
        win  = get_window("hann", N, fftbins=True)
        U_w  = float((win**2).sum())
        Y    = np.fft.rfft(y * win)
        PSD  = (np.abs(Y)**2) / (U_w * (1.0 / dt_s)) * 3600.0   # m² s⁻² cph⁻¹
        f_cph = np.fft.rfftfreq(N, d=dt_s) * 3600.0

        col = SCENARIO_COLORS.get(scen, "k")
        ls  = SCENARIO_LINESTYLE.get(scen, "-")
        ax_ts.plot(t_h, y,   color=col, ls=ls, lw=1.3, label=f"{scen} (z≈{abs(zref):.0f}m)")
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
            fig.savefig(
                FIGS_DIR / f"fig3_w_{stn}_{int(depth)}m.pdf",
                bbox_inches="tight",
            )
            plt.close(fig)
```

- [ ] **Step 2: Ejecutar y verificar**

```bash
python -c "
import visualizar_espectros_metodologia as v
v.fig3_w_baroclinico()
"
```
Expected: PDFs `fig3_w_Seiche_110m.pdf`, etc. Verificar que la PSD tiene picos coherentes con los de ΔT.

- [ ] **Step 3: Commit**

```bash
git add visualizar_espectros_metodologia.py
git commit -m "feat: fig3 Δw baroclinica series + PSD por estación"
```

---

## Task 5: Figura 4 — Espectros rotatorios Δu + iΔv (CW/CCW)

**Files:**
- Modify: `visualizar_espectros_metodologia.py`

**Fuente de datos:** `npz_baro_full/{scen}/U_{label}_baroFULL.npz` + `V_{label}_baroFULL.npz`
**Keys:** `t`, `RC`, `baroclinica (nt, nz)`

Espectros rotatorios: FFT compleja w = Δu + iΔv → f > 0 = CCW, f < 0 = CW.
Este código ya existe en `Espectros.ipynb` sección 10.2.

- [ ] **Step 1: Implementar `_plot_rotary_ts_psd()` y `fig4_rotary_uv()`**

```python
def _plot_rotary_ts_psd(
    u_paths: dict[str, Path],   # {scen: path_to_U_{label}_baroFULL.npz}
    v_paths: dict[str, Path],   # {scen: path_to_V_{label}_baroFULL.npz}
    station_label: str,
    depth_m: float = 110.0,
    freq_cph_max: float = 0.5,
    seiche_freq_cph: float = SEICHE_CPH,
    coriolis_cph: float = CORIOLIS_F,
) -> plt.Figure:
    """PSD rotatorio CW (f<0) y CCW (f>0) de la velocidad baroclinica Δu+iΔv."""
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.set_yscale("log")

    for scen in SCENARIOS:
        if scen not in u_paths or scen not in v_paths:
            continue
        du = np.load(u_paths[scen], allow_pickle=True)
        dv = np.load(v_paths[scen], allow_pickle=True)

        t_s = np.asarray(du["t"], dtype=float)
        RC  = np.asarray(du["RC"], dtype=float)
        kz  = int(np.argmin(np.abs(RC + abs(depth_m))))

        U = detrend(np.asarray(du["baroclinica"], dtype=float)[:, kz], type="linear")
        V = detrend(np.asarray(dv["baroclinica"], dtype=float)[:, kz], type="linear")
        N = len(U)
        dt_s = float(np.median(np.diff(t_s))) if N > 1 else 1.0

        win = get_window("hann", N, fftbins=True)
        U2  = float((win**2).sum())
        W_c = np.fft.fft((U + 1j * V) * win)   # FFT completa (no rfft)
        f_s = np.fft.fftfreq(N, d=dt_s)         # Hz
        f_cph = f_s * 3600.0

        PSD = np.abs(W_c)**2 / (U2 * (1.0 / dt_s)) * 3600.0   # m² s⁻² cph⁻¹

        pos = f_cph > 0
        neg = f_cph < 0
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
        for depth in [DEPTHS[0]]:   # solo 110 m para rotatorios
            u_paths = {s: baro_path(s, "U", stn) for s in SCENARIOS if baro_path(s, "U", stn).exists()}
            v_paths = {s: baro_path(s, "V", stn) for s in SCENARIOS if baro_path(s, "V", stn).exists()}
            if not u_paths or not v_paths:
                print(f"[fig4] No NPZ para UV_{stn}. Saltar.")
                continue
            fig = _plot_rotary_ts_psd(u_paths, v_paths, stn, depth_m=depth)
            fig.savefig(
                FIGS_DIR / f"fig4_rotary_{stn}_{int(depth)}m.pdf",
                bbox_inches="tight",
            )
            plt.close(fig)
```

- [ ] **Step 2: Ejecutar y verificar**

```bash
python -c "
import visualizar_espectros_metodologia as v
v.fig4_rotary_uv()
"
```
Expected: PDFs `fig4_rotary_Seiche_110m.pdf`, etc. Verificar que las curvas CW dominan en la banda inercial (rotación anticiclónica en el hemisferio norte → CW/CW dominante por encima de f₀).

- [ ] **Step 3: Commit**

```bash
git add visualizar_espectros_metodologia.py
git commit -m "feat: fig4 espectros rotatorios CW/CCW Δu+iΔv"
```

---

## Task 6: Ejecución integrada y verificación final

**Files:**
- Modify: `visualizar_espectros_metodologia.py`

- [ ] **Step 1: Ejecutar script completo**

```bash
cd /Volumes/ESTEBAN_MIT/MITgcm/verification/Output_IWBay
python visualizar_espectros_metodologia.py
```
Expected: "Figuras guardadas en: .../figs/espectros_metodologia"

- [ ] **Step 2: Verificar archivos generados**

```bash
ls -lh figs/espectros_metodologia/
```
Expected: al menos 4×4 PDFs (una figura por estación × variable). Mínimo esperado:
```
fig1_eta_Seiche.pdf   fig1_eta_A.pdf   fig1_eta_B.pdf   fig1_eta_C.pdf
fig2_temp_*.pdf       (hasta 8 = 4 estaciones × 2 profundidades)
fig3_w_*.pdf          (hasta 8)
fig4_rotary_*.pdf     (4 = una por estación a 110m)
```

- [ ] **Step 3: Verificar consistencia espectral cruzada**

En las figuras de PSD, confirmar que:
- El pico del seiche aparece en ~0.2495 cph en Δη, Δw, ΔT (especialmente en estaciones dentro de la bahía)
- La banda inercial (~0.03–0.06 cph) es visible en Δu+iΔv con dominancia CW
- Las unidades son correctas: Δη → m² cph⁻¹, Δw → m² s⁻² cph⁻¹, ΔT → °C² cph⁻¹

- [ ] **Step 4: Commit final**

```bash
git add visualizar_espectros_metodologia.py figs/espectros_metodologia/
git commit -m "feat: script completo visualizacion espectros metodologia — 4 figuras"
```

---

## Notas de implementación

### Si faltan NPZ de ΔT (Hovmöller)

Si el Step 2 del Task 1 reporta MISSING para `npz_theta/{scen}_hovThetaAnom_bay_Temp.npz`, necesitas generar el NPZ con acceso a los directorios MNC del modelo (en `/Volumes/KINGSTON/` o `/Volumes/Esteban_SSD/`). Llamar:

```python
from MIT_DatProcesW import guardar_theta_anoma_npz_escenario_unico, make_stations_from_grid
from MIT_DatProcesW import cargar_datos_mitgcm_etapas
from pathlib import Path

OUTDIR_BAY   = Path("/Volumes/KINGSTON/Esteban/MITgcm/verification/BayIW_Rectan/run_expand/mnc_00*")
OUTDIR_NOBAY = Path("/Volumes/KINGSTON/Esteban/MITgcm/verification/BayIW_Rectan/run_expand_nobay/mnc_00*")

data = cargar_datos_mitgcm_etapas(str(OUTDIR_BAY), str(OUTDIR_NOBAY))
stations = make_stations_from_grid(data["gr_bay"])

guardar_theta_anoma_npz_escenario_unico(
    nc_bay_list   = data["nc_bay_list"],
    nc_nobay_list = data["nc_nobay_list"],
    gr_bay        = data["gr_bay"],
    scenario_label = "realistic",
    stations      = stations,
    save_dir      = str(NPZ_THETA_DIR),
    tmin_horas    = 27.0,
)
```

### Si faltan NPZ de Δw / ΔU / ΔV (baroFULL)

Si `npz_baro_full/{scen}/W_{label}_baroFULL.npz` no existe, generarlo con `guardar_barotropico_baroclinico_escenario_fullcol` (MIT_DatProcesW.py, línea 5761). Consultar su firma en el archivo.

### Verificación rápida de claves NPZ

Para confirmar las claves de cualquier archivo NPZ:
```bash
python -c "
import numpy as np; from pathlib import Path
p = Path('/Volumes/ESTEBAN_MIT/MITgcm/verification/Output_IWBay/npz_baro_full/2layer/W_Seiche_baroFULL.npz')
d = np.load(p, allow_pickle=True)
print(list(d.files)); print({k: d[k].shape for k in d.files if hasattr(d[k],'shape')})
"
```

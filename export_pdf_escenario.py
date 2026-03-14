
# -*- coding: utf-8 -*-
"""
export_pdf_escenario.py (v2)
PDF por escenario que compara:
  - Serie barotrópica (todas las estaciones)
  - Serie baroclínica a una PROFUNDIDAD dada (todas las estaciones)
Lee archivos: <var>_<station>_baroFULL.npz con claves t, RC, barotropica, baroclinica
"""
from __future__ import annotations
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

def _to_hours(t):
    t = np.asarray(t, dtype=float)
    if t.size == 0:
        return t
    dt = np.nanmedian(np.diff(t)) if t.size > 1 else t[0]
    return t / 3600.0 if (dt and dt > 120.0) else t

def _load_npz(root: Path, scenario: str, varname: str, station: str):
    root = Path(root)
    pat = f"{varname}_{station}_baroFULL.npz"
    matches = list((root / scenario).rglob(pat))
    if not matches:
        raise FileNotFoundError(f"No encontré {pat} en {(root / scenario)}")
    matches.sort()
    d = np.load(matches[-1], allow_pickle=False)
    return dict(
        t=d["t"], RC=d["RC"], barotropica=d["barotropica"], baroclinica=d["baroclinica"]
    )

def _nearest_k_for_depth(RC, depth_m):
    # RC negativo; usa mínima diferencia en |RC| a depth_m
    RC = np.asarray(RC, dtype=float)
    target = float(depth_m)
    k = int(np.argmin(np.abs(np.abs(RC) - target)))
    return k

def export_pdf_por_escenario(
    root_npz: Path,
    scenario: str,
    stations=("Seiche","A","B","C"),
    depths=(110, 250),
    varnames=("U","W"),
    outdir: Path = Path("./figs"),
    title_prefix: str | None = None,
) -> Path:
    """
    Por cada var en varnames y por cada depth en depths,
    crea UNA PÁGINA con 2 paneles:
      - Arriba: barotrópico vs tiempo (todas las estaciones)
      - Abajo: baroclínico a 'depth' vs tiempo (todas las estaciones)
    """
    root_npz = Path(root_npz)
    outdir.mkdir(parents=True, exist_ok=True)
    pdf_path = outdir / f"{scenario}_comparativo_baro_v2.pdf"

    with PdfPages(pdf_path) as pdf:
        for var in varnames:
            # Carga una vez todos los NPZ de estaciones para este var/escenario
            loaded = {}
            for st in stations:
                try:
                    loaded[st] = _load_npz(root_npz, scenario, var, st)
                except FileNotFoundError:
                    loaded[st] = None

            for depth in depths:
                fig, (ax_top, ax_bottom) = plt.subplots(nrows=2, ncols=1, figsize=(12, 7), sharex=True)
                # --- Panel superior: barotrópico ---
                any_ok = False
                for st in stations:
                    d = loaded[st]
                    if d is None: 
                        continue
                    th = _to_hours(d["t"])
                    ax_top.plot(th, d["barotropica"], lw=1.5, label=st)
                    any_ok = True
                ax_top.axhline(0, color="k", lw=0.8, alpha=0.6)
                ax_top.set_ylabel("Barotrópico")
                title_top = f"{scenario} • {var} — Serie barotrópica (todas las estaciones)"
                ax_top.set_title(title_top)
                if any_ok:
                    ax_top.legend(ncol=len(stations), fontsize="small")

                # --- Panel inferior: baroclínico a una profundidad ---
                # Serie por estación tomando el nivel más cercano a depth
                any_ok = False
                for st in stations:
                    d = loaded[st]
                    if d is None: 
                        continue
                    k = _nearest_k_for_depth(d["RC"], depth)
                    th = _to_hours(d["t"])
                    series = d["baroclinica"][:, k]
                    ax_bottom.plot(th, series, lw=1.5, label=st)
                    any_ok = True
                ax_bottom.axhline(0, color="k", lw=0.8, alpha=0.6)
                ax_bottom.set_xlabel("Tiempo (h)")
                ax_bottom.set_ylabel(f"Baroclínico @ {int(depth)} m")
                ax_bottom.set_title(f"Comparación baroclínica a {int(depth)} m (todas las estaciones)")
                if any_ok:
                    ax_bottom.legend(ncol=len(stations), fontsize="small")

                # Título global de página
                page_title = f"{scenario} • {var} • profundidad={int(depth)} m"
                if title_prefix:
                    page_title = f"{title_prefix} — {page_title}"
                fig.suptitle(page_title, y=0.98, fontsize=12, fontweight="bold")
                fig.tight_layout(rect=[0, 0, 1, 0.97])

                pdf.savefig(fig, bbox_inches="tight")
                plt.close(fig)

    print(f"[OK] PDF exportado: {pdf_path}")
    return pdf_path

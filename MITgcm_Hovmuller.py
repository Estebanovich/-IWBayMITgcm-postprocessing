from pathlib import Path
import numpy as np, json

# Asumo que ya tienes estas funciones en tu módulo:
# - cargar_datos_mitgcm_etapas(outdir_bay, outdir_nobay, stage_patterns, grid_pattern)
# - make_stations_from_grid(gr_bay, j_centro=315, radio=50)
# - _get_time_from_nc(nc), _concat_time_and_data(times_list, data_list, tol)
# Si alguna te falta, dímelo y te la pego completa aquí.

def guardar_hovmoller_npz_escenario_unico(
    scenario_label: str,
    outdir_bay: Path,
    outdir_nobay: Path,
    varname: str = 'W',                 # variable 3D (nt, nz, y, x)
    tmin_horas: float = 0.0,
    save_dir: Path = Path("./npz_out"),
    j_centro: int = 315,
    radio: int = 50,
    stage_patterns = ("state.0000000000.t*.nc", "state.0000007200.t*.nc"),
    grid_pattern   = "grid.t*.nc"
):
    """
    Construye y guarda EN UN SOLO NPZ el Hovmöller (tiempo × profundidad × estación)
    de (bay − nobay) para todas las estaciones del escenario.
    Salida: <save_dir>/<scenario_label>_hov_ALL_<varname>.npz
    Contiene:
      - t_horas: (nt,)
      - RC: (nz,)
      - diff: (nt, nz, nstations)
      - labels: (nstations,)   (dtype=object)
      - ij: (nstations, 2)     int32 con (i, j) por estación
      - colors: (nstations,)   (dtype=object, puede contener None)
      - idx_100, idx_400: int
      - meta_json: json con info de escenario y parámetros
    """
    save_dir.mkdir(parents=True, exist_ok=True)

    # A) Carga multi-etapas (usa tus helpers existentes)
    data = cargar_datos_mitgcm_etapas(
        outdir_bay, outdir_nobay,
        stage_patterns=stage_patterns,
        grid_pattern=grid_pattern
    )
    nc_bay_list   = data["nc_bay_list"]
    nc_nobay_list = data["nc_nobay_list"]
    gr_bay        = data["gr_bay"]
    time_concat   = data["time"]  # segundos

    # B) Estaciones y eje vertical
    stations = make_stations_from_grid(gr_bay, j_centro=j_centro, radio=radio)  # [(i,j,label,color), ...]
    # RC: profundidades (m negativos)
    if 'RC' in gr_bay.variables:
        RC = np.array(gr_bay.variables['RC'][:], dtype=float).squeeze()
    elif 'Z' in gr_bay.variables:
        RC = np.array(gr_bay.variables['Z'][:], dtype=float).squeeze()
    else:
        raise KeyError("No encontré 'RC' ni 'Z' en el grid.")
    if RC.ndim > 1:
        RC = RC[..., 0, 0]  # a 1D
    nz = RC.shape[0]

    # C) Recorte temporal
    t_all = np.array(time_concat, dtype=float)
    tmin_seg = tmin_horas * 3600.0
    idx0 = np.where(t_all >= tmin_seg)[0][0] if np.any(t_all >= tmin_seg) else 0
    t_cut = t_all[idx0:]
    t_h   = t_cut / 3600.0
    nt = t_h.shape[0]

    # D) Índices guía (≈100 y ≈400 m)
    idx_100 = int(np.argmin(np.abs(RC + 100.0)))
    idx_400 = int(np.argmin(np.abs(RC + 400.0)))

    # E) Construcción del cubo diff (nt × nz × nstations)
    nst = len(stations)
    diff_all = np.empty((nt, nz, nst), dtype=np.float32)
    labels = []
    colors = []
    ij     = np.empty((nst, 2), dtype=np.int32)

    for k, st in enumerate(stations):
        if len(st) == 3:
            i, j, label = st; color = None
        else:
            i, j, label, color = st

        # Recolecta por etapas (tiempos y bloques nt×nz)
        times_b, blocks_b = [], []
        times_n, blocks_n = [], []
        for nc_b, nc_n in zip(nc_bay_list, nc_nobay_list):
            tb = _get_time_from_nc(nc_b)
            tn = _get_time_from_nc(nc_n)
            Xb = np.array(nc_b.variables[varname][:, :, j, i], dtype=float)  # (nt, nz)
            Xn = np.array(nc_n.variables[varname][:, :, j, i], dtype=float)
            if Xb.shape[0] != tb.shape[0] or Xn.shape[0] != tn.shape[0]:
                raise ValueError("Longitudes tiempo/serie no coinciden en alguna etapa.")
            times_b.append(tb); blocks_b.append(Xb)
            times_n.append(tn); blocks_n.append(Xn)

        t_b, Xb_all = _concat_time_and_data(times_b, blocks_b)
        t_n, Xn_all = _concat_time_and_data(times_n, blocks_n)

        # Diferencia y recorte temporal (usando idx0 de t_all)
        Xdiff = Xb_all - Xn_all        # (nt_full, nz)
        Xdiff_cut = Xdiff[idx0:, :]    # (nt, nz)
        if Xdiff_cut.shape[0] != nt or Xdiff_cut.shape[1] != nz:
            raise ValueError(f"Forma inesperada tras recorte en estación {label}: {Xdiff_cut.shape}, esperado {(nt, nz)}.")

        diff_all[:, :, k] = Xdiff_cut
        labels.append(label)
        colors.append(color)
        ij[k, 0] = int(i)
        ij[k, 1] = int(j)

    # F) Metadatos
    meta = {
        "scenario": scenario_label,
        "var": varname,
        "paths": {"bay": str(outdir_bay), "nobay": str(outdir_nobay)},
        "stage_patterns": list(stage_patterns),
        "tmin_horas": float(tmin_horas),
        "idx0": int(idx0),
        "dt_seconds": float(t_cut[1] - t_cut[0]) if len(t_cut) > 1 else None,
        "stations": [{"label": labels[k], "i": int(ij[k,0]), "j": int(ij[k,1]), "color": colors[k]} for k in range(nst)]
    }
    meta_json = json.dumps(meta, ensure_ascii=False)

    # G) Guardado
    out_path = save_dir / f"{scenario_label}_hov_ALL_{varname}.npz"
    np.savez_compressed(
        out_path,
        t_horas=t_h.astype(np.float64),
        RC=RC.astype(np.float64),
        diff=diff_all,                               # (nt, nz, nstations)
        labels=np.array(labels, dtype=object),
        colors=np.array(colors, dtype=object),
        ij=ij.astype(np.int32),
        idx_100=np.array(idx_100, dtype=np.int32),
        idx_400=np.array(idx_400, dtype=np.int32),
        meta_json=np.array(meta_json)
    )
    print(f"[OK] Bundle Hovmöller guardado: {out_path}")
    return out_path

import json
import numpy as np
import matplotlib.pyplot as plt
import cmocean as cmo

def plot_hovmoller_from_bundle(
    npz_path: str,
    station: str | int = "A",          # etiqueta ("Seiche","A","B","C") o índice 0..nst-1
    cmap=cmo.cm.balance,
    vmin=None, vmax=None,
    title_prefix=''
):
    d = np.load(npz_path, allow_pickle=False)
    t   = d["t_horas"]
    RC  = d["RC"]
    Z3  = d["diff"]          # (nt,nz,nst)
    labs= d["labels"]
    cols= d["colors"]
    meta= json.loads(str(d["meta_json"]))
    scen= meta.get("scenario","")
    var = meta.get("var","W")

    # Seleccionar estación
    if isinstance(station, int):
        k = station
        label = str(labs[k])
    else:
        label = str(station)
        lab_list = [str(x) for x in labs]
        if label not in lab_list:
            raise KeyError(f"Estación '{label}' no encontrada. Disponibles: {lab_list}")
        k = lab_list.index(label)

    Z = Z3[:, :, k]  # (nt,nz)

    # Escala simétrica si no se pasa
    if (vmin is None) or (vmax is None):
        m = float(np.nanmax(np.abs(Z)))
        vmin, vmax = -m, m

    # Guías
    idx_100 = int(d["idx_100"]); z100 = RC[idx_100]
    idx_400 = int(d["idx_400"]); z400 = RC[idx_400]

    fig, ax = plt.subplots(figsize=(9,5))
    pcm = ax.pcolormesh(t, RC, Z.T, cmap=cmap, vmin=vmin, vmax=vmax, shading='auto')

    ax.hlines([z100, z400], xmin=t.min(), xmax=t.max(), colors='white',
              linestyles='--', linewidth=1.0, label='≈ 100 m y ≈ 400 m')

    fig.colorbar(pcm, ax=ax, label=f"{var} (bahía – sin bahía)")
    ax.set_xlabel("Tiempo (h)")
    ax.set_ylabel("Profundidad (m)")
    ax.set_title(f"{title_prefix} Hovmöller {var}_diff — {scen} • est. {label}")
    ax.legend(loc='upper right', fontsize='small')
    plt.tight_layout()
    plt.show()
    return fig, ax

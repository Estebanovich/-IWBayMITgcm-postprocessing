from pathlib import Path
import glob
import numpy as np
import json
import MITgcmutils as MIT
from scipy.signal import detrend

# ---------- Helpers de carga/concatenación ----------

def _get_time_from_nc(nc):
    if 'T' in nc.variables:
        return np.array(nc.variables['T'][:], dtype=float)
    if 'time' in nc.variables:
        return np.array(nc.variables['time'][:], dtype=float)
    raise KeyError("No encontré variable de tiempo ('T' o 'time').")

def _open_mnc_or_raise(dirpath: Path, pattern: str):
    matches = sorted(glob.glob(str(dirpath / pattern)))
    if not matches:
        raise FileNotFoundError(f"No encontré archivos para patrón: {pattern} en {dirpath}")
    return MIT.mnc_files(str(dirpath / pattern))

def _concat_time_series(times_list, series_list, tol=1e-9):
    """
    Concatena listas [t1, t2, ...] y [s1, s2, ...] removiendo el primer elemento
    del siguiente bloque si duplica el último del bloque acumulado (|Δt|<=tol).
    Devuelve (t_concat, s_concat).
    """
    assert len(times_list) == len(series_list)
    t_all = []
    s_all = []
    for k, (tk, sk) in enumerate(zip(times_list, series_list)):
        if k == 0:
            t_all.append(tk)
            s_all.append(sk)
        else:
            t_prev = t_all[-1]
            # ¿duplicado en la unión?
            if tk.size > 0 and t_prev.size > 0 and abs(tk[0] - t_prev[-1]) <= tol:
                tk = tk[1:]
                sk = sk[1:]
            # también puedes protegerte contra tiempos fuera de orden:
            # si tk[0] < t_prev[-1] por redondéo, igual concatenamos tal cual
            t_all.append(tk)
            s_all.append(sk)
    t_concat = np.concatenate(t_all) if t_all else np.array([])
    s_concat = np.concatenate(s_all) if s_all else np.array([])
    return t_concat, s_concat

def _concat_time_only(times_list, tol=1e-9):
    out = []
    for k, tk in enumerate(times_list):
        if k == 0:
            out.append(tk)
        else:
            prev = out[-1]
            if tk.size > 0 and prev.size > 0 and abs(tk[0] - prev[-1]) <= tol:
                tk = tk[1:]
            out.append(tk)
    return np.concatenate(out) if out else np.array([])

def _get_center_coords_vars(gr):
    if 'XC' in gr.variables and 'YC' in gr.variables:
        return gr.variables['XC'], gr.variables['YC']
    if 'xC' in gr.variables and 'yC' in gr.variables:
        return gr.variables['xC'], gr.variables['yC']
    raise KeyError("No encontré variables de centro ('XC'/'YC' o 'xC'/'yC').")

# ---------- Cargar datos por etapas ----------

def cargar_datos_mitgcm_etapas(
    outdir_bay: Path,
    outdir_nobay: Path,
    stage_patterns = ("state.0000000000.t*.nc", "state.0000007200.t*.nc"),
    grid_pattern   = "grid.t*.nc"
):
    """
    Abre múltiples etapas (patrones) para bay y nobay.
    Devuelve:
      {
        'nc_bay_list':   [MNC(stage1), MNC(stage2), ...],
        'nc_nobay_list':[MNC(stage1), MNC(stage2), ...],
        'gr_bay':        MNC(grid),
        'time_concat':   np.array de tiempos (de bay)
      }
    """
    # grid una sola vez
    gr_bay = _open_mnc_or_raise(outdir_bay, grid_pattern)

    # listas de MNC para cada etapa
    nc_bay_list   = []
    nc_nobay_list = []
    times_bay_list = []
    times_nby_list = []

    for patt in stage_patterns:
        nc_b = _open_mnc_or_raise(outdir_bay, patt)
        nc_n = _open_mnc_or_raise(outdir_nobay, patt)
        nc_bay_list.append(nc_b)
        nc_nobay_list.append(nc_n)
        times_bay_list.append(_get_time_from_nc(nc_b))
        times_nby_list.append(_get_time_from_nc(nc_n))

    # Concatenamos (usamos el eje de tiempo de bay como referencia)
    time_concat = _concat_time_only(times_bay_list, tol=1e-9)

    # Sanidad: la longitud de tiempos debe coincidir entre bay y nobay
    time_concat_nby = _concat_time_only(times_nby_list, tol=1e-9)
    if time_concat.shape != time_concat_nby.shape or np.any(np.abs(time_concat - time_concat_nby) > 1e-7):
        print("[AVISO] Los ejes de tiempo concatenados difieren entre bay / nobay.",
              "Se usará el de 'bay' para el recorte y se asumirán longitudes compatibles al leer series.")

    return {
        "nc_bay_list": nc_bay_list,
        "nc_nobay_list": nc_nobay_list,
        "gr_bay": gr_bay,
        "time": time_concat
    }

def _read_eta_concat(nc_list, i_st, j_st):
    """
    Lee Eta[:, j,i] de cada etapa y concatena respetando el tiempo.
    Devuelve (t_concat, eta_concat).
    """
    times = []
    series = []
    for nc in nc_list:
        t = _get_time_from_nc(nc)
        eta = np.array(nc.variables['Eta'][:, j_st, i_st], dtype=float)
        # protección si la etapa está vacía
        if t.size == 0 or eta.size == 0:
            continue
        if eta.shape[0] != t.shape[0]:
            raise ValueError("Inconsistencia: longitud de Eta y T no coincide en una etapa.")
        times.append(t)
        series.append(eta)
    if not times:
        return np.array([]), np.array([])
    return _concat_time_series(times, series, tol=1e-9)

def guardar_series_y_espectros(
    nc_bay,
    nc_nobay,
    time,                     # si nc_* son listas, 'time' ya debe ser el concatenado de bay
    stations,                 # [(i,j,label)] o [(i,j,label,color)]
    tmin_horas: float = 27.0,
    save_path: Path = Path("."),
    save_prefix: str = "resultado",
    extra_meta: dict = None
):
    """
    Igual que tu función previa, pero ahora soporta:
      - nc_bay / nc_nobay como MNC únicos
      - o listas de MNCs (etapas): [MNC_etapa1, MNC_etapa2, ...]
    En el segundo caso, concatena las series por estación antes de recortar.
    """
    save_path.mkdir(parents=True, exist_ok=True)
    import json

    # --- construir eje de tiempo (concatenado si hay listas) ---
    if isinstance(nc_bay, (list, tuple)):
        # 'time' ya debe venir concatenado desde cargar_datos_mitgcm_etapas
        t_all = np.array(time, dtype=float)
    else:
        # caso simple: un solo MNC
        t_all = _get_time_from_nc(nc_bay)

    # recorte temporal
    tmin_seg = tmin_horas * 3600.0
    idx_start = np.where(t_all >= tmin_seg)[0][0] if np.any(t_all >= tmin_seg) else 0
    t_cut = t_all[idx_start:]
    t_cut_horas = t_cut / 3600.0

    series_npz, espec_npz = {}, {}
    tabla_est = []

    for st in stations:
        if len(st) == 3:
            i_st, j_st, label = st
            color = None
        else:
            i_st, j_st, label, color = st

        # --- construir serie Eta (concatenada si hay varias etapas) ---
        if isinstance(nc_bay, (list, tuple)):
            t_concat_b, eta_b = _read_eta_concat(nc_bay, i_st, j_st)
            t_concat_n, eta_n = _read_eta_concat(nc_nobay, i_st, j_st)
            if t_concat_b.size == 0 or t_concat_n.size == 0:
                raise ValueError(f"No se pudo construir serie concatenada para estación {label}.")
            # Sanidad: forzamos el recorte usando 't_all'
            # y asumimos que t_concat_b coincide con t_all (salvo numérico)
            eta_b_cut = eta_b[idx_start:]
            eta_n_cut = eta_n[idx_start:]
        else:
            # caso simple
            eta_b = np.array(nc_bay.variables['Eta'][:, j_st, i_st], dtype=float)
            eta_n = np.array(nc_nobay.variables['Eta'][:, j_st, i_st], dtype=float)
            eta_b_cut = eta_b[idx_start:]
            eta_n_cut = eta_n[idx_start:]

        eta_diff_cut = eta_b_cut - eta_n_cut

        # guardar serie
        series_npz[f"{label}_t_horas"]  = t_cut_horas
        series_npz[f"{label}_eta_diff"] = eta_diff_cut

        # FFT
        if len(t_cut) > 1:
            eta_detr = detrend(eta_diff_cut)
            dt = t_cut[1] - t_cut[0]
            N  = len(eta_detr)
            Y  = np.fft.rfft(eta_detr)
            freqs = np.fft.rfftfreq(N, d=dt)
            PSD = (1.0 / N**2) * np.abs(Y)**2
            freq_cph = freqs * 3600.0
        else:
            PSD = np.array([np.nan])
            freq_cph = np.array([np.nan])

        espec_npz[f"{label}_freq_cph"] = freq_cph
        espec_npz[f"{label}_PSD"]      = PSD
        tabla_est.append({"label": str(label), "i": int(i_st), "j": int(j_st), "color": color})

    meta = {
        "tmin_horas": float(tmin_horas),
        "idx_start": int(idx_start),
        "dt_seconds": float(t_cut[1] - t_cut[0]) if len(t_cut) > 1 else None,
        "stations": tabla_est
    }
    if extra_meta: meta.update(extra_meta)

    meta_json = json.dumps(meta, ensure_ascii=False)
    series_npz["meta_json"] = np.array(meta_json)
    espec_npz["meta_json"]  = np.array(meta_json)

    out_series    = save_path / f"{save_prefix}_series.npz"
    out_espectros = save_path / f"{save_prefix}_espectros.npz"
    np.savez_compressed(out_series, **series_npz)
    np.savez_compressed(out_espectros, **espec_npz)
    print(f"[OK] Guardados:\n  - {out_series}\n  - {out_espectros}")

def make_stations_from_grid(gr_bay, j_centro: int = 315, radio: int = 50):
    xC_var, _ = _get_center_coords_vars(gr_bay)
    ny, nx = xC_var.shape
    i_centro = nx // 2
    def clamp(v, lo, hi): return max(lo, min(hi, v))
    iS1, jS1 = i_centro, clamp(j_centro + 30, 0, ny-1)
    iS2, jS2 = i_centro, clamp(j_centro + 10, 0, ny-1)
    iA, jA = clamp(i_centro - radio, 0, nx-1), j_centro
    iB, jB = clamp(i_centro + radio, 0, nx-1), j_centro
    iC, jC = i_centro, clamp(j_centro - radio, 0, ny-1)
    iG, jG = i_centro, j_centro - 2*radio
    iO, jO = i_centro , j_centro

    stations = [
        (iS1, jS1, 'Seiche', '#9d02d7'),
        (iS2, jS2, 'Seiche2', '#ffd700'),
        (iA, jA, 'A', '#ea5f94'),
        (iB, jB, 'B', '#0000ff'),
        (iC, jC, 'C', '#fa8775'),
        (iG, jG, 'Gamma', 'limegreen'),
        (iO, jO, 'Omega', 'cyan'),
    ]
    return stations

def guardar_series_y_espectros_escenario(
    scenario_label: str,
    outdir_bay: Path,
    outdir_nobay: Path,
    tmin_horas: float = 27.0,
    save_dir: Path = Path("./npz_out"),
    j_centro: int = 315,
    radio: int = 50,
    stage_patterns = ("state.0000000000.t*.nc", "state.0000007200.t*.nc"),
    grid_pattern   = "grid.t*.nc"
):
    # Carga multi-etapas
    data = cargar_datos_mitgcm_etapas(
        outdir_bay, outdir_nobay,
        stage_patterns=stage_patterns,
        grid_pattern=grid_pattern
    )
    gr_bay = data["gr_bay"]
    stations = make_stations_from_grid(gr_bay, j_centro=j_centro, radio=radio)

    extra_meta = {
        "scenario": scenario_label,
        "paths": {"bay": str(outdir_bay), "nobay": str(outdir_nobay)},
        "stage_patterns": list(stage_patterns)
    }

    save_dir.mkdir(parents=True, exist_ok=True)
    guardar_series_y_espectros(
        nc_bay     = data["nc_bay_list"],   # ← listas de etapas
        nc_nobay   = data["nc_nobay_list"], # ← listas de etapas
        time       = data["time"],          # ← tiempo concatenado
        stations   = stations,
        tmin_horas = tmin_horas,
        save_path  = save_dir,
        save_prefix= f"{scenario_label}",
        extra_meta = extra_meta
    )


def procesar_varios_escenarios(
    scenarios_dict: dict,
    subdir_bay: str = "run_expand",
    subdir_nobay: str = "run_nobay",
    tmin_horas: float = 27.0,
    save_dir: Path = Path("./npz_out"),
    j_centro: int = 315,
    radio: int = 50,
    stage_patterns = ("state.0000000000.t*.nc", "state.0000007200.t*.nc")
):
    for scen_label, base_path in scenarios_dict.items():
        outdir_bay   = Path(base_path) / subdir_bay
        outdir_nobay = Path(base_path) / subdir_nobay
        print(f"\n=== Escenario: {scen_label} ===")
        guardar_series_y_espectros_escenario(
            scenario_label = scen_label,
            outdir_bay     = outdir_bay,
            outdir_nobay   = outdir_nobay,
            tmin_horas     = tmin_horas,
            save_dir       = save_dir,
            j_centro       = j_centro,
            radio          = radio,
            stage_patterns = stage_patterns
        )
    print("\n[FIN] Procesamiento de todos los escenarios con etapas.")

# Ejemplo de uso:
if __name__ == "__main__":
    # Define tus escenarios aquí
    scenarios = {
        "escenario1": "/ruta/a/escenario1",
        "escenario2": "/ruta/a/escenario2",
        # Agrega más escenarios según sea necesario
    }
    
    procesar_varios_escenarios(scenarios)
    print("Procesamiento completo.")

import numpy as np
import json
from pathlib import Path
import glob
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import cmocean as cmo
import MITgcmutils as MIT

# ------------------ helpers mínimos (si no los tienes ya) ------------------
def _get_time_from_nc(nc):
    if 'T' in nc.variables:   return np.array(nc.variables['T'][:], dtype=float)
    if 'time' in nc.variables:return np.array(nc.variables['time'][:], dtype=float)
    raise KeyError("No encontré variable de tiempo ('T' o 'time').")

def _open_mnc_or_raise(dirpath: Path, pattern: str):
    matches = sorted(glob.glob(str(dirpath / pattern)))
    if not matches:
        raise FileNotFoundError(f"No encontré archivos para patrón: {pattern} en {dirpath}")
    return MIT.mnc_files(str(outdir := (dirpath / pattern)))

def _concat_time_only(times_list, tol=1e-9):
    out = []
    for k, tk in enumerate(times_list):
        if tk.size == 0: continue
        if k > 0 and abs(tk[0] - out[-1][-1]) <= tol:
            tk = tk[1:]
        out.append(tk)
    return np.concatenate(out) if out else np.array([])

def _concat_time_and_data(times_list, data_list, tol=1e-9):
    t_all, X_all = [], []
    for k, (t, X) in enumerate(zip(times_list, data_list)):
        if t.size == 0: continue
        if k > 0 and abs(t[0] - t_all[-1][-1]) <= tol:
            t = t[1:]; X = X[1:, ...]
        t_all.append(t); X_all.append(X)
    T = np.concatenate(t_all) if t_all else np.array([])
    X = np.concatenate(X_all, axis=0) if X_all else np.array([])
    return T, X

def cargar_datos_mitgcm_etapas(outdir_bay: Path,
                               outdir_nobay: Path,
                               stage_patterns = ("state.0000000000.t*.nc", "state.0000007200.t*.nc"),
                               grid_pattern   = "grid.t*.nc"):
    gr_bay = _open_mnc_or_raise(outdir_bay, grid_pattern)
    nc_bay_list, nc_nby_list = [], []
    tb_list, tn_list = [], []
    for patt in stage_patterns:
        nc_b = _open_mnc_or_raise(outdir_bay, patt)
        nc_n = _open_mnc_or_raise(outdir_nobay, patt)
        nc_bay_list.append(nc_b); nc_nby_list.append(nc_n)
        tb_list.append(_get_time_from_nc(nc_b))
        tn_list.append(_get_time_from_nc(nc_n))
    time_b = _concat_time_only(tb_list)
    time_n = _concat_time_only(tn_list)
    if time_b.size and time_n.size:
        if time_b.shape != time_n.shape or np.any(np.abs(time_b - time_n) > 1e-7):
            print("[AVISO] Ejes de tiempo difieren entre bay/nobay; se usará el de 'bay' para recorte.")
    return {"nc_bay_list": nc_bay_list, "nc_nobay_list": nc_nby_list, "gr_bay": gr_bay, "time": time_b}

# ------------------ selección de nivel por profundidad ------------------
def _select_k_for_depth(gr, depth_m: float, prefer_RF=False):
    """depth_m>0: metros bajo la superficie. Devuelve (k_index, z_ref_negativa)."""
    target = -abs(depth_m)
    if prefer_RF and 'RF' in gr.variables:
        z = np.array(gr.variables['RF'][:], dtype=float).squeeze()
    elif 'RC' in gr.variables:
        z = np.array(gr.variables['RC'][:], dtype=float).squeeze()
    elif 'Z' in gr.variables:
        z = np.array(gr.variables['Z'][:], dtype=float).squeeze()
    else:
        raise KeyError("No encontré coordenadas verticales ('RC'/'RF'/'Z').")
    if z.ndim > 1:
        z = z[..., 0, 0]
    k = int(np.argmin(np.abs(z - target)))
    return k, float(z[k])

# ------------------ guardado del cubo de zoom ------------------
def guardar_zoom_2d_npz(
    scenario_label: str,
    outdir_bay: Path,
    outdir_nobay: Path,
    varname: str = 'W',           # 'W' es 3D; 'Eta' sería 2D
    depth_m: float | None = 110.0, # si var es 3D y quieres profundidad fija
    prefer_RF: bool = False,       # True si prefieres usar RF para W
    subtract: bool = True,         # bay - nobay (si False, guarda 'bay' directo)
    tmin_horas: float = 0.0,
    save_dir: Path = Path("./npz_out"),
    stage_patterns = ("state.0000000000.t*.nc", "state.0000007200.t*.nc"),
    grid_pattern   = "grid.t*.nc",
    # Parámetros de zoom (coherentes con tu función)
    X_sym: int = 150,     # puntos a izquierda/derecha del centro X
    Y_cut: int = 420      # cuántas filas tomar desde arriba (slice -Y_cut:)
):
    """
    Guarda un bundle .npz con el cubo (tiempo × Y_zoom × X_zoom) de la variable 2D/3D
    recortada a una región de zoom, opcionalmente a una profundidad fija y/o como diferencia.
    Salida: <scenario_label>_<var>_zoom_[zXXXm|sfc].npz
    """
    save_dir.mkdir(parents=True, exist_ok=True)

    data = cargar_datos_mitgcm_etapas(outdir_bay, outdir_nobay,
                                      stage_patterns=stage_patterns,
                                      grid_pattern=grid_pattern)
    nc_b_list = data["nc_bay_list"]
    nc_n_list = data["nc_nobay_list"]
    gr        = data["gr_bay"]
    t_all     = data["time"]                         # segundos (concatenado)
    tmin_seg  = tmin_horas * 3600.0
    idx0      = np.where(t_all >= tmin_seg)[0][0] if np.any(t_all >= tmin_seg) else 0
    t_cut_s   = t_all[idx0:]
    t_hours   = t_cut_s / 3600.0

    # Coordenadas y máscara
    xC_var, yC_var = _get_center_coords_vars(gr)
    XC = np.array(xC_var[0, :], dtype=float)   # (nx,)
    YC = np.array(yC_var[:, 0], dtype=float)   # (ny,)
    ny, nx = gr.variables['Depth'][:].shape
    X_axis_idx = nx // 2
    x_slice = slice(max(0, X_axis_idx - X_sym), min(nx, X_axis_idx + X_sym))
    y_slice = slice(max(0, ny - Y_cut), ny)   # últimas Y_cut filas (parte “arriba” del dominio)

    X_zoom = XC[x_slice]
    Y_zoom = YC[y_slice]
    mask_2d = np.ma.getmask(np.ma.masked_values(gr.variables['Depth'][:], 0))  # True en tierra
    mask_zoom = mask_2d[y_slice, x_slice]

    # ¿3D o 2D?
    need_level = None
    z_ref = None
    if depth_m is not None:   # solicitar corte vertical
        k, z_sel = _select_k_for_depth(gr, depth_m, prefer_RF=prefer_RF)
        need_level = int(k)
        z_ref = float(z_sel)

    # Leer por etapas y construir el cubo (nt_full, y_zoom, x_zoom)
    times_b, blocks_b = [], []
    times_n, blocks_n = [], []
    for nc_b, nc_n in zip(nc_b_list, nc_n_list):
        tb = _get_time_from_nc(nc_b)
        tn = _get_time_from_nc(nc_n)

        data_b = nc_b.variables[varname]
        data_n = nc_n.variables[varname]
        # shapes: 2D -> (t, y, x), 3D -> (t, z, y, x)
        if data_b.ndim == 3:
            field_b = np.array(data_b[:, y_slice, x_slice], dtype=float)
            field_n = np.array(data_n[:, y_slice, x_slice], dtype=float)
        else:
            if need_level is None:
                raise ValueError(f"'{varname}' parece 3D: debes indicar depth_m.")
            field_b = np.array(data_b[:, need_level, y_slice, x_slice], dtype=float)
            field_n = np.array(data_n[:, need_level, y_slice, x_slice], dtype=float)

        if field_b.shape[0] != tb.shape[0] or field_n.shape[0] != tn.shape[0]:
            raise ValueError("Longitudes tiempo/serie no coinciden en alguna etapa.")

        times_b.append(tb); blocks_b.append(field_b)
        times_n.append(tn); blocks_n.append(field_n)

    t_b, B_all = _concat_time_and_data(times_b, blocks_b)  # (nt_full, y, x)
    t_n, N_all = _concat_time_and_data(times_n, blocks_n)  # (nt_full, y, x)

    # Diferencia o campo directo, y recorte temporal
    if subtract:
        D = B_all - N_all
    else:
        D = B_all
    D_cut = D[idx0:, :, :]   # (nt, y, x)

    # Nombre de salida
    keyz = f"z{int(round(depth_m))}m" if depth_m is not None else "sfc"
    out_path = save_dir / f"{scenario_label}_{varname}_zoom_{keyz}.npz"

    meta = {
        "scenario": scenario_label,
        "var": varname,
        "subtract": bool(subtract),
        "depth_m": float(depth_m) if depth_m is not None else None,
        "prefer_RF": bool(prefer_RF),
        "k_index": int(need_level) if need_level is not None else None,
        "z_ref": float(z_ref) if z_ref is not None else None,
        "tmin_horas": float(tmin_horas),
        "idx0": int(idx0),
        "stage_patterns": list(stage_patterns),
        "zoom": {"X_sym": int(X_sym), "Y_cut": int(Y_cut)},
        "grid_pattern": grid_pattern
    }
    meta_json = json.dumps(meta, ensure_ascii=False)

    # Guardar
    np.savez_compressed(
        out_path,
        t_horas=t_hours.astype(np.float64),
        X_zoom=X_zoom.astype(np.float64),
        Y_zoom=Y_zoom.astype(np.float64),
        mask_zoom=mask_zoom.astype(np.uint8),   # 0/1
        data=D_cut.astype(np.float32),          # (nt, y, x)
        meta_json=np.array(meta_json)
    )
    print(f"[OK] Guardado bundle zoom: {out_path}")
    return str(out_path)

# ------------------ animación desde el NPZ guardado ------------------
def animar_zoom_desde_npz(
    npz_path: str,
    outname: str = "anim_zoom.mp4",
    vmin: float | None = None,
    vmax: float | None = None,
    fps: int = 2,
    cmap = cmo.cm.balance,
    show_mask_contour: bool = True
):
    """
    Lee el bundle .npz del zoom y genera una animación MP4.
    """
    d = np.load(npz_path, allow_pickle=True)  # etiquetas/objetos no son necesarios, pero por robustez
    t_h = d["t_horas"]        # (nt,)
    Xz  = d["X_zoom"]         # (nx_zoom,)
    Yz  = d["Y_zoom"]         # (ny_zoom,)
    Mz  = d["mask_zoom"]      # (ny_zoom, nx_zoom) 0/1
    A   = d["data"]           # (nt, ny_zoom, nx_zoom)
    meta= json.loads(str(d["meta_json"]))

    # Límites de color
    if (vmin is None) or (vmax is None):
        m = float(np.nanmax(np.abs(A)))
        vmin, vmax = -m, m

    # Figura
    fig, ax = plt.subplots(figsize=(8,6))
    mesh = ax.pcolormesh(Xz, Yz, A[0, :, :], cmap=cmap, vmin=vmin, vmax=vmax, shading='auto')
    cbar = fig.colorbar(mesh, ax=ax, label=f"{meta.get('var','W')}{' (bay−nobay)' if meta.get('subtract', True) else ' (bay)'}")
    if show_mask_contour:
        ax.contour(Xz, Yz, Mz, colors='black', linewidths=1.0, linestyles='--')
    ax.set_aspect('equal')
    title_base = f"{meta.get('scenario','')} • {meta.get('var','W')} • zoom"
    if meta.get("depth_m") is not None:
        title_base += f" • {int(round(meta['depth_m']))} m"
    ax.set_title(f"{title_base} • t={t_h[0]:.2f} h")
    plt.tight_layout()

    def update(frame):
        mesh.set_array(A[frame, :, :].ravel())
        ax.set_title(f"{title_base} • t={t_h[frame]:.2f} h")
        return (mesh,)

    anim = FuncAnimation(fig, update, frames=A.shape[0], blit=True)
    anim.save(outname, writer="ffmpeg", fps=fps)
    plt.close(fig)
    print(f"[OK] Animación exportada: {outname}")
    return outname

# Metodología: cómo se obtienen los espectros de frecuencia de `w`, `u`, `v` y `Temp`

Este documento resume lo que hace el código en `verification/Output_IWBay`, con énfasis en [`MIT_DatProcesW.py`](./MIT_DatProcesW.py). La idea es dejar explícito:

1. cómo se construye la serie temporal para cada variable,
2. en qué punto se selecciona la profundidad y la estación,
3. qué transformación espectral se aplica,
4. y qué diferencias hay entre la implementación de `W`, `Temp` y `U/V`.

## Resumen rápido

| Variable | Construcción de la serie | Cálculo espectral explícito |
|---|---|---|
| `W` | `guardar_W_series_y_espectros()` en `MIT_DatProcesW.py` | Sí, FFT real y PSD simple |
| `Temp` | `guardar_theta_anoma_npz_escenario_unico()` + `plot_anom_timeseries_and_spectrum_all_stations()` | Sí, FFT real con detrend y ventana de Hann |
| `U` y `V` | `guardar_hovmoller_uv_npz_escenario_unico()` | En `MIT_DatProcesW.py` no encontré una función final de PSD escalar por separado; el cálculo espectral explícito aparece en `Espectros.ipynb` como espectro rotatorio `U+iV` |

## 1. Espectro de `W`

Referencia principal: `MIT_DatProcesW.py:383-448`.

### 1.1 Serie temporal usada

La rutina `guardar_W_series_y_espectros()`:

- toma una profundidad objetivo `d` en metros,
- busca el nivel `k` más cercano con `_select_k_for_depth(gr_bay, d, prefer_RF=prefer_RF)`,
- lee `W[:, k, j, i]` para cada estación en `bay` y `nobay`,
- concatena las etapas temporales,
- recorta desde `t >= tmin_horas`,
- y forma la diferencia:

\[
\Delta W_s(t_n; d)=W_{\mathrm{bay}}(t_n,k_d,j_s,i_s)-W_{\mathrm{nobay}}(t_n,k_d,j_s,i_s)
\]

donde el índice vertical se define como:

\[
k_d=\arg\min_k |z_k-(-d)|
\]

Notas:

- Por defecto `prefer_RF=False`, así que la profundidad se busca contra `RC` si existe.
- Si se quisiera asociar `W` a caras verticales, la función permite `prefer_RF=True`.

### 1.2 Espectro

Una vez obtenida la serie `dW_cut`, el código aplica:

\[
w'_n=\mathrm{detrend}(\Delta W_s(t_n))
\]

con:

\[
\Delta t = t_{n+1}-t_n,\qquad N=\text{número de muestras}
\]

Luego calcula la FFT real:

\[
Y_m=\mathrm{rFFT}(w'_n)
\]

las frecuencias:

\[
f_m=\mathrm{rfftfreq}(N,\Delta t)
\]

y las convierte a ciclos por hora:

\[
f^{(\mathrm{cph})}_m = 3600\, f_m
\]

La densidad espectral que queda guardada es:

\[
\mathrm{PSD}^{(W)}_m=\frac{|Y_m|^2}{N^2}
\]

Esto es exactamente lo implementado en el código:

```python
eta_detr = detrend(dW_cut)
dt = t_cut[1] - t_cut[0]
N  = len(eta_detr)
Y  = np.fft.rfft(eta_detr)
freqs = np.fft.rfftfreq(N, d=dt)
PSD = (1.0 / N**2) * np.abs(Y)**2
freq_cph = freqs * 3600.0
```

### 1.3 Interpretación

Para `W`, el espectro es un **periodograma simple de una sola cara** de la señal detrendida `bay - nobay` en una profundidad fija.

## 2. Espectro de `Temp`

Referencias principales:

- construcción del NPZ: `MIT_DatProcesW.py:5912-6067`
- espectro por estación a profundidad fija: `MIT_DatProcesW.py:7969-8088`
- versión con normalización explícita en `cph`: `Espectros.ipynb:1258-1275`

### 2.1 Serie temporal almacenada

La rutina `guardar_theta_anoma_npz_escenario_unico()`:

- lee `Temp[:, :, j, i]` para cada estación,
- concatena etapas,
- elige la fuente `diff`, `bay` o `nobay`,
- recorta desde `t >= tmin_horas`,
- y guarda un cubo `anom(nt, nz, nstations)`.

Si `source="diff"`, el campo seleccionado es:

\[
X_{\mathrm{sel}}(t_n,z_k;s)=T_{\mathrm{bay}}(t_n,z_k,j_s,i_s)-T_{\mathrm{nobay}}(t_n,z_k,j_s,i_s)
\]

### 2.2 Hallazgo importante

Aunque la docstring dice que la variable es una anomalía respecto a un perfil `tRef`, en la versión actual del código la resta está comentada:

```python
Xanom = Xsel_cut #- tref_row
```

Entonces, **tal como está hoy el script**, lo que se guarda en `anom` no es:

\[
T' = X_{\mathrm{sel}}-tRef(z)
\]

sino simplemente:

\[
A(t_n,z_k;s)=X_{\mathrm{sel}}(t_n,z_k;s)
\]

Es decir, para `source="diff"` actualmente queda almacenado `Temp_bay - Temp_nobay`, recortado en el tiempo, pero **sin restar `tRef`**.

### 2.3 Extracción de la serie a profundidad fija

La función `plot_anom_timeseries_and_spectrum_all_stations()`:

- carga `t_horas`, `RC` y `anom`,
- toma la profundidad objetivo `depth_m`,
- busca el nivel más cercano:

\[
k_d=\arg\min_k |RC_k-(-d)|
\]

- y para cada estación extrae:

\[
y_n = A(t_n,z_{k_d};s)
\]

Si `detrend_series=True`, aplica:

\[
y'_n=\mathrm{detrend}(y_n)
\]

### 2.4 Espectro en `MIT_DatProcesW.py`

Luego calcula:

\[
\Delta t_h = \mathrm{mediana}\bigl(t_{n+1}-t_n\bigr)
\]

\[
\Delta t_s = 3600\,\Delta t_h
\]

Si `apply_hann=True`, usa una ventana de Hann:

\[
w_n=\mathrm{Hann}(n),\qquad U_w=\sum_{n=0}^{N-1} w_n^2
\]

y define:

\[
\hat y_n = y'_n\, w_n
\]

Después:

\[
Y_m=\mathrm{rFFT}(\hat y_n),\qquad
f_m=\mathrm{rfftfreq}(N,\Delta t_s)
\]

\[
f^{(\mathrm{cph})}_m = 3600\,f_m
\]

La PSD implementada en el `.py` es:

\[
\mathrm{PSD}^{(\mathrm{py})}_m=\frac{|Y_m|^2}{U_w\,(1/\Delta t_s)}
=\frac{|Y_m|^2\,\Delta t_s}{U_w}
\]

Esto coincide con:

```python
w = get_window("hann", N, fftbins=True)
yw = y * w
U = (w**2).sum()
freqs = np.fft.rfftfreq(N, d=dt_s)
Yf = np.fft.rfft(yw)
PSD = (np.abs(Yf)**2) / (U * (1.0/dt_s))
f_cph = freqs * 3600.0
```

### 2.5 Diferencia entre el `.py` y el notebook

En `MIT_DatProcesW.py`, el eje de frecuencia sí se convierte a `cph`, pero la PSD **no** se multiplica por `3600`. Por eso el propio código la etiqueta como:

`PSD ({varname}²/cph aprox.)`

En cambio, en `Espectros.ipynb` sí aparece la conversión explícita:

\[
\mathrm{PSD}^{(\mathrm{cph})}_m=
\frac{|Y_m|^2}{U_w\,(1/\Delta t_s)}\,3600
\]

según:

```python
PSD = (np.abs(Yf)**2) / (U * (1.0 / dt_s)) * 3600.0
```

Entonces, si quieres escribir la metodología de forma estricta, conviene distinguir:

- **implementación actual del `.py`**: PSD proporcional a unidades\(^2\)/Hz, aunque se grafica contra `cph`,
- **implementación del notebook**: PSD ya convertida a unidades\(^2\)/cph.

## 3. Construcción de `U` y `V`

Referencia principal: `MIT_DatProcesW.py:1448-1724`.

La función `guardar_hovmoller_uv_npz_escenario_unico()` construye dos cubos:

\[
U_{\mathrm{hov}}(t_n,z_k;s), \qquad V_{\mathrm{hov}}(t_n,z_k;s)
\]

### 3.1 Interpolación a la malla de centros

Como `U` y `V` están en malla C desfasada, primero se centran:

Para `U`:

\[
U_c(t,z,j,i)=\frac{1}{2}\Bigl(U(t,z,j,i)+U(t,z,j,i-1)\Bigr)
\]

Para `V`:

\[
V_c(t,z,j,i)=\frac{1}{2}\Bigl(V(t,z,j,i)+V(t,z,j-1,i)\Bigr)
\]

En los bordes (`i=0` o `j=0`) el código usa el promedio de los dos primeros puntos válidos.

### 3.2 Diferencia bay - nobay

Si `source="diff"`, lo que se guarda es:

\[
\Delta U(t,z;s)=U_{c,\mathrm{bay}}(t,z;s)-U_{c,\mathrm{nobay}}(t,z;s)
\]

\[
\Delta V(t,z;s)=V_{c,\mathrm{bay}}(t,z;s)-V_{c,\mathrm{nobay}}(t,z;s)
\]

Además:

- concatena etapas,
- elimina duplicados temporales al empalmar etapas,
- recorta desde `tmin_horas`,
- y guarda `t_horas`, `RC`, `U_hov`, `V_hov`, `labels` e `ij`.

## 4. Espectro de `U` y `V`

### 4.1 Lo que sí encontré explícitamente

No encontré en `MIT_DatProcesW.py` una función final equivalente a `guardar_W_series_y_espectros()` que calcule y guarde **espectros escalares separados** de `U` y `V`.

El cálculo espectral explícito que sí aparece está en `Espectros.ipynb:1738-1764`, y es un **espectro rotatorio** usando la velocidad compleja:

\[
z_n = u'_n + i\,v'_n
\]

donde:

\[
u'_n=\mathrm{detrend}(\Delta U_n), \qquad
v'_n=\mathrm{detrend}(\Delta V_n)
\]

con ventana de Hann:

\[
\hat z_n = (u'_n+i\,v'_n)\,w_n
\]

y FFT completa:

\[
Z_m=\mathrm{FFT}(\hat z_n)
\]

Las frecuencias se calculan con:

\[
f_m=\mathrm{fftfreq}(N,\Delta t_s), \qquad
f_m^{(\mathrm{cph})}=3600\,f_m
\]

y la PSD rotatoria queda:

\[
\mathrm{PSD}^{(\mathrm{rot})}_m=
\frac{|Z_m|^2}{U_w\,(1/\Delta t_s)}\,3600
\]

Esto es exactamente lo que aparece en el notebook:

```python
U_s = detrend(U_s, type='linear')
V_s = detrend(V_s, type='linear')
win = get_window('hann', N, fftbins=True)
U2  = float((win**2).sum())
W    = np.fft.fft((U_s + 1j * V_s) * win)
f_s  = np.fft.fftfreq(N, d=_DT_S)
f_ch = f_s * 3600.0
PSD  = np.abs(W)**2 / (U2 * (1.0 / _DT_S)) * 3600.0
```

Luego el notebook separa:

- `f > 0`: componente antihoraria (`CCW`),
- `f < 0`: componente horaria (`CW`).

### 4.2 Si quieres espectros escalares de `u` y `v` por separado

Aunque no vi una función final dedicada en el `.py`, la forma natural de obtenerlos desde `U_hov` y `V_hov` sería exactamente la misma usada para `Temp`:

Para una estación `s` y profundidad `k_d`:

\[
u_n = U_{\mathrm{hov}}(t_n,k_d;s), \qquad
v_n = V_{\mathrm{hov}}(t_n,k_d;s)
\]

Luego, para cada una por separado:

\[
\tilde u_n = \mathrm{detrend}(u_n), \qquad
\tilde v_n = \mathrm{detrend}(v_n)
\]

\[
U_m=\mathrm{rFFT}(\tilde u_n\,w_n), \qquad
V_m=\mathrm{rFFT}(\tilde v_n\,w_n)
\]

\[
\mathrm{PSD}_u=\frac{|U_m|^2}{U_w\,(1/\Delta t_s)}, \qquad
\mathrm{PSD}_v=\frac{|V_m|^2}{U_w\,(1/\Delta t_s)}
\]

Y si quieres unidades estrictas en `cph\(^{-1}\)`:

\[
\mathrm{PSD}_{u,\mathrm{cph}} = \mathrm{PSD}_u \, 3600, \qquad
\mathrm{PSD}_{v,\mathrm{cph}} = \mathrm{PSD}_v \, 3600
\]

Eso no está escrito como función final en `MIT_DatProcesW.py`, pero es consistente con:

- la forma en que se construyen `U_hov` y `V_hov`,
- y la normalización usada en `Temp` y en el notebook de espectros.

## 5. Conclusiones metodológicas para redactar tu tesis o reporte

Si quieres describir el procedimiento de forma fiel al código actual, una redacción correcta sería:

1. Para `W`, se extrae una serie temporal a profundidad fija y estación fija, se calcula la diferencia `bay - nobay`, se remueve la tendencia lineal y se obtiene un periodograma unilátero mediante `rFFT`.
2. Para `Temp`, se construye un Hovmöller por estación y profundidad; luego, a una profundidad fija, se extrae la serie temporal, se remueve la tendencia lineal, se aplica una ventana de Hann y se calcula una PSD unilátera.
3. Para `U` y `V`, primero se interpolan desde la malla C desfasada a la malla de trazadores; después se construyen `U_hov` y `V_hov`. El cálculo espectral explícito encontrado en el proyecto es el espectro rotatorio complejo `U+iV` en `Espectros.ipynb`.

## 6. Dos observaciones que conviene no ocultar

1. En `guardar_theta_anoma_npz_escenario_unico()`, la resta del perfil `tRef` está comentada, así que la variable `anom` no es actualmente una anomalía respecto a `tRef`, sino el campo seleccionado recortado en el tiempo.
2. En `plot_anom_timeseries_and_spectrum_all_stations()`, el eje de frecuencia sí se expresa en `cph`, pero la PSD no se multiplica por `3600`; por eso la etiqueta dice `cph aprox.`. En el notebook `Espectros.ipynb` esa conversión sí está aplicada.

## 7. Archivos clave

- `verification/Output_IWBay/MIT_DatProcesW.py`
- `verification/Output_IWBay/Espectros.ipynb`


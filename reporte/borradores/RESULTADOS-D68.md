# Resultados D-68 (punto 1): latencia en Clase A y exponente de pérdida

*Borrador del 2026-12-19. Solo descriptivo: no afirma novedad. Si estos resultados son un aporte lo decide la revisión de literatura, que va aparte.*

Script: [`../scripts/d68_latencia_exponente.py`](../scripts/d68_latencia_exponente.py). Solo lee `../datos/` y deja las tablas en [`d68_cifras/`](d68_cifras/) y las figuras en [`d68_figuras/`](d68_figuras/). Semilla fija: 20261219. Bootstrap de 10 000 remuestreos, IC 95 % por percentiles.

```bash
python -I reporte/scripts/d68_latencia_exponente.py
```

---

## A. Latencia del comando en Clase A frente al PDR

**Métrica.** `lat_tx_estimada_s` de `latencias.csv`: el uplink que abre la ventana, más 5 s de RX1, menos el encolado. Es la emisión estimada, no la recepción en la sonda **(inferido)**.

### Por sesión

| Sesión | Válida | PDR (fCnt) | T uplink | Pings con txack / encolados | Mediana [IC 95 % bootstrap] | p25–p75 | p90 | Máximo | > T + 5 s |
|---|---|---|---|---|---|---|---|---|---|
| 41 · cerro, T-Beam | sí | 92,0 % | 8,0 s | 28 / 41 ¹ | **9,6 s** [8,0; 11,1] | 7,6–11,4 | 12,3 s | 22,2 s | 7,1 % |
| 62 · punto NE, T3 | no | 100 % | 20,0 s | 8 / 9 | 5,6 s [5,6; 5,7] | 5,6–5,7 | 5,7 s | 5,7 s | 0 % |
| 63 · punto NE, T3 | no | 97,5 % | 20,0 s | 26 / 32 | 6,3 s [6,1; 6,4] | 6,0–6,4 | 6,5 s | 6,6 s | 0 % |
| 64 · punto NE, T3 | sí | 47,3 % | 20,0 s | 37 / 39 | **46,2 s** [26,2; 68,1] | 7,9–88,1 | 167,2 s | 226,9 s | 67,6 % |

¹ En la 41 solo hay captura de txack desde las 14:17 UTC; los 13 primeros pings no tienen emisión registrada.

Fuente: [`d68_cifras/latencia_por_sesion.csv`](d68_cifras/latencia_por_sesion.csv). Las cifras de la bitácora (9,6 s; 46,2 s y 226,9 s) se reproducen. Las sesiones 62 y 63 no sirven como referencia: el ping de 60 s es múltiplo del ciclo de 20 s y queda en fase justo antes de un uplink (ya señalado en el reporte, §4.3).

**Entre condiciones** (41 frente a 64, [`latencia_comparacion_41_64.csv`](d68_cifras/latencia_comparacion_41_64.csv)): la diferencia de medianas es de +36,6 s [16,2; 59,2]. Como los periodos de uplink son distintos (8 s frente a 20 s), se compara también la espera normalizada, (lat − 5 s) / T: 0,58 frente a 2,06 periodos, diferencia +1,48 [0,36; 2,70]; U de Mann-Whitney p = 0,006. Es una sola sesión por condición, con sonda, sitio, gateway y periodo distintos: la diferencia no se puede atribuir solo al PDR.

### Por qué crece: tres modelos

![Latencia medida frente a los modelos](d68_figuras/d68_latencia_ecdf_modelos.png)

1. **Espera al siguiente uplink recibido, con pérdidas independientes.** Latencia = 5 s + U(0, T) + K·T, con K geométrica según el PDR. Explica la sesión 41 (mediana del modelo 9,4 s; KS p = 0,98; > T + 5 s: 7,6 % frente a 7,1 % medido). **No explica la 64:** el modelo da una mediana de 27,2 s y un p90 de 78,6 s, frente a 46,2 s y 167,2 s medidos (KS p = 0,001).
2. **Espera al siguiente uplink recibido, con la traza real.** Usa los instantes reales de los uplinks recibidos, con sus ráfagas de pérdida. Mejora poco en la 64: mediana 28,1 s, p90 91,1 s (KS p = 0,008).
3. **Cola FIFO con la traza real.** Cada uplink recibido abre RX1 y saca **un solo** ping: el más antiguo que esté encolado. Usa solo los instantes de encolado (`downlinks.csv`) y de los uplinks recibidos (`telemetria.csv`), no el txack. **Reproduce 34 de 37 pings de la 64 y 26 de 28 de la 41 con menos de 1 s de error**, y la mediana de la 64 (46,2 s). Detalle por ping en [`latencia_saltos_por_ping.csv`](d68_cifras/latencia_saltos_por_ping.csv).

**Lectura.** En la sesión 64 la latencia crece por dos causas que se suman:

- **la espera al siguiente uplink que llega al servidor**, que con un PDR del 47 % es de unos T/PDR ≈ 42 s de media entre uplinks recibidos; y
- **la cola de pings**. El microservicio encola un ping cada 60 s y cada uplink recibido solo saca uno. La ocupación (T/PDR)/60 s es ≈ 0,7 en la 64, frente a ≈ 0,15 en la 41. En 17 de los 37 pings de la 64 había otro ping pendiente al encolar, hasta 3 a la vez. Los peores casos, de 167 a 227 s, son el final de la sesión, cuando se acumularon tres pings.

**Consecuencia para el dato de la bitácora.** Los 46,2 s y los 226,9 s describen el **procedimiento de medida** (un ping cada 60 s) sobre un enlace con PDR del 47 %, no la latencia de un comando aislado. Para un comando único, sin cola, el modelo 2 da una mediana de unos 28 s y un p90 de unos 91 s en esas condiciones **(inferido)**.

**Discrepancias que quedan.** En la 41, el ping 18 esperó dos uplinks recibidos de más (22,2 s frente a 6,1 s del modelo) y el 27 da 4,9 s, menos que los 5 s de RX1: probablemente un error de emparejamiento o de reloj. En la 64, los pings 24 a 26 salieron 20 s más tarde de lo que predice la cola: un uplink recibido no produjo emisión, o la produjo para un ping sin txack capturado. Los datos no permiten distinguirlo.

### Límites

- **n pequeño:** 28 y 37 pings, en **una sesión por condición**. Los IC bootstrap de la mediana no recogen la variación entre sesiones.
- **Confusión:** la 41 y la 64 difieren a la vez en PDR, periodo, sonda (T-Beam frente a T3), sitio y gateway.
- **Latencia inferida:** es la emisión estimada en el gateway, no la recepción en la sonda. Faltan los pings sin txack (13 en la 41, 2 en la 64), que no entran en la distribución.
- **El PDR de la 64 es por huecos de fCnt** (cota superior). Si el real fuera menor, la ocupación de la cola sería mayor.
- **La cola es un artefacto del protocolo.** Un ping cada 60 s mide bien un enlace bueno, pero con PDR bajo se mide a sí mismo. Para la segunda campaña conviene encolar el siguiente ping solo cuando el anterior haya salido, o registrar la profundidad de la cola **(propuesta, no aprobada)**.
- **Sin Clase C propia:** no hay término de comparación de esta campaña (reporte, §4.3).

---

## B. Exponente de pérdida de trayecto (ajuste log-distancia)

**Selección,** igual que en `t1_analisis.py`: sesiones válidas, mejor gateway el del laboratorio, sitio estático (banco, terraza o cerro), mediana de RSSI y de distancia por sesión, d ≥ 0,1 km. Regresión de la mediana de RSSI contra 10·log10(d).

![Ajuste y jackknife](d68_figuras/d68_exponente_ajuste_jackknife.png)

| Magnitud | Valor |
|---|---|
| Puntos (sesiones) | **12**, de **3 sitios**, con 6 distancias distintas |
| Uplinks detrás de las medianas | 1351 |
| Rango de distancias | 0,1–15,2 km (8 puntos entre 0,1 y 0,3 km; 3 a 2,8 km; 1 a 15,2 km) |
| Exponente *n* | **1,89** (error típico 0,37) |
| IC 95 % (t, 10 gl) | [1,07; 2,71] |
| IC 95 % bootstrap por sesión | [1,29; 2,86] |
| Jackknife (quitar una sesión) | 1,74–2,44 |
| Redondeo de la distancia (±0,05 km) | 1,74–1,96 (p2,5–p97,5) |
| RSSI(1 km) | −100,0 dBm |
| σ residual | 9,0 dB |
| R² | 0,72 |

Fuente: [`exponente_resumen.csv`](d68_cifras/exponente_resumen.csv), [`exponente_jackknife.csv`](d68_cifras/exponente_jackknife.csv), [`exponente_subconjuntos.csv`](d68_cifras/exponente_subconjuntos.csv) y [`exponente_puntos.csv`](d68_cifras/exponente_puntos.csv). Se reproducen *n* = 1,89 y σ = 9,0 dB del reporte.

| Subconjunto | Puntos | Rango | *n* [IC 95 % t] | σ |
|---|---|---|---|---|
| Todos | 12 | 0,1–15,2 km | 1,89 [1,07; 2,71] | 9,0 dB |
| Sin el cerro | 11 | 0,1–2,8 km | 2,44 [1,52; 3,37] | 7,8 dB |
| Sin la terraza | 9 | 0,1–15,2 km | 1,41 [0,30; 2,51] | 9,1 dB |
| Solo el banco | 8 | 0,1–0,3 km | 2,67 [−1,56; 6,89] | 9,3 dB |

### Límites

- **El exponente depende de un solo punto.** Sin la sesión del cerro, *n* pasa de 1,89 a 2,44. El cerro es una sola sesión de un solo día.
- **Pocos sitios.** Tres sitios y seis distancias distintas; los 8 puntos del banco están entre 0,1 y 0,3 km, y solos no determinan *n*.
- **Geometrías mezcladas.** El banco es urbano y sin línea de vista; la terraza es casi LoS con un edificio en el trayecto, y el cerro, LoS con Fresnel despejado. Un solo exponente para las tres describe la mezcla, no una ley de propagación.
- **El IC es ancho** (de ~1,1 a ~2,9): es compatible con espacio libre (*n* = 2) y con valores urbanos típicos.
- **Resolución de la distancia:** 0,1 km. Cerca del gateway eso pesa: 0,1 frente a 0,15 km son 3,3 dB con *n* = 1,89. El efecto sobre *n* es pequeño (1,74–1,96).
- **Mezcla de SF y de sondas.** Los puntos son SF9 (banco), SF7 (terraza, T-Beam) y SF10 (cerro y terraza con la T3, sesión 54). El RSSI no depende del SF, pero sí cuáles paquetes llegan: en la terraza con SF7 solo se miden los que superan el umbral, y la mediana queda sesgada hacia arriba.
- **Un gateway y una antena**, sin calibrar la ganancia de la antena de las sondas.
- **Medianas por sesión:** no hay pseudorréplica, pero cada punto pesa igual aunque tenga de 30 a 290 uplinks.

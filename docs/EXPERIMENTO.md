# Protocolo experimental — Radiosonda PICARO sobre LoRaWAN

**Proyecto:** pruebas_terreno
**Versión del protocolo:** 1.3
**Fecha de redacción:** 2026-07-18 · **Revisado:** 2026-07-19 · 2026-12-19 (rev. 1.3)
**Estado:** pre-registrado (redactado **antes** de la toma de datos)

> Este documento fija objetivos, hipótesis, criterios numéricos y plan de
> análisis **antes** de recoger un solo dato. Es deliberado: si el criterio de
> éxito se define después de ver los resultados, siempre se encuentra alguna
> partición de los datos que "sale bien". Cualquier análisis no previsto aquí y
> realizado a posteriori debe declararse como **exploratorio** en la memoria
> técnica, no como confirmatorio.
>
> Toda modificación posterior a la primera corrida se registra en
> [`../BITACORA.md`](../BITACORA.md) con fecha y motivo.
>
> **Revisión 1.1 (2026-07-19), antes de tomar ningún dato.** Se corrigen los
> intervalos de uplink, que eran físicamente imposibles con la configuración real
> del servidor (§5.1), y se reduce el tamaño de muestra de 600 a 300 uplinks por
> corrida (§5.2). El criterio de fondo es nuevo y vinculante: **la configuración
> global del servidor no se modifica por este experimento**. Si un parámetro del
> diseño no cabe, se ajusta el diseño.
>
> **Revisión 1.2 (2026-07-19), antes de tomar ningún dato.** Se separa *seleccionar*
> de *arrancar* una corrida: el arranque pasa a ser un acto explícito del operador
> (§6.2), de modo que ningún uplink se registre mientras aún se monta el equipo. Se
> define cómo se separan los intentos de una corrida abortada (§5.2) y se eleva a
> sección propia la dependencia del device profile del servidor (§6.4), que es el
> único fallo de configuración capaz de refutar H4 sin dejar rastro. Se corrige una
> variable controlada que no correspondía al firmware real: el OLED **no** se apaga
> solo (§3.3). El procedimiento operativo detallado vive en
> [`MANUAL-DE-CAMPO.md`](MANUAL-DE-CAMPO.md).
>
> **Revisión 1.3 (2026-12-19), después de la primera campaña y antes de la segunda.**
> Dos cambios, sin tocar ningún criterio numérico. (1) La colocación de la sonda pasa a
> ser una condición controlada, fijada en el §3.1 del manual (A-09, D-69), y un PDR por
> debajo del 80 % en URBANO móvil se reporta como resultado, no como fallo (§9.2,
> §10.2). (2) Se añade la **Adenda 2** al final: el diseño de la segunda campaña, que
> mide la Clase C (H4) en TERRAZA y CERRO16 con más de una jornada por escenario.

---

## 1. Objetivo y preguntas de investigación

### 1.1 Objetivo general

Caracterizar el comportamiento de una radiosonda LoRaWAN en tres condiciones de
propagación representativas, y cuantificar el coste y el beneficio de operar en
**Clase C** frente a **Clase A**.

### 1.2 Preguntas de investigación

| ID | Pregunta |
|---|---|
| **P1** | ¿Qué relación de paquetes entregados (PDR) se obtiene en cada escenario, y cómo evoluciona con la distancia? |
| **P2** | ¿Cuánto se reduce la autonomía al mantener el receptor permanentemente activo (Clase C)? |
| **P3** | ¿Cuánto se reduce la latencia del comando de corte en Clase C respecto a Clase A? |
| **P4** | ¿Es alcanzable un enlace a **16,35 km** con SF10 y línea de vista, con la instalación de gateway disponible? |

### 1.3 Alcance y no-objetivos

Este experimento **no** pretende:

- Determinar el alcance máximo absoluto del sistema (requeriría un barrido de SF
  y de posiciones, no tres puntos fijos).
- Optimizar el consumo del firmware. El consumo se **mide**, no se optimiza.
- Evaluar ADR. ADR está desactivado en las seis corridas por diseño (§3.3).

---

## 2. Hipótesis

Cada hipótesis se enuncia en forma falsable y con criterio numérico explícito.
`H0` es la hipótesis nula; se rechaza según el criterio indicado.

> **Nota de estado (2026-08-30).** La Serie 2 cubre **H1** y **H2** (cobertura,
> con el primer dato real del escenario CERRO16 a 15,27 km), **H4** (latencia
> de downlink Clase A frente a Clase C, en el par CERRO16-A/CERRO16-C) y **H5**
> — que es la que se pone a prueba de forma más directa: las dos corridas del
> cerro son, literalmente, el experimento de viabilidad del enlace a 15,27 km.
> **H3**
> ya había salido de la campaña de campo hacia un ensayo de banco independiente
> (Adenda 1, al final de este documento). Detalle del diseño y el pronóstico de
> la Serie 2 en §5.4 y en [`../BITACORA.md`](../BITACORA.md), entrada
> 2026-08-30 (plan).

### H1 — Cobertura por escenario

> **H1:** El PDR difiere significativamente entre los tres escenarios.

- **H0₁:** PDR(esc.1) = PDR(esc.2) = PDR(esc.3)
- **Criterio de rechazo:** prueba de χ² sobre la tabla de contingencia
  (entregados / perdidos) × (escenario), con **α = 0,05**.
- **Estimación por corrida:** PDR = *n* recibidos en servidor / *n* enviados
  según registro del dispositivo (§7.1).

### H2 — Independencia entre clase y cobertura (**control**)

> **H2:** El PDR **no** difiere entre Clase A y Clase C dentro del mismo escenario.

Esta es la hipótesis de **control** del diseño, y merece un párrafo aparte
(§2.1). Es la única cuyo resultado esperado es la **no** diferencia.

- **H0₂:** PDR(A) = PDR(C) para cada escenario.
- **Criterio:** se **espera no rechazar** H0₂. Se declara problema de método solo
  si se cumplen **las dos condiciones a la vez**:
  1. χ² sobre (entregado × clase) significativo con **α = 0,05**, y
  2. |PDR(A) − PDR(C)| > **5 puntos porcentuales**.
- **Por qué las dos.** Con *n* = 300 por corrida, el χ² detecta como significativa
  una diferencia de 3–4 pp que carece de relevancia práctica. Usado en solitario
  llevaría a descartar corridas válidas. Exigir además un tamaño de efecto mínimo
  separa «hay señal estadística» de «la diferencia importa». **Ambos valores se
  reportan**, aunque solo uno se cumpla.
- **Interpretación de un fallo:** un rechazo de H0₂ **no** es un hallazgo sobre
  LoRaWAN; es un indicio de que el método experimental está contaminado
  (§2.1, §9).

### H3 — Coste de la Clase C en autonomía

> **H3:** La corriente media consumida en Clase C es significativamente mayor que
> en Clase A.

- **H0₃:** Ī(C) ≤ Ī(A)
- **Criterio de rechazo:** Ī(C) − Ī(A) ≥ **3 mA** de forma consistente en las
  tres parejas de corridas. Contraste: *t* de Student pareado por escenario,
  **α = 0,05**.
- **Magnitud esperada:** la recepción continua del SX1262 se sitúa en el orden de
  **5–10 mA**. Un resultado por debajo de 3 mA obligaría a verificar que la Clase
  C está realmente activa (§9.4).
- **Métrica derivada:** autonomía estimada en horas = capacidad útil (mA·h) /
  Ī, reportada para ambas clases.

### H4 — Beneficio de la Clase C en latencia de downlink

> **H4:** La latencia del comando de corte es sustancialmente menor en Clase C.

- **H0₄:** mediana de latencia(C) ≥ mediana de latencia(A)
- **Criterio de rechazo:** mediana(C) ≤ **1 s** y mediana(A) ≥ **0,4 × intervalo
  de uplink** del escenario. Contraste: *U* de Mann-Whitney, **α = 0,05**.
- **Predicción teórica:** en Clase A el comando espera al siguiente uplink, por lo
  que su latencia se distribuye ~uniformemente en [0, intervalo] con media ≈
  **intervalo/2**, más `rx1_delay`. En Clase C la latencia debe aproximarse al
  RTT de red (~180 ms medidos México↔servidor en la nube) más el tiempo de aire del
  downlink en RX2.

### H5 — Viabilidad del enlace a 16,35 km

> **H5:** El enlace a 16,35 km con SF10 y LoS es viable.

- **Criterio de aceptación:** PDR ≥ **50 %** en el escenario 3, con SNR mediano
  ≥ **−15 dB**.
- **Por qué 50 % y no el 80 % de los otros escenarios.** A esta distancia, en el
  límite del presupuesto útil, recibir la mitad de los paquetes ya demuestra que
  el enlace existe y es explotable con redundancia. Aplicar el mismo umbral que en
  entorno urbano haría fallar el criterio aunque el enlace funcionase, que es
  precisamente el error que se quiere evitar al pre-registrar el criterio.
- **Nota:** esta hipótesis es de **viabilidad**, no comparativa. Un resultado
  negativo no invalida el experimento; documenta un límite (§9.5).

### 2.1 Sobre H2: por qué el control está integrado en el diseño

La clase LoRaWAN describe el comportamiento del **receptor** del nodo. No
modifica la potencia de transmisión, el factor de propagación, el ancho de banda
ni el canal de subida. En consecuencia, **la clase no puede afectar físicamente a
la probabilidad de que un uplink llegue al gateway**.

Esto convierte a H2 en un control gratuito e integrado: al medir cada escenario
dos veces con la única diferencia de la clase, se obtiene una **réplica** de la
medida de cobertura. Si ambas coinciden dentro del margen de 5 puntos, se gana
confianza en que el procedimiento es reproducible. Si divergen, existe una
variable no controlada —deriva temporal de la propagación, cambio de ruta,
caída de tensión de batería (§9.3)— y las conclusiones sobre H1 y H5 quedan en
entredicho hasta resolverlo.

Un experimento que no puede detectar su propio fallo no es un experimento.

### 2.2 Lo que H5 realmente pone a prueba

El presupuesto de enlace calculado para este trayecto concreto (§4.4) arroja un
margen de **43,6 dB en SF10** y de **36,6 dB en SF7**. Con línea de vista limpia,
el enlace de 16,35 km funcionaría **incluso en SF7**.

De ahí se sigue una precisión importante para la memoria técnica: **H5 no pone a
prueba la sensibilidad del factor de propagación, sino la geometría del
trayecto**. SF10 se elige por margen frente a obstrucción parcial y
desvanecimiento, no porque haga falta para cubrir la distancia. Si H5 se rechaza,
la causa estará casi con seguridad en el despeje del terreno (§9.5), no en el DR
elegido.

---

## 3. Variables

### 3.1 Variables independientes (manipuladas)

| Variable | Niveles | Cómo se fija |
|---|---|---|
| **Escenario** | 1 URBANO (móvil en vehículo), 2 TERRAZA (piso 5 exterior), 3 CERRO16 (LoS 16,35 km) | Ubicación física + perfil de radio, seleccionado con el botón |
| **Clase LoRaWAN** | A, C | Menú del dispositivo → `setClass()` en RadioLib **y** device profile de ChirpStack. Las dos mitades deben coincidir (§6.4) |

La selección se hace **en campo con el botón físico** y persiste en NVS; no
requiere recompilar ni conectar un portátil. Un único binario cubre las seis
corridas, lo que además garantiza que el firmware es idéntico en todas ellas
(§3.3).

Diseño factorial completo 3 × 2 = **6 corridas** (§5).

### 3.2 Variables dependientes (medidas)

| Variable | Unidad | Fuente | Definición operativa |
|---|---|---|---|
| **PDR** | % | (a) ∩ (b) por `fCnt` | recibidos / enviados |
| **RSSI** | dBm | (b) `rxInfo` | mediana por tramo de distancia |
| **SNR** | dB | (b) `rxInfo` | mediana por tramo de distancia |
| **Corriente media Ī** | mA | (a) `batt_mA` | media temporal sobre la corrida |
| **Autonomía** | h | derivada de Ī | capacidad útil / Ī |
| **Latencia de downlink** | ms | (c) − marca de encolado en servidor | t(GPIO) − t(encolado) |
| **Airtime acumulado** | s | (a) `airtime_ms` | Σ por corrida |
| **Ciclo de trabajo real** | % | derivada | airtime acumulado / duración |
| **Distancia** | m | (a) lat/lon vs posición del gateway | Haversine |

### 3.3 Variables controladas (fijadas e idénticas en las seis corridas)

| Variable | Valor | Justificación |
|---|---|---|
| **ADR** | **Desactivado** | Con ADR activo, la red cambiaría el DR durante la corrida y el escenario dejaría de ser una condición fija |
| **DR / SF** | Fijo por escenario (§5.1) | Variable de diseño, no ajustable en vuelo |
| **Potencia TX** | Máxima permitida en US915 sub-banda 2, idéntica en todas | Evita confundir clase con potencia |
| **Región / sub-banda** | US915, sub-banda 2 (canales 8–15 + 65) | Coincide con el gateway y el servidor |
| **`rx1_delay`** | **5 s** | Valor del servidor compartido, que **no se modifica** (§4.2). Determina el ciclo mínimo de uplink (~6,5 s) y, con él, los intervalos de §5.1 |
| **Payload** | 11 bytes (+3 opcionales) | Idéntica carga útil ⇒ airtime comparable entre clases |
| **Gateway** | SenseCAP M2, misma posición y antena | Cambiar la instalación invalidaría la comparación entre escenarios |
| **Carga inicial de batería** | 100 %, misma referencia | Crítico para H3 y para evitar el confusor de §9.3 |
| **Dispositivo** | El mismo nodo físico | Elimina variabilidad entre unidades |
| **Firmware** | **Binario idéntico** en las seis corridas; escenario y clase se eligen en el menú y persisten en NVS | Trazabilidad, y elimina el riesgo de compilar mal una corrida |
| **OLED** | **Permanentemente encendido** en las seis corridas | Es la única verificación en campo de que la sonda transmite, y el menú necesita verse. Al ser idéntico en A y C no introduce sesgo entre clases, pero **sí impide medir H3 en campo**: consume 20–30 mA y sepultaría la diferencia A/C de 5–10 mA (ver la nota siguiente) |

> **Sobre el OLED y H3.** Una versión anterior de este protocolo daba por hecho un
> apagado automático de la pantalla a los 30 s. **Ese comportamiento no existe en el
> firmware** y su ausencia se confirmó revisando el driver. La consecuencia no es que
> falte implementarlo, sino que refuerza una decisión ya tomada por otra vía: **H3 no
> es medible en campo** y se traslada a banco (Adenda 1). El AXP2101 de esta placa no
> mide corriente de batería, y la caída de tensión esperable en 40 minutos (~1,4 mV)
> queda por debajo del ruido de la propia lectura (5–20 mV). Añadir ahora un apagado
> automático sería además contraproducente: el menú tiene que poder verse parpadear y
> la pantalla de `FINALIZADO` tiene que ser legible al llegar a la sonda.

---

## 4. Materiales y equipo

### 4.1 Nodo (radiosonda)

| Elemento | Especificación |
|---|---|
| Placa | LilyGo T-Beam Supreme (ESP32-S3) |
| Radio | SX1262, 868/915 MHz |
| GNSS | Quectel L76K (UART) — posición y **referencia horaria UTC** |
| Sensor ambiental | BME280 (I²C) — temperatura |
| PMU | AXP2101 (I²C) — tensión y **corriente** de batería |
| Almacenamiento | microSD (SPI) — registro local |
| Firmware | ESP-IDF v5.x + RadioLib 7.7.x |
| Antena | De serie del T-Beam Supreme, ~2 dBi (valor asumido en §4.4) |

### 4.2 Infraestructura

| Elemento | Especificación |
|---|---|
| Gateway | SenseCAP M2, 8 canales, US915 sub-banda 2, Basics Station sobre TLS mutuo |
| Servidor de red | ChirpStack 4.19.0 (servidor en la nube) |
| Consola / API | `lns.pi-caro.org` · `api.pi-caro.org` |
| Broker MQTT | `mqtt.pi-caro.org:8883` (TLS) |
| Captura en servidor | Dashboard PICARO Mission Control → SQLite |
| Device | `0011223344550001` — **el mismo del ejercicio 09**, reutilizado |
| Device profiles | Dos perfiles **nuevos** (Clase A y Clase C), ambos con el codec de 11/14 bytes |

> **El servidor no se modifica.** La configuración global —regiones, `rx1_delay`,
> temporizadores— queda intacta: la comparten el ejercicio 09 y los equipos del
> curso, y alterarla por este experimento rompería trabajo ajeno.
>
> Lo admisible es **añadir**: los dos device profiles nuevos no tocan nada
> existente. El device se reutiliza y se le **conmuta el perfil** según lo que se
> vaya a ejecutar —ejercicio 09, corrida Clase A o corrida Clase C— y se devuelve
> al perfil del ejercicio 09 al terminar la campaña.

### 4.3 Emplazamientos

| Punto | Coordenadas | Terreno | Antena sobre el suelo |
|---|---|---|---|
| **Gateway** | `ubicación omitida` | 2000 m snm ⚠️ | 15,5 m |
| **CERRO16** | `21.8741637679742, -102.42482836119612` | 2400 m snm | ~1,5 m |
| **TERRAZA** | `21.93, -102.30` | < 1900 m snm | ~15 m (piso 5) |

Los 15,5 m del gateway se descomponen en azotea de un inmueble de dos plantas (8 m),
base del tinaco (1,5 m) y mástil (6 m). Antena **Raigen de fibra de vidrio,
5,8 dBi**, con 90 cm de coaxial (~0,3 dB de pérdida, despreciable).

**Distancias medidas (haversine):**

| Trayecto | Distancia | Rumbo |
|---|---|---|
| Gateway ↔ CERRO16 | **16,35 km** | — |
| Gateway ↔ TERRAZA | **2,74 km** | 118° (ESE) desde el edificio |

> ⚠️ **Dato pendiente de verificar.** La altitud de 2000 m del gateway procede de
> leer la curva de nivel más cercana en Google Maps, no de una medición. Resulta
> sospechosa: sitúa el gateway 100 m por encima de un edificio de la ciudad a
> 2,74 km, estando montado sobre una vivienda y no sobre un promontorio. Si el
> valor real fuese ~1890 m, la tabla de despeje de §9.5 se desplaza unos 110 m y
> el margen disponible se reduce en la misma medida. **Verificar antes de dar por
> cerrada la evaluación de H5.**
>
> **Verificado el 2026-08-29:** la sospecha era fundada — **1914 msnm** medidos
> en sitio (86 m menos). La distancia real al punto de operación del cerro es
> **15,266 km**. La evaluación con el perfil real está en la nota de revisión de
> §9.5: trayecto despejado.

### 4.4 Presupuesto de enlace calculado

Para el trayecto al cerro, en condiciones de espacio libre:

| Magnitud | Valor |
|---|---|
| Potencia de transmisión | +20 dBm |
| Ganancia de antena del nodo | ~2 dBi |
| FSPL a 16,35 km / 915 MHz | 115,9 dB |
| Ganancia de antena del gateway | +5,8 dBi |
| Pérdida de cable | −0,3 dB |
| **Potencia recibida estimada** | **−88,4 dBm** |

| Data Rate | Sensibilidad | Margen |
|---|---|---|
| DR0 / SF10 | −132 dBm | **43,6 dB** |
| DR1 / SF9 | −129 dBm | 40,6 dB |
| DR3 / SF7 | −125 dBm | 36,6 dB |

Para el escenario TERRAZA (2,74 km), el margen en SF7 es de **52,1 dB**.

La conclusión metodológica de estos números está en §2.2: el enlace no está
limitado por el presupuesto sino por la geometría del trayecto.

---

## 5. Diseño experimental

### 5.1 Matriz de corridas

Diseño factorial completo, 3 escenarios × 2 clases:

| Corrida | Escenario | DR / SF | Payload | Airtime aprox. | Intervalo | Duración | Clase | fPort |
|---|---|---|---|---|---|---|---|---|
| **1A** | URBANO — vehículo a 30–40 km/h | DR1 / SF9 | 14 B | ~226 ms | 8 s | 40 min | A | 11 |
| **1C** | URBANO — vehículo a 30–40 km/h | DR1 / SF9 | 14 B | ~226 ms | 8 s | 40 min | C | 12 |
| **2A** | TERRAZA — piso 5 exterior, LoS, 2,74 km | DR3 / SF7 | 14 B | ~72 ms | 8 s | 40 min | A | 13 |
| **2C** | TERRAZA — piso 5 exterior, LoS, 2,74 km | DR3 / SF7 | 14 B | ~72 ms | 8 s | 40 min | C | 14 |
| **3A** | CERRO16 — LoS a 16,35 km | DR0 / SF10 | 11 B | ~371 ms | 8 s | 40 min | A | 15 |
| **3C** | CERRO16 — LoS a 16,35 km | DR0 / SF10 | 11 B | ~371 ms | 8 s | 40 min | C | 16 |
| **4A** | VUELO — puntos fijos en altura y distancia (D-64) | DR0 / SF10 | 3 × 11 B | ~371 ms c/u | 20 s (ráfaga de 3 por minuto) | 55 min | A | 17 |

**VUELO (4A), añadida el 2026-09-28 (D-64).** No forma parte del factorial A×C: simula la
telemetría de la cápsula (55 min de vuelo) mandando **todos** los sensores de la T-Beam en
tres paquetes de 11 bytes por minuto, y se corre desde **puntos fijos** a distintas
distancias y alturas. Su objetivo es validar la curva de alcance de SF10 obtenida en el
cerro el 2026-09-27 (margen de +12,8 dB a 15,27 km; `analisis/resultados/20260927_cerro/INFORME.md`
§6) y comprobar que los downlinks (pings, y por extensión el corte) llegan a esa distancia.
Criterio de aceptación: PDR ≥ 50 %, el mismo que el cerro. Formato y métricas en
[`VUELO-ESPEC.md`](VUELO-ESPEC.md); análisis con `analisis/vuelo.py`.

Las duraciones son **consecuencia** de fijar 300 uplinks por corrida (§5.2), no un
parámetro independiente.

Notas sobre la elección de DR:

- **DR0 / SF10 es el máximo alcance disponible en US915.** SF11 y SF12 no existen
  para uplink en esta región. El escenario 3 usa por tanto el mejor presupuesto
  de enlace que la banda permite.
- **DR0 limita el payload a 11 bytes** por la restricción de *dwell time* de
  400 ms de US915 (~371 ms de airtime con 11 bytes). Esta restricción determinó
  el formato de payload de todo el proyecto (§7.2).
- **Los intervalos son consecuencia, no elección.** El servidor tiene
  `rx1_delay = 5 s` y no se modifica (§3.3, §4.2). En Clase A no se puede
  transmitir hasta cerrar RX1 (5 s) y RX2 (6 s), de modo que el ciclo mínimo es
  `airtime + rx1_delay + 1 s (RX2) + margen` ≈ **6,5 s**. Los intervalos de
  5 / 2,5 / 3 s de la versión 1.0 eran **físicamente imposibles**: el stack los
  habría retrasado por su cuenta y la cadencia real no habría coincidido con la
  nominal, invalidando el cálculo de ciclo de trabajo. Los 7 / 7 / 8 s actuales
  son el mínimo con margen razonable.

### 5.2 Tamaño de muestra

Fijado **antes** de la toma de datos:

| Métrica | Valor por corrida | Justificación |
|---|---|---|
| **Uplinks** | **300 exactos** — la corrida termina al alcanzarlos | Con PDR ≈ 0,8 el error estándar es √(0,8·0,2/300) ≈ 2,3 pp. La diferencia de dos proporciones queda en ≈ 3,3 pp, de modo que el efecto mínimo de 5 pp de H2 sigue siendo resoluble, aunque con menos holgura que con 600 |
| **Duración** | *Derivada:* 35 / 35 / 40 min | Consecuencia del intervalo de cada escenario |
| **Pings de downlink** | **≥ 30** por corrida | Permite estimar mediana y RIC de la latencia con robustez |

**Por qué 300 y no 600.** Con intervalos de 7–8 s, 600 uplinks serían 70–80 min por
corrida y unas **7 horas de campo** para las seis, sin contar desplazamientos.
300 mantienen un PDR estable y hacen la campaña ejecutable en las fechas
previstas. Es una concesión consciente de precisión a favor de viabilidad, y
queda declarada aquí en lugar de descubrirse a mitad de campaña.

**Por qué se fija el número de uplinks y no el tiempo.** Con una duración fija de
35 minutos los escenarios darían 300, 300 y 262 uplinks: el del cerro tendría
menos muestras y su PDR no sería directamente comparable por tener distinta
precisión estadística. Fijando *n* se iguala el peso estadístico de las seis
corridas. La disparidad es menor que en la versión 1.0 —los intervalos son ahora
casi iguales— pero el criterio se mantiene, y además el firmware cuenta paquetes,
no minutos.

Una corrida que no alcance los 300 uplinks se **marca como parcial y se repite**.
Los datos parciales se conservan, pero solo las corridas completas entran en el
análisis principal; su uso en cualquier análisis secundario debe declararse.

**Cómo se separan los intentos.** Un intento parcial y su repetición comparten
escenario, clase y `fPort`, de modo que sin una separación explícita acabarían
mezclados y el conjunto resultante no describiría ninguna de las dos situaciones. El
firmware la establece en el origen: al reanudar una corrida abortada el mismo día
sondea la microSD y abre un fichero nuevo con número de intento
(`20260814-CERRO16-C-2.csv`). El análisis los trata como **corridas distintas** —
todos figuran en `resumen.csv`, pero la comparación A vs C (H2) y las figuras utilizan
el intento **más completo** de cada celda y declaran por escrito cuáles quedaron fuera.

La alternativa —fundir los intentos— fue descartada: si una corrida se abortó fue por
alguna razón, casi siempre un cambio en las condiciones, y sumar 20 uplinks tomados
bajo una circunstancia a 300 tomados bajo otra introduce precisamente el sesgo que el
control de H2 pretende detectar. Sumarlos después, si se justifica, es trivial;
separarlos una vez mezclados, imposible.

### 5.3 Réplicas y orden

- **Réplicas:** 1 réplica por celda en la primera campaña (6 corridas). El par
  A/C de cada escenario actúa además como réplica de la medida de cobertura
  (§2.1).
- **Alternancia obligatoria:** dentro de un escenario, las corridas A y C se
  ejecutan **el mismo día y consecutivas**, alternando el orden de inicio entre
  escenarios (p. ej. esc.1 → A,C; esc.2 → C,A; esc.3 → A,C). Esto reparte
  cualquier deriva temporal entre ambas clases en lugar de cargarla sobre una.
- **Carga de batería:** cada corrida comienza con la batería a plena carga y la
  misma referencia de tensión.

### 5.4 Nota de estado — Serie 1 ejecutada, Serie 2 en curso

> **Serie 1 (16-21 de agosto de 2026).** Se ejecutaron corridas de los
> escenarios URBANO y TERRAZA. **Ninguna corrida alcanzó el criterio de PDR**
> de §10.2 (PDR observado entre 3 % y 69 %, frente al ≥ 80 % exigido en esos
> escenarios). El diagnóstico posterior —cuatro pruebas de banco con el mismo
> equipo, PDR 96,7-100 %— descarta una avería (`docs/PRUEBA-RF-BANCO.md`;
> A-09 reformulada en la bitácora). La explicación es que el escenario URBANO
> es **NLOS y se aleja hasta 6 km** en vehículo: a 300 m el mismo equipo
> entrega el 97 %. Es un resultado legítimo del protocolo (§10.1: rechazar una
> hipótesis no es un fracaso), no un fallo de método.
>
> **Serie 2 (2026-08-30).** Ejecuta cuatro corridas, no las seis de la matriz
> de §5.1: **URBANO Clase C, CERRO16 Clase A, CERRO16 Clase C y una repetición
> de URBANO Clase C** (fPort 12, 15, 16 y 12 de nuevo, con sufijo `-2` por
> §5.2). Da el primer dato real de cobertura del escenario CERRO16 —las
> corridas etiquetadas `CERRO16-A/C` anteriores eran pruebas de banco en
> entorno urbano, no el cerro, y quedan fuera del análisis— y el primer par
> A/C del cerro para H4. El trayecto está verificado LoS con Fresnel despejado
> (§9.5) y el pronóstico de enlace es favorable. Detalle completo del plan,
> pronóstico numérico y riesgos operativos en [`../BITACORA.md`](../BITACORA.md),
> entrada 2026-08-30 (plan).
>
> El escenario TERRAZA y el resto de la matriz de §5.1 no cubierto por la
> Serie 1 ni la Serie 2 quedan pendientes de una campaña posterior.

---

## 6. Procedimiento de campo

### 6.1 Antes de salir

1. Verificar que el gateway aparece **ONLINE** en la consola.
2. Confirmar `rx1_delay = 5 s` en la configuración de región del servidor.
   **No se modifica:** los intervalos del experimento se derivan de él, no al revés.
   El firmware fuerza un **join OTAA real en cada arranque** (`FORCE_FRESH_JOIN = 1`):
   `JOIN OK` prueba que hay gateway en rango, en lugar de reutilizar una sesión de NVS
   que dejaría transmitir sin enlace confirmado. Un join que no entra en el cerro
   **aborta la corrida y es un resultado válido** (no hay cobertura en ese punto), no
   un fallo del equipo; se registra en la hoja de campo.
3. Asignar al device `0011223344550001` el **device profile correspondiente a la
   clase de la corrida** (A o C) y confirmar que lleva el codec de 11/14 bytes
   (`python servidor/perfil.py terreno-a` o `terreno-c`; ver §6.4).
   Al terminar la campaña, devolverlo al perfil del ejercicio 09.
4. Arrancar el dashboard en modo `mqtt` y comprobar que recibe.
5. Insertar microSD **vacía o con nombre de corrida único**; verificar espacio.
6. Sincronizar el reloj del equipo que encola downlinks con UTC.
7. Cargar la batería al 100 %.

### 6.2 Por cada corrida

El orden de los tres primeros pasos **no es arbitrario**: el device profile va antes
que todo lo demás porque es la única condición del experimento que la sonda no puede
verificar ni corregir por sí misma (§6.4).

1. **Ajustar el device profile del servidor a la clase de la corrida**
   (`python servidor/perfil.py terreno-a` | `terreno-c`).
2. Encender la sonda y esperar `JOIN OK` en el OLED. El join ocurre **antes** de
   elegir la corrida, de modo que al confirmar el primer uplink salga en el acto.
3. En el menú, seleccionar escenario y clase con **pulsaciones cortas**, y verificar
   en pantalla que el `fPort` y el perfil requerido son los previstos.
   **Navegar el menú no transmite:** nada se aplica hasta confirmar.
4. Verificar en la traza serie: región, DR, SF, clase y **ADR desactivado**. El
   `rx1_delay` debe ser **5 s**, que es el valor del servidor y no se modifica; si
   aparece otro, la sesión guardada en NVS es antigua y hay que rehacer el join.
5. Esperar **fix GNSS válido** (≥ 4 satélites).
6. **Arrancar con doble pulsación** y registrar en la hoja de campo (§6.3) la hora
   UTC de inicio. La corrida comienza en ese instante, no antes.
7. Ejecutar hasta **300 uplinks** sin interrupciones. El firmware indica el progreso
   en el OLED (`TX n/300`) y muestra `FINALIZADO` al terminar, sin encadenar la
   siguiente corrida.
8. Durante la corrida, encolar **≥ 30 pings de latencia** (fPort 98) en instantes
   **aleatorios**, no periódicos, para no correlacionarlos con el ciclo de uplink.
9. Registrar hora UTC de fin y observaciones.
10. Extraer y respaldar el CSV de la microSD **antes** de la siguiente corrida.

**Si una corrida se aborta** (pulsación larga), lo registrado se conserva: al reanudar
el mismo escenario y clase el mismo día, el firmware crea un fichero con número de
intento (`20260814-CERRO16-C-2.csv`) en lugar de reutilizar el anterior. Los intentos
se analizan como **corridas distintas** (§5.2). Debe anotarse **el motivo del aborto**
en la hoja de campo: un intento corto sin explicación no es interpretable.

> En la cima del Cerro del Muerto **sí hay cobertura de datos** (verificado en
> sitio el 2026-07-19), pero no se depende de ella. El OLED es la
> única forma de verificar en campo que la sonda transmite y mantiene fix, y el
> log de microSD el único registro hasta el regreso. Comprobar el OLED antes de
> dar por iniciada la corrida deja de ser cómodo y pasa a ser obligatorio.

### 6.3 Hoja de campo (registro manual)

Hay información que **ningún log captura** y sin la cual los datos no se
interpretan después. La cumplimenta el **asistente desde el móvil**, con
`campo/hoja-de-campo.html`, que funciona **sin conexión**. Aunque en la cima del
Cerro del Muerto sí hay cobertura (§6.2), el procedimiento no depende de ella:
puede fallar, y la hoja tiene que seguir sirviendo.

| Campo | Ejemplo |
|---|---|
| ID de corrida | `20260814-CERRO16-C` |
| Hora UTC inicio / fin | 17:02 / 17:32 |
| Operador / asistente | — |
| Meteorología | despejado, 24 °C, viento flojo |
| Modo de desplazamiento | estático / a pie / vehículo a ~40 km/h |
| Ruta seguida | descripción o traza |
| Obstáculos a la vista | arbolado denso tramo km 3–4 |
| Altura de la sonda sobre el suelo | 1,5 m (apoyada; en mano no, desde la rev. 1.3) |
| Orientación de la antena | vertical |
| Colocación (rev. 1.3, §3.1 del manual) | fuera del vehículo, sujeta / asomada · vista al mástil: sí / no |
| Incidencias | pérdida de fix en túnel 17:31–17:33 |

### 6.4 Dependencia crítica: el device profile del servidor

**La clase LoRaWAN se configura en dos sitios y ambos deben coincidir.** El firmware
determina cómo se comporta el **nodo** (si mantiene o no la ventana RXC abierta); el
device profile de ChirpStack determina cómo se comporta el **servidor** (si encola el
downlink de inmediato o espera a la ventana RX del siguiente uplink). Medir la
latencia de Clase C exige las dos mitades.

Esta es la **única condición del experimento que el dispositivo no puede verificar ni
corregir**, y su modo de fallo es especialmente traicionero:

| | Con el perfil correcto | Con el perfil equivocado (nodo en C, servidor en A) |
|---|---|---|
| Uplinks | llegan | llegan igual |
| PDR | correcto | correcto |
| `fPort` | 16 (CERRO16-C) | 16 (CERRO16-C) — **la corrida se etiqueta como Clase C** |
| Latencia de downlink | < 1 s | segundos, hasta el siguiente uplink |
| Aviso de error | — | **ninguno** |

El resultado se lee como *«la Clase C no aporta ninguna ventaja»*, que es exactamente
la conclusión contraria a la que llevarían los datos bien tomados. **H4 quedaría
refutada por un error de configuración, no por el fenómeno físico.**

Mitigaciones adoptadas:

1. El menú de la sonda muestra, junto a la corrida seleccionada, el perfil que debe
   estar activo (`Perfil: terreno-c`), de modo que el operador lo verifique en el
   único momento en que puede hacerlo: antes de arrancar.
2. El ajuste del perfil es el **paso 1** del procedimiento de cada corrida (§6.2) y
   del manual de campo, por delante de encender la sonda.
3. `servidor/perfil.py` hace el cambio en un comando y **verifica el resultado**, en
   lugar de depender de la navegación por la consola web.

Ninguna de las tres es una comprobación automática. Si al analizar una corrida de
Clase C las latencias salen del orden del intervalo de uplink, la primera hipótesis a
descartar es esta, **no** una limitación de la Clase C.

### 6.5 Seguridad del mecanismo de corte

**En esta campaña no existe actuador físico.** La placa va soldada y no se le
añade hardware, así que ningún mecanismo recibe la orden y el firmware no
conmuta ningún GPIO (`CORTE_HABILITAR_GPIO = 0`). La variable que se mide es la
**latencia del comando de downlink**: el instante de llegada registrado por la
sonda, cruzado con el de envío registrado por el servidor.

El comando de corte se mantiene en el diseño porque es el caso de uso que
justifica la Clase C —una orden de liberación que llega tarde es inútil— y
porque podría montarse hardware más adelante. La distinción entre ambos fPort
sigue vigente:

- **fPort 99, byte mágico `0xA5`** → corte real. Cualquier otro valor se ignora
  y se registra.
- **fPort 98, cualquier byte** → ping de latencia: solo enciende el LED y marca
  tiempo. **No** actúa sobre el mecanismo.

Las ≥ 30 medidas de latencia por corrida se toman **siempre con fPort 98**.
Medir latencia con el comando real implicaría accionar el cortador decenas de
veces por corrida, lo que es inviable y peligroso.

---

## 7. Instrumentación y captura de datos

### 7.1 Tres fuentes, y por qué las tres

| Fuente | Qué registra | Por qué es imprescindible |
|---|---|---|
| **(a) Dispositivo → microSD** | Lo que se **envió** | El servidor solo ve lo que llegó. Sin el registro del emisor **no se puede distinguir "no se envió" de "se perdió"**, y por tanto no se puede calcular PDR |
| **(b) Servidor → SQLite** | Lo que **llegó**, con RSSI/SNR/gateway | Aporta la calidad de enlace, que el nodo no conoce |
| **(c) Log de downlinks (dispositivo)** | Instante UTC de recepción de cada comando | Único punto donde se observa el extremo receptor de la latencia |

Esta redundancia es el núcleo metodológico del experimento: **la métrica
principal (PDR) sólo existe como intersección de (a) y (b)**.

### 7.2 Formato de registro (a) — microSD

CSV, una fila por intento de transmisión:

```
run_id,fcnt,utc,lat,lon,alt,sats,fix,temp_c,batt_mV,batt_mA,dr,sf,airtime_ms,tx_rc
```

`tx_rc` registra también los **intentos fallidos localmente**, que no aparecerán
en el servidor y que deben contarse como enviados o excluirse de forma explícita
y documentada.

### 7.3 Formato de registro (b) — servidor

El dashboard almacena en SQLite, por uplink: `fCnt`, `fPort`, `rssi`, `snr`,
`gateway_id`, `dr`, marca de tiempo, `object` decodificado y `raw_json`.

### 7.4 Clave de unión y etiquetado

- **Clave de unión: `fCnt`.** Contador de trama, único y creciente dentro de la
  sesión LoRaWAN. Permite el `JOIN` entre (a) y (b) y la identificación exacta de
  los paquetes perdidos.
- **Etiquetado de corrida: `fPort` 11–16.** El puerto de aplicación viaja fuera
  del payload y el servidor lo registra en cada uplink, por lo que identifica la
  combinación escenario × clase **a coste cero de tiempo de aire**. Cada paquete
  queda autoetiquetado y el análisis separa las corridas sin intervención manual.

### 7.5 Sincronía temporal

Ambos extremos se refieren a **UTC procedente del GNSS L76K**. Es lo que hace
medible la latencia de downlink: el instante de encolado se registra en el
servidor y el instante de activación del GPIO en el nodo, y ambos comparten
referencia. Sin esta sincronía, la latencia medida incluiría la deriva
desconocida entre dos relojes independientes.

**Requisito:** no iniciar corrida sin fix GNSS válido, ya que la referencia
horaria depende de él.

---

## 8. Plan de análisis

### 8.1 Preparación

1. Cargar CSV de microSD (a) y volcado SQLite (b).
2. `JOIN` por `fCnt` dentro de cada `run_id`.
3. Clasificar cada trama enviada como **entregada** o **perdida**.
4. Calcular distancia nodo–gateway por Haversine para cada trama.
5. Descartar tramas sin fix GNSS válido (documentando cuántas).

### 8.2 Contraste por hipótesis

| Hipótesis | Métrica | Prueba | α |
|---|---|---|---|
| **H1** cobertura entre escenarios | PDR | χ² de independencia (entregado × escenario) | 0,05 |
| **H2** control clase↔cobertura | PDR | χ² por escenario **y** tamaño de efecto; **se espera no rechazar**. Problema solo si χ² significativo **y** Δ > 5 pp | 0,05 |
| **H3** consumo A vs C | Ī (mA) | *t* de Student **pareado** por escenario | 0,05 |
| **H4** latencia de downlink | ms | *U* de Mann-Whitney (no se asume normalidad) | 0,05 |
| **H5** viabilidad 16,35 km | PDR, SNR | Estimación puntual + IC binomial (Wilson) 95 % | — |

Se emplean pruebas no paramétricas para la latencia porque su distribución en
Clase A es aproximadamente uniforme, no normal.

### 8.3 Productos gráficos

1. **PDR por escenario y clase** — barras con IC 95 %.
2. **PDR frente a distancia** — bins de distancia, un trazo por escenario.
3. **RSSI y SNR frente a distancia** — dispersión con mediana móvil.
4. **Curva de descarga de batería** — tensión y corriente frente a tiempo, A y C
   superpuestas; la **pendiente** es el resultado de H3.
5. **Distribución de latencia de downlink** — histograma o violín, A vs C.
6. **Mapa del track** con los puntos coloreados por RSSI y los perdidos marcados.
7. **Airtime acumulado y ciclo de trabajo** por corrida.

### 8.4 Métricas derivadas a reportar

- Autonomía estimada (h) por clase.
- Ciclo de trabajo real (%) por escenario.
- Distancia máxima con PDR ≥ 80 %.
- Diferencia de latencia mediana A − C (ms) y su intervalo de confianza.

---

## 9. Amenazas a la validez

### 9.1 Deriva temporal de la propagación

Las condiciones de propagación varían con la hora, el tráfico y la meteorología.
**Mitigación:** corridas A y C del mismo escenario consecutivas y el mismo día
(§5.3); alternancia del orden entre escenarios.

### 9.2 Variabilidad de la ruta en el escenario móvil

En el escenario 1 el recorrido no será idéntico entre corridas.
**Mitigación:** ruta predefinida y anotada en la hoja de campo; análisis de PDR
**por tramo de distancia**, no agregado, para reducir el efecto de la geometría.

**Colocación de la sonda (revisión 1.3, A-09).** En la Serie 1 la colocación no
estaba fijada: la sonda iba dentro del vehículo, y la carrocería cuesta de 10 a
20 dB. Desde la revisión 1.3 la colocación es una **variable controlada**: antena
vertical, despejada, fuera del vehículo o con la antena asomada, nunca bajo una losa,
e igual en las corridas A y C. Las reglas están en el §3.1 de
[`MANUAL-DE-CAMPO.md`](MANUAL-DE-CAMPO.md), y la hoja de campo registra cómo iba
colocada en cada corrida. Las corridas de la Serie 1 se analizan sabiendo que no
cumplían esta condición.

### 9.3 Caída de tensión de batería (confusor entre H3 y H1)

Este es el confusor más sutil del diseño. A medida que la batería se descarga, la
tensión disponible puede **reducir la potencia real de transmisión**. Si una
corrida se prolonga o parte de menor carga, se degradaría el PDR por una causa
ajena al escenario, y se atribuiría erróneamente a la propagación —confundiendo
la variable de autonomía con la de cobertura.

**Mitigación:** carga inicial idéntica (100 %) en todas las corridas; duración
acotada y equivalente; registro de `batt_mV` en cada trama para poder verificar
*a posteriori* que la tensión no cayó por debajo del umbral de regulación; si lo
hizo, se trunca la corrida en ese punto para el análisis de cobertura.

### 9.4 Verificación de que la Clase C está realmente activa

Un fallo silencioso en `setClass()` produciría dos corridas idénticas y un
resultado espurio de "la Clase C no consume más".
**Mitigación:** H3 con magnitud esperada explícita (5–10 mA). Un resultado
inferior a 3 mA **obliga** a verificar la configuración antes de interpretar
nada. Verificación adicional: la latencia de downlink (H4) debe caer
drásticamente; si no lo hace, la clase no está activa.

### 9.5 Despeje del terreno en el enlace de 16,35 km

> **Revisión 2026-08-29 (cierra A-03 y A-05).** Con las coordenadas y altitudes
> reales medidas en sitio —gateway a **1914 msnm** (no 2000) y cerro a
> **2250 msnm** (no 2400), distancia real **15,266 km** (no 16,35; el nombre
> CERRO16 se conserva)— el perfil de elevación SRTM 30 m confirma **línea de
> vista con el 60 % de la primera zona de Fresnel despejado en todo el
> trayecto**. Punto medio (7,63 km): r1 = 35,4 m, 60 % = 21,2 m, abombamiento
> 3,4 m, línea de vista 2090,5 m sobre terreno de ~1890 m (margen ~178 m). El
> punto más ajustado está a 340 m del gateway, con **+23,1 m** de margen sobre
> el entorno urbano. FSPL a 15,27 km: 115,3 dB ⇒ margen SF10 ≈ **44,2 dB**.
> Perfil completo en `analisis/perfil_elevacion.csv` y entrada 2026-08-29 de la
> bitácora. **La tabla siguiente queda superada**: se calculó con los 2000 m
> estimados del gateway y las coordenadas antiguas; se conserva como registro.

**El SF no es el factor dominante a esa distancia** (§2.2, §4.4). Con 43,6 dB de
margen en SF10, el resultado de H5 depende esencialmente del **despeje de la
primera zona de Fresnel**.

Parámetros calculados para el trayecto gateway ↔ CERRO16 *(superados, ver nota)*:

| Magnitud | Valor |
|---|---|
| Radio de la 1.ª zona de Fresnel en el punto medio (8,2 km) | **36,6 m** |
| Despeje recomendado (60 %) | **22,0 m** |
| Abombamiento terrestre en el punto medio (k = 4/3) | 3,9 m |

De ahí se deriva la **altitud máxima admisible del terreno** en cada punto del
trayecto. Si el perfil real la supera en algún punto, hay obstrucción aunque
exista línea de vista óptica:

| km desde el gateway | Terreno máx. | | km desde el gateway | Terreno máx. |
|---|---|---|---|---|
| 0,5 | 2019 m | | 8,2 *(punto medio)* | **2183 m** |
| 1 | 2027 m | | 10 | 2226 m |
| 2 | 2046 m | | 12 | 2276 m |
| 4 | 2088 m | | 14 | 2329 m |
| 6 | 2132 m | | | |

**Verificación pendiente (A-03 en la bitácora).** ~~Contrastar esta tabla con el
perfil de elevación real entre ambas coordenadas antes de la primera corrida.~~
**Hecha el 2026-08-29** con el perfil SRTM 30 m real: trayecto despejado (ver la
nota de revisión al inicio de esta sección). A-03 y A-05 cerradas en la bitácora.

Para el escenario TERRAZA (2,74 km) el radio de Fresnel en el punto medio es de
15,0 m (60 % = 9,0 m). Con el terreno urbano en torno a 1900 m y la línea de vista
a 1965 m, obstruir requeriría un edificio de unas 18 plantas en el punto medio.

SF10 proporciona el margen que la banda permite; **la geometría del trayecto
decide si ese margen se aprovecha**. Un resultado negativo en H5 debe reportarse
como una limitación de la instalación y el trayecto evaluados, no como una
propiedad del protocolo.

### 9.6 Validez externa

Los resultados son válidos para esta instalación de gateway, esta banda y este
hardware. La extrapolación a otras instalaciones requiere replicar el
procedimiento. En particular, el escenario 3 caracteriza **un** enlace de 16,35 km,
no la clase de todos los enlaces de esa distancia.

### 9.7 Réplica única

Con una sola réplica por celda no se puede separar la variabilidad entre
corridas de la debida al tratamiento. Se declara explícitamente y se propone
como ampliación de la campaña. El control de §2.1 mitiga parcialmente esta
limitación al proporcionar una réplica implícita de la medida de cobertura.

---

## 10. Criterios de éxito

### 10.1 Éxito del experimento (independiente del resultado)

El experimento se considera **exitoso** si, al margen de qué hipótesis se
confirmen:

- [ ] Se completan las **6 corridas** con **300 uplinks** cada una.
- [ ] Se obtienen **≥ 30 medidas de latencia** válidas por corrida.
- [ ] Las tres fuentes de datos se cruzan sin pérdida: toda trama en (a) tiene
      resolución conocida —entregada o perdida— en (b).
- [ ] **H2 no se rechaza** (control superado, §2.1).
- [ ] Todas las corridas disponen de hoja de campo completa.
- [ ] Los datos brutos quedan respaldados y son reproducibles desde cero.
- [ ] La verificación A-03 (perfil de elevación) se completó **antes** de la
      corrida del cerro.

Nótese que **rechazar una hipótesis no es un fracaso**: un PDR bajo a 16,35 km es un
resultado, y documenta el límite real del sistema. El fracaso sería no poder
saber si el dato es fiable.

### 10.2 Criterios técnicos por hipótesis

| Hipótesis | Criterio | Resultado esperado |
|---|---|---|
| H1 | χ², α = 0,05 | Rechazo de H0 (los escenarios difieren) |
| H2 | χ² significativo **y** \|ΔPDR\| > 5 pp | **No** rechazo (control) |
| H3 | ΔĪ ≥ 3 mA, *t* pareado | Rechazo de H0 (C consume más) |
| H4 | mediana(C) ≤ 1 s, Mann-Whitney | Rechazo de H0 (C responde antes) |
| H5 | PDR ≥ **50 %**, SNR ≥ −15 dB | Sin predicción; es una medición de viabilidad |

Umbral de **cobertura útil** en los escenarios 1 y 2: **PDR ≥ 80 %**. En CERRO16
el umbral es del 50 % por las razones expuestas en H5.

**URBANO móvil por debajo del umbral (revisión 1.3, A-09, D-69).** El criterio no
cambia: sigue siendo PDR ≥ 80 %. Lo que se fija es cómo se lee. En URBANO la sonda va
en vehículo, sin línea de vista y alejándose del gateway, y es posible que no alcance
el 80 %. Si no lo alcanza, **se reporta como resultado del experimento**: el escenario
no tiene cobertura útil con este criterio, y el informe dice hasta qué distancia sí la
tiene (§8.3, gráfica 2). No es un fallo de método ni del equipo, y la corrida no se
repite por ese motivo. Esto vale solo si la corrida está completa (300 uplinks, §5.2),
el equipo transmitió sin errores locales y la sonda se colocó según el §3.1 del
manual. Si falla alguna de esas condiciones, la corrida no mide el escenario y se
trata como parcial o inválida.

### 10.3 Entregables

1. Datos brutos: CSV de microSD (6) + volcado SQLite del servidor.
2. Hojas de campo (6).
3. Cuaderno de análisis reproducible (`../analisis/`).
4. Las siete gráficas de §8.3.
5. Informe de resultados con contraste de las cinco hipótesis.
6. Registro de cualquier desviación respecto a este protocolo, en
   [`../BITACORA.md`](../BITACORA.md).

---

## Anexo A — Parámetros de configuración fijados

| Parámetro | Valor |
|---|---|
| Región | US915, sub-banda 2 (canales 8–15 + 65) |
| Versión LoRaWAN | 1.0.x, activación OTAA |
| ADR | Desactivado |
| `rx1_delay` (servidor) | **5 s** — valor del servidor compartido, no se modifica |
| Payload | 11 bytes (+3 opcionales de batería cuando el DR lo permite) |
| fPort de uplink | 11–16 según corrida |
| fPort de corte real | 99, byte `0xA5` |
| fPort de ping de latencia | 98 |
| Clases evaluadas | A y C |
| Intervalo de uplink | **8 s** en los tres escenarios |
| Device | `0011223344550001` (compartido con el ejercicio 09) |
| Device profiles | Dos nuevos (Clase A / Clase C), se conmutan según la corrida |
| Uplinks por corrida | 300 |
| Réplicas | 1 por celda (6 corridas) |
| Selección de corrida | Botón físico, persistida en NVS |
| Mecanismo de corte en campo | Sin hardware; solo se mide latencia de comando |
| Fechas previstas | 14–16 de agosto de 2026 |
| Equipo | 2 personas (operador y asistente) |

## Anexo B — Estructura del payload

```c
typedef struct __attribute__((packed)) {
    int32_t latitude;    // grados × 1e7    (4 bytes)
    int32_t longitude;   // grados × 1e7    (4 bytes)
    int16_t altitude;    // metros          (2 bytes)
    int8_t  temperature; // °C × 2          (1 byte)
} RadiosondaPayload_t;   //                 = 11 bytes
```

En los escenarios 1 y 2 (DR1 y DR3) se añaden 3 bytes opcionales
(`batt_mV` uint16 + `batt_pct` uint8), que **no caben en DR0** por el límite de
11 bytes de US915. El codec del servidor decodifica por longitud.

La consecuencia metodológica es que **en el escenario 3 la telemetría de batería
sólo existe en el registro de microSD**, no en el servidor. El análisis de H3 se
apoya, por tanto, siempre en la fuente (a), que está disponible en las seis
corridas.

---

_Documento interno del proyecto `pruebas_terreno`. No se publica en el
repositorio `radiosonda_PIcaro` ni en su wiki._

---

# Adenda 1 — La autonomía no es medible en las corridas de campo

*Añadido el 2026-07-19, tras implementar el firmware. Afecta a H3.*

Al escribir el driver del PMU se descubrieron dos hechos que invalidan el
planteamiento original de la hipótesis de autonomía:

**1. El AXP2101 no mide corriente de batería.** Solo expone tensión y
porcentaje. El ADC de corriente existía en el AXP192 de placas anteriores, no
en este. La columna `batt_mA` del CSV queda vacía por diseño.

**2. Una corrida de 35–40 min no resuelve la diferencia.** Si la autonomía debe
deducirse de la pendiente de descarga, el orden de magnitud no da:

| Duración | Consumo extra en Clase C | Caída de tensión asociada |
|---|---|---|
| **0,6 h (una corrida)** | 3,6 mAh · 0,12 % | **≈ 1,4 mV** |
| 4 h | 24 mAh · 0,8 % | ≈ 9,6 mV |
| 24 h | 144 mAh · 4,8 % | ≈ 58 mV |

El ruido de la lectura de batería bajo los pulsos de ~120 mA del transmisor es
de **5–20 mV**. En una corrida la señal buscada es un orden de magnitud menor
que el ruido: cualquier valor que se obtuviera sería indistinguible de la
deriva del sensor.

## Corrección del protocolo

**H3 sale de la campaña de campo y pasa a un ensayo de banco independiente.**
Las 6 corridas siguen sirviendo sin cambios para cobertura (H1, H2, H5) y
latencia (H4).

Dos vías, no excluyentes:

- **Medida directa de corriente** con un medidor USB en línea, en banco, con la
  sonda en cada clase durante unos minutos. Responde a la pregunta de forma
  directa y es lo más barato.
- **Ensayo de descarga largo**: ≥ 20 h por clase, estático, hasta una caída de
  tensión definida. Da una curva real, pero cuesta dos días de banco.

Reportar la autonomía a partir de corridas de 35–40 min habría producido una cifra
con apariencia de medida y sin contenido. Es preferible declararlo aquí.

---

# Adenda 2 — Segunda campaña: Clase C (H4) en TERRAZA y CERRO16

*Añadida el 2026-12-19 (D-68, D-69), antes de tomar ningún dato de la segunda
campaña. Es un pre-registro: lo que no esté aquí y se analice después se declara
exploratorio.*

## A2.1 Por qué hace falta

La primera campaña no midió la latencia propia de la Clase C (reporte, §4.3 y §7):

- En la Serie 1 la hora de envío de los pings no se guardaba, y la mitad de las
  sesiones corrió con la clase desajustada entre sonda y servidor.
- Las dos sesiones de Clase C del cerro se quedaron sin uplinks: la sonda no completó
  el join (A-11).
- La latencia que sí hay es la emisión estimada en el servidor, no la recepción en la
  sonda. El reloj de la sonda tenía desfases de minutos en el banco.
- TERRAZA y CERRO16 tienen una sola sesión por clase.

H4 sigue sin contrastarse y la pregunta P3 sigue abierta. Sin ese dato no hay
artículo (D-68).

## A2.2 Alcance y equipo

| Elemento | Valor |
|---|---|
| Sonda | **T-Beam Supreme**, el mismo modelo que la primera campaña (D-69). Es la placa de reemplazo: la original se perdió (I-02). Una sola unidad física para **toda** la segunda campaña |
| Firmware | Binario idéntico en todas las corridas; versión y *commit* anotados en cada jornada |
| Escenarios | **TERRAZA** (DR3/SF7, fPort 13/14) y **CERRO16** (DR0/SF10, fPort 15/16). Intervalo 8 s y 300 uplinks por corrida, sin cambios (§5.1, §5.2) |
| Clases | A y C en cada escenario |
| Fuera de alcance | URBANO (móvil) y VUELO. La autonomía (H3) va en banco (A2.10) |
| Servidor | El mismo ChirpStack. **Su configuración global no se toca** (D-36): si algo no cabe, se ajusta el experimento |

## A2.3 Hipótesis

**Confirmatorias** (ya estaban pre-registradas; no cambian):

| ID | Enunciado | Criterio | Nivel de análisis |
|---|---|---|---|
| **H4** | La latencia del comando es sustancialmente menor en Clase C | mediana(C) ≤ **1 s** **y** mediana(A) ≥ **0,4 × intervalo** (3,2 s con 8 s); *U* de Mann-Whitney unilateral, α = 0,05 | Por escenario, con los pings de todas las jornadas |
| **H2** | El PDR no difiere entre A y C (control) | Problema solo si χ² significativo (α = 0,05) **y** \|ΔPDR\| > 5 pp | Por escenario **y por jornada** |
| **H5** | El enlace al cerro es viable | PDR ≥ 50 % y SNR mediano ≥ −15 dB | Por jornada y agregado, con IC de Wilson 95 % |
| **H3** | La Clase C consume más | ΔĪ ≥ 3 mA, *t* pareado, α = 0,05 | Banco (A2.10) |

**Aviso previo sobre H4.** El umbral de 1 s puede no cumplirse aunque la Clase C
funcione bien. El reporte (§4.3) estima de 0,5 a 1 s de red hasta el gateway, más
250–290 ms de tiempo en el aire por RX2. La única medida externa (SatLink 2026, otra
sonda) da ≈ 1,5 s del encolado al `txack`. Se deja escrito **antes** de medir para
que no se lea después como sorpresa. El criterio no se cambia.

**Secundaria nueva** (se añade aquí, antes de los datos; ver A2.13):

| ID | Enunciado | Criterio |
|---|---|---|
| **H4-R** | La Clase C reduce la latencia, aunque no baje de 1 s | mediana(A) − mediana(C) > 0 con *U* de Mann-Whitney unilateral, α = 0,05, y estimador de Hodges-Lehmann con IC 95 % **por encima de 0**. Además, la mediana de C es menor que la de A **en cada una de las jornadas** del escenario |

H4-R responde a P3 («¿cuánto se reduce?») con una cifra y su intervalo. Si H4 falla
solo por el umbral absoluto y H4-R se cumple, el informe dice exactamente eso.

**Descriptivas** (sin contraste): fracción de pings entregados a la sonda por clase;
descomposición de la latencia en red y aire (A2.4.4); PDR por canal (A-12).

**H1** solo se puede evaluar en parte (dos escenarios de tres). Se reporta como
comparación TERRAZA frente a CERRO16, declarada parcial.

## A2.4 Variables y definición operativa de la latencia

### A2.4.1 Variables

| Tipo | Variable | Niveles o unidad |
|---|---|---|
| Independiente | Clase LoRaWAN **efectiva** | A, C. Es la que tiene congelada ChirpStack y la que corre la sonda; las dos deben coincidir (A2.6) |
| Independiente | Escenario | TERRAZA, CERRO16 |
| Bloque | Jornada | 1, 2, 3 por escenario (A2.5) |
| Dependiente | Latencia del comando *L* | s, con resolución de ms |
| Dependiente | Entrega del comando | recibido / no recibido por la sonda |
| Dependiente | PDR, RSSI, SNR | como en §3.2 |
| Controlada | Colocación de la sonda | §3.1 del manual, igual en A y C |
| Controlada | Cadencia del ping | aleatoria, desfasada del uplink (A2.4.5) |
| Registrada | Gateway que recibe y que emite | `gateway_id` en el uplink y en el `txack` |

**Términos.** En el microservicio, una «sesión» es una corrida. En esta adenda,
**jornada** es una visita a un escenario en un día distinto, con una corrida A y una
corrida C. «Más de una sesión por escenario» (D-68, D-69) se cumple con **tres
jornadas por escenario**.

### A2.4.2 Definición

> ***L* = *t*_rx − *t*_enc**
>
> - ***t*_enc** — instante en que el microservicio termina de encolar el ping en
>   ChirpStack (`POST /api/devices/{devEui}/queue` respondido con éxito), en su reloj
>   de sistema. Es la columna `ts` de la tabla `downlinks` (D-61): hoy se toma
>   justo después de la respuesta.
> - ***t*_rx** — instante en que el firmware de la sonda toma el downlink de la
>   radio (`atender_downlink`), en UTC.

*L* es la latencia de extremo a extremo tal como la ve la aplicación: incluye la
llamada al API, la cola y el planificador de ChirpStack, el camino al gateway, el
tiempo en el aire y la demora de la sonda en detectar el paquete. No se le resta
nada. Se calcula **igual en A y en C**.

El ping es el fPort 98, un byte con la secuencia, no confirmado (D-14, D-61). El par
envío–recepción se une por **(corrida, secuencia)**. La secuencia es 1..255 y se
reinicia en cada sesión; una corrida de 40 min lleva unos 40 pings, así que no da la
vuelta. Como comprobación, *L* debe caer entre 0 y 600 s; si no, el par se marca y no
entra en el análisis.

### A2.4.3 Relojes y sincronía

Los dos instantes se toman en relojes distintos. Los dos se refieren a **UTC**:

| Extremo | Fuente de hora | Requisito | Estado hoy |
|---|---|---|---|
| Sonda | **GPS**: el pulso por segundo (PPS) del L76K marca el inicio exacto de cada segundo; la sentencia RMC dice qué segundo es. *t*_rx = segundo UTC del último PPS + tiempo transcurrido desde ese pulso, medido con el temporizador del ESP32 | Fix válido durante toda la corrida; edad del último PPS < 2 s | **Falta.** El firmware usa solo la hora de la RMC: resolución de 1 s y puede ir hasta ~1 s atrasada. El pin PPS existe en la placa pero no se usa (brecha F1) |
| Microservicio | Reloj del sistema del servidor, sincronizado por NTP | Desfase con UTC ≤ 50 ms, medido y anotado al abrir y al cerrar cada sesión | **Sin verificar.** No se registra el desfase (brecha M4) |

**Presupuesto de incertidumbre objetivo: ≤ 100 ms** en *L*. Sale de sumar el peor
caso de cada término:

| Término | Con las brechas cerradas | Hoy |
|---|---|---|
| Hora de la sonda | despreciable con PPS | hasta ~1 s (segundo entero de la RMC, sin fracción) |
| Detección en la sonda | ≤ paso de sondeo de la Clase C, propuesto ≤ 50 ms (F2) | ≤ 200 ms |
| Reloj del servidor | ≤ 50 ms (M4) | desconocido |
| Duración del `POST` al API | se mide (M1) | desconocida |

**Regla de evaluación.** El umbral absoluto de H4 (1 s) **solo se evalúa si se cumple
el presupuesto de 100 ms**. Si la campaña se hace sin cerrar F1, F2, M1 y M4, la
incertidumbre es del orden de 1 s y solo se evalúa **H4-R** (la diferencia A − C, que
se espera de varios segundos). El informe dirá cuál de los dos casos aplicó.

### A2.4.4 Descomposición (descriptiva)

Si el microservicio captura el `txack` del gateway (brecha M2):

*L* = (*t*_txack − *t*_enc) + (*t*_rx − *t*_txack)

El primer término es red y servidor; el segundo, aire y detección. Ojo: el instante
del `txack` depende del tipo de gateway (el SenseCAP por UDP confirma al recibir la
orden; otros, al emitir; reporte §4.3). La descomposición solo se compara dentro del
mismo gateway.

### A2.4.5 Cadencia de los pings

El ping se encola cada `PING_INTERVAL_S` = 60 s (D-61). Con uplinks cada 8 s, 60 s
deja un resto de 4 s: los pings caen solo en **dos fases** del ciclo de uplink. En
Clase A eso sesga la latencia, porque depende de cuánto falta para el siguiente
uplink (el reporte ya vio el artefacto con 60 s sobre 20 s). En Clase C también
importa si la sonda no escucha durante parte del ciclo (riesgo R-8).

**Requisito:** pings en instantes **aleatorios** respecto al uplink, como ya pedía el
§6.2. Propuesta: intervalo uniforme entre 50 y 70 s (brecha M3). Media de 60 s, ~40
pings por corrida, y la fase recorre todo el ciclo de 8 s. Si M3 no está a tiempo,
respaldo: `PING_INTERVAL_S` = 61 s. Como 61 y 8 no tienen divisores comunes, la fase
recorre los 8 segundos del ciclo. Es determinista, pero no se queda en dos fases.

## A2.5 Diseño de corridas y número de jornadas

**Matriz: 2 escenarios × 2 clases × 3 jornadas = 12 corridas.**

| Escenario | Jornada 1 | Jornada 2 | Jornada 3 |
|---|---|---|---|
| TERRAZA | A → C | C → A | A → C |
| CERRO16 | C → A | A → C | C → A |

- Cada jornada, en un **día distinto**. Las dos corridas de una jornada van
  **consecutivas**, en el mismo punto y con la misma colocación (§5.3, §3.1 del
  manual).
- El orden se alterna entre jornadas y entre escenarios. Así la deriva de la hora del
  día no cae siempre sobre la misma clase.
- Un día puede tener una jornada de TERRAZA y otra de CERRO16. El orden de los dos
  escenarios se anota y se alterna también.
- Cada corrida: 300 uplinks a 8 s, ~40 min (D-23). Cada jornada: ~2 h con el montaje
  y el cambio de clase.

**Por qué tres jornadas.**

1. **La unidad de réplica es la jornada, no el ping.** Los pings de una misma
   corrida comparten canal, clima y colocación: no son independientes. Con una sola
   jornada no se distingue el efecto de la clase de un mal día. La primera campaña
   tuvo una sola sesión por clase en estos escenarios (§9.7, reporte §7).
2. **Dos no bastan.** Si dos jornadas discrepan, no se sabe cuál es la atípica. Con
   tres hay mediana entre días.
3. **Tres es el mínimo para un contraste entre jornadas a α = 0,05.** Si se comparan
   las 3 medianas de A con las 3 de C con una prueba exacta de permutación unilateral,
   el *p* más pequeño posible es 1/20 = 0,05. Con dos jornadas sería 1/6 ≈ 0,17:
   ningún resultado podría ser significativo.
4. **Más de tres no compensa ahora.** Cada jornada del cerro es una subida. Si el
   resultado queda en el límite, una cuarta jornada por escenario es la ampliación
   natural, y se declara como tal.

**Tamaño dentro de cada corrida.** Se mantiene lo pre-registrado:

| Métrica | Por corrida | Por escenario y clase (3 jornadas) | Justificación |
|---|---|---|---|
| Uplinks | 300 | 900 | SE del PDR ≈ 2,3 pp por corrida con PDR ≈ 0,8 (§5.2); H2 sigue resoluble a 5 pp |
| Pings encolados | ≥ 30 (≈ 40 esperados) | ≥ 90 | Con 90 pings recibidos, el IC 95 % de la mediana va de la observación 36 a la 55 en orden: estrecho frente a una diferencia esperada de varios segundos |

**Potencia de H4.** La diferencia esperada es grande: mediana de Clase A ≈ 9,6 s en el
cerro (reporte §4.3) frente a 1–2 s esperados en Clase C. Con 30 pings por grupo, una
*U* de Mann-Whitney detecta con holgura una separación así. **El límite no es la
potencia, sino la validez**: clase efectiva correcta (A2.6) y relojes (A2.4.3).

## A2.6 Control de la clase efectiva

La clase se verifica en **cada corrida**, por cuatro vías independientes:

1. **Gate al abrir (D-60).** `POST /session/start` lee `classEnabled` de ChirpStack. Si
   no coincide, rechaza con 409 y la sesión no se abre. Una corrida que se abre con
   `class_unverified` **no entra** en el análisis de H4.
2. **Re-join (D-62).** Tras un 409, la app ordena el re-join por BLE (`op = 0x03`) y
   reintenta. Respaldo: apagar y encender la sonda (D-41).
3. **En cada uplink.** El campo `deviceClassEnabled` que trae cada uplink debe
   coincidir con la clase de la corrida en el **100 %** de los uplinks. El reporte
   ya reconstruyó así la clase de la primera campaña (`clase_efectiva.csv`).
4. **En cada downlink.** La columna `ventana` del `_dl.csv` de la microSD: en Clase A
   solo `rx1` o `rx2`; en Clase C se esperan `rxc`. Un `rxc` en una corrida A, o una
   corrida C sin ningún `rxc`, invalida la corrida para H4.

**Para reducir re-joins:** antes de encender la sonda, se deja puesto el perfil de la
**primera** corrida de la jornada. El join al encender congela ya la clase correcta.
Así hay un solo cambio de clase por jornada.

## A2.7 Criterios de aceptación

**Corrida válida para H4.** Todas a la vez:

- [ ] Sesión abierta sin 409 ni `class_unverified`, y el 100 % de los uplinks con la
      clase correcta (A2.6, puntos 1 y 3).
- [ ] Ventanas de recepción coherentes con la clase (A2.6, punto 4).
- [ ] ≥ 30 pings encolados con *t*_enc registrado.
- [ ] Hora de la sonda válida durante toda la corrida (fix GPS; con F1, PPS presente).
- [ ] Desfase NTP del servidor anotado al abrir y al cerrar (con M4).
- [ ] 300 uplinks enviados (D-23). Si no, es parcial: se marca y se repite (D-29).
- [ ] Hoja de campo completa, con la colocación (§3.1 del manual) y las horas UTC.

**Corrida válida para cobertura (H2, H5).** Las mismas, salvo las de pings y relojes.

**Jornada válida.** Sus dos corridas son válidas. Si una no lo es, la jornada se
repite completa otro día: una corrida suelta no tiene pareja para H2.

**Campaña completa.** Tres jornadas válidas por escenario. Si no se llega, se
reporta lo que hay y se declara cuántas faltaron.

**Criterios por hipótesis:** los de A2.3. Además, para H4 y H4-R:

- La entrega del comando se reporta aparte (pings recibidos / encolados, con IC de
  Wilson).
- La mediana de *L* se calcula sobre los pings recibidos. Como sensibilidad, también
  sobre todos los encolados, contando los no recibidos como latencia infinita. Esa
  mediana solo existe si se entregó más de la mitad.

## A2.8 Riesgos y mitigaciones

| # | Riesgo | Efecto sobre la medida | Mitigación |
|---|---|---|---|
| R-1 | **A-11 — MIC inválido tras un re-join.** Corregido en firmware (`rearmar_nodo`) y probado en banco, pero el re-join **por BLE desde la app** sigue sin probar | Es lo que dejó sin Clase C al cerro en septiembre | **Requisito previo** en banco con la T-Beam nueva: 10 cambios de clase seguidos por BLE (A→C→A…) sin un solo `Invalid MIC` en ChirpStack. En campo: un solo cambio de clase por jornada (A2.6). Si un re-join falla dos veces: apagar y encender. Si ChirpStack registra `Invalid MIC`: anotar la hora, parar y no gastar batería; la jornada se repite |
| R-2 | **A-12 — pérdidas en 905,3 MHz** | Baja el PDR de forma no homogénea; en Clase A, un uplink perdido retrasa el ping un periodo más | PDR **por canal** en cada corrida. Ruido por canal que reporte el gateway, si lo expone (D-69). Ningún canal se excluye del análisis principal; si un canal cae, se reporta con y sin él |
| R-3 | **A-13 — un solo gateway útil** | Si el SenseCAP cae, no hay datos. Si el GW00 vuelve durante la campaña, cambia la diversidad y el PDR deja de ser comparable | Antes de cada jornada, comprobar que el gateway **recibe paquetes**, no solo que envía latido. Registrar `gateway_id` en cada uplink y en cada `txack`. Reportar el PDR también **solo con el gateway de referencia**, para que sea comparable con la primera campaña |
| R-4 | **D-41 — un join fallido aborta la corrida** | En el cerro, la corrida se pierde | El join va a SF10, el mismo alcance que la corrida. Un join fallido es un dato de cobertura, no de H4: se anota y la jornada se repite. Las corridas abortadas se guardan como corridas distintas (D-39) |
| R-5 | **A-10 — `run_id` de la sonda y `run_label` del servidor distintos** | El cruce por nombre sale mal en silencio | Hasta que se implemente D-69 (A-10): anotar hora UTC de inicio y fin de cada corrida y cruzar por tiempo |
| R-6 | **Relojes** | Sin PPS ni NTP verificado, la incertidumbre es ~1 s | A2.4.3: el umbral de 1 s solo se evalúa si se cumple el presupuesto de 100 ms |
| R-7 | **Fase del ping** | Con 60 s fijos, solo dos fases del ciclo de uplink | A2.4.5: cadencia aleatoria (M3) o 61 s |
| R-8 | **La sonda puede no escuchar en Clase C durante todo el ciclo.** El bucle sondea la Clase C solo en la espera entre uplinks, cada 200 ms. Durante el envío y las ventanas RX1/RX2 (~6,5 s de cada 8 s) no se sabe si RadioLib mantiene la escucha continua. Los datos de la Serie 1 no lo aclaran: sus downlinks quedaron fechados con la hora del uplink en curso, un fallo de fecha que el firmware ya corrigió | Si no escucha, la latencia de C mide el firmware y no la clase | **Verificar en banco** antes de la campaña (brecha F3): pings a fases conocidas del ciclo y ver si llegan dentro del ciclo o al acabarlo. Reportar la fracción de `rxc` frente a `rx1`/`rx2` en las corridas C |
| R-9 | **Otra placa física** | La campaña 1 y la 2 usan unidades distintas del mismo modelo (I-02) | Una sola unidad en toda la campaña 2. Antes de empezar, repetir una medida de banco de la campaña 1 en el mismo punto, con la misma colocación, y comparar RSSI y PDR. La diferencia se reporta, no se corrige |
| R-10 | **Batería** | Dos corridas seguidas no empiezan ambas al 100 % | Carga completa al inicio de cada jornada. Tensión anotada al inicio de cada corrida. Se aplica el §9.3 (truncar si la tensión cae por debajo de la regulación). Como el orden A/C se alterna, el efecto no cae sobre una sola clase |
| R-11 | **Configuración global del servidor** | Cualquier cambio rompe trabajo ajeno (I-01) | No se toca. Si el planificador de ChirpStack añade un retardo fijo a la Clase C, es parte de *L*: se lee su valor sin modificarlo y se documenta |

## A2.9 Procedimiento

### Antes de la campaña (banco, con la T-Beam nueva)

1. Las pruebas de placa del plan de D-69, punto 3. En particular, el re-join por BLE.
2. **Requisito R-1:** 10 cambios de clase seguidos por BLE, sin `Invalid MIC`.
3. **Verificación R-8:** ¿la sonda recibe en Clase C durante el ciclo de uplink?
4. **Relojes:** con las brechas F1 y M4 cerradas, una corrida corta de banco en
   Clase C. Comprobar que *L* sale positiva y estable, y que el presupuesto de
   100 ms se cumple.
5. **Comparabilidad R-9:** una medida en un punto de banco de la campaña 1.
6. Firmware y APK de la campaña congelados. Versión anotada.

### Por jornada

1. Gateway recibiendo paquetes (R-3). Desfase NTP del servidor anotado (M4).
2. Batería de la sonda al 100 %. microSD vacía o con nombres únicos.
3. **Perfil de la primera corrida puesto antes de encender la sonda** (A2.6).
4. Montar la sonda en el punto fijo del escenario, según el §3.1 del manual.
5. Encender. Esperar enlace y **fix GPS**.

### Por corrida

1. Arrancar desde la app. Si sale 409, dejar que la app haga el re-join (D-62).
2. Anotar la hora UTC de inicio y el nombre que muestra la app (R-5).
3. Comprobar en la app que llegan uplinks y, a los pocos minutos, que la sonda
   muestra `DL ping #n`.
4. Dejar correr hasta 300 uplinks. No tocar la sonda.
5. Anotar la hora UTC de fin, el RSSI típico y las incidencias.
6. Cambiar de clase para la segunda corrida: se arranca la otra clase desde la app,
   que hace el re-join. **No mover la sonda.**

### Al volver

1. Copiar todos los CSV de la microSD, también los `_dl.csv` y los intentos
   abortados.
2. Descargar de la app el CSV de uplinks y el `_dl.csv` de cada sesión.
3. Transcribir la hoja de campo.
4. Cruzar y validar la clase (A2.6) antes de mirar ninguna latencia.

## A2.10 Ensayo de autonomía en banco (Adenda 1)

Se hace cuando llegue la T-Beam (D-69). Instrumento: el **medidor de corriente USB**
en línea.

- **Montaje.** Sonda alimentada **solo por USB, sin batería**: si la batería está
  puesta, el medidor suma la corriente de carga. Hay que comprobar primero que la
  placa nueva arranca y transmite sin batería. Si no lo hace, se mide con la batería
  cargada al 100 % y se declara que la lectura puede incluir corriente de carga.
- **Configuración.** La misma corrida en A y en C, en el mismo punto de banco, con
  OLED encendido y pings activos, como en campo. Las sesiones de banco se anotan como
  banco y **quedan fuera** del análisis de cobertura (lección de A-09: las corridas
  «CERRO16» de banco se confundieron con el cerro).
- **Diseño.** 3 bloques pareados de 30 min por clase, alternando el orden (A,C · C,A ·
  A,C). Total: 3 h.
- **Medida.** Ī = carga acumulada (mAh) del medidor ÷ tiempo del bloque. Así los
  pulsos de transmisión quedan promediados. Se anotan el modelo del medidor, su
  resolución y su frecuencia de muestreo.
- **Contraste.** H3 tal como está: ΔĪ ≥ 3 mA en los tres pares, *t* pareado,
  α = 0,05.
- **Qué se reporta.** ΔĪ y ΔP = 5 V × ΔĪ, en la entrada USB. La autonomía con batería
  sale de ahí solo con supuestos (tensión de batería, eficiencia del regulador,
  capacidad útil) que se declaran uno por uno.

## A2.11 Plan de análisis

1. Cruce de envíos y recepciones por (corrida, secuencia), con la comprobación de
   tiempo de A2.4.2.
2. Validación de clase de A2.6. Las corridas que no pasan se listan y se excluyen
   antes de calcular nada.
3. Por escenario y clase: mediana de *L*, RIC, IC 95 % de la mediana; fracción
   entregada con IC de Wilson.
4. H4 y H4-R con los pings de las tres jornadas. Por jornada: medianas de A y C, y la
   prueba exacta de permutación de A2.5.
5. H2 por jornada y por escenario; H5 por jornada y agregado.
6. PDR por canal (A-12) y por gateway (A-13).
7. Figuras: distribución de *L* por clase (violín o ECDF), *L* frente a la fase del
   ping en el ciclo de uplink, y medianas por jornada.

## A2.12 Brechas de instrumentación — tareas propuestas, sin implementar

Lo que falta para medir lo que pide esta adenda. Son **propuestas**: ninguna se
ejecuta sin aprobación expresa del autor para esa tarea concreta.

**Firmware** (`firmware/main/`)

| # | Tarea | Por qué |
|---|---|---|
| F1 | Marcar *t*_rx con el **PPS del GPS** (pin 6) y el temporizador del ESP32. Escribir en el `_dl.csv` la hora con milisegundos, la fuente (`pps` / `rmc` / ninguna) y la edad del último PPS. Lo mismo para la hora de cada uplink | Hoy la hora sale de la RMC: segundo entero y hasta ~1 s de atraso (`gps_l76k.c`, `atender_downlink`) |
| F2 | Bajar el paso de sondeo de la Clase C de 200 ms a ≤ 50 ms, o fechar el paquete con la interrupción de la radio. Registrar el paso usado | Acota la demora de detección |
| F3 | Verificar en banco si la sonda escucha en Clase C durante el envío y las ventanas RX1/RX2. Si no, corregirlo o documentarlo. Añadir al `_dl.csv` si el downlink llegó dentro del ciclo de uplink o en la espera | R-8 |
| F4 | Registrar en la microSD cada intento de join: hora, resultado, código y `rev`. Hoy solo va al log serie | R-1 y R-4 sin depender de un portátil conectado |
| F5 | Fijar el `run_id` desde la app por BLE (A-10, ya decidido en D-69) | R-5 |

**Microservicio** (`microservicio/picaro_campo/`)

| # | Tarea | Por qué |
|---|---|---|
| M1 | Guardar la hora justo antes y justo después del `POST` de encolado, con ms, y el identificador del elemento de cola que devuelve ChirpStack | Hoy solo se guarda la hora de después (`enqueue_ping`); sin la de antes no se conoce la duración de la llamada |
| M2 | Suscribirse al evento `txack` de ChirpStack y guardarlo por ping: hora, gateway y resultado | Descomposición de *L* (A2.4.4). Hoy solo se escucha `event/up`; el `txack` se sacó a mano de los registros del servidor |
| M3 | Cadencia aleatoria del ping (p. ej., uniforme entre 50 y 70 s), con el intervalo usado guardado en cada envío | R-7 |
| M4 | Medir y guardar el desfase NTP del servidor al abrir y al cerrar cada sesión | A2.4.3 |
| M5 | Guardar en una columna propia la clase efectiva de cada uplink (`deviceClassEnabled`, hoy solo en `raw_json`) y el resultado del gate de D-60 en la tabla de sesiones | A2.6 sin tener que reprocesar el JSON crudo |

**App** (`app/`)

| # | Tarea | Por qué |
|---|---|---|
| P1 | Comprobar que la app descarga el `_dl.csv` junto al CSV de la sesión (el contrato v1.3, §15.3, dice que «debería»). Si no, añadirlo | Lado «enviado» del cruce |
| P2 | Registrar en la sesión cada re-join (hora, resultado, intentos) y mostrar en el panel la clase verificada | R-1 y A2.6 |

**Análisis** (`analisis/`)

| # | Tarea | Por qué |
|---|---|---|
| N1 | Script que una el `_dl.csv` del servidor con el de la microSD por (corrida, secuencia) y produzca `downlinks.csv` con clase, *t*_enc, *t*_rx, ventana, *L* y `txack` | `graficas.py` espera `downlinks.csv`, pero ningún script lo genera |
| N2 | Tomar la clase de los metadatos de la sesión, no del final del nombre | `graficas.py` deduce la clase del último trozo del `run_id`: con un intento `-2` lee «2» y descarta la corrida |
| N3 | Validación automática de clase por corrida (A2.6) en el cruce | Hoy se hizo a mano en el reporte |
| N4 | PDR por canal y por gateway | R-2 y R-3 |
| N5 | Estadística de A2.11: Mann-Whitney, Hodges-Lehmann, IC de la mediana, permutación por jornada, sensibilidad con los no entregados | Que el análisis sea reproducible |
| N6 | Plantilla y script del ensayo de autonomía (A2.10) | H3 |

**Prioridad para medir H4 con el umbral de 1 s:** F1, F2, F3, M1, M3, M4 y N1. Sin
ellas solo se puede evaluar H4-R.

## A2.13 Supuestos de esta adenda, pendientes de validar por el autor

1. **Tres jornadas por escenario** (12 corridas), con la justificación de A2.5.
2. **H4-R** como hipótesis secundaria nueva. H4 no cambia.
3. Umbral de 1 s evaluable solo con un presupuesto de incertidumbre **≤ 100 ms**, y
   desfase NTP **≤ 50 ms**.
4. **Requisito R-1:** 10 cambios de clase seguidos por BLE sin `Invalid MIC` antes de
   salir a campo.
5. Cadencia del ping **uniforme entre 50 y 70 s**, o 61 s como respaldo.
6. Una jornada que pierde una de sus dos corridas se **repite completa**.
7. Ensayo de autonomía **sin batería**, 3 bloques pareados de 30 min por clase.
8. Medida de comparabilidad entre placas (R-9) en un punto de banco de la campaña 1.

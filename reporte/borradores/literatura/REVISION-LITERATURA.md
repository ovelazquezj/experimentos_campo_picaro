# Revisión de literatura: latencia de downlinks LoRaWAN, exponente de pérdida en US915 y alcance con línea de vista

*Proyecto PiCARO · Pruebas de terreno · Borrador para D-68 / D-69 · 2026-12-19*

> **Qué es este documento.** Es una revisión de literatura **narrativa/integrativa**, no una revisión sistemática con protocolo registrado, cribado doble ni PRISMA. Se hizo con la skill `academic-research-skills:deep-research` en su modo `lit-review`, como decidió el autor en D-69. La búsqueda está documentada para que se pueda repetir, pero **no pretende ser exhaustiva**. Toda referencia citada aquí está en [`referencias.bib`](referencias.bib) y [`referencias.ris`](referencias.ris), con su DOI o URL verificados. El campo `note` de cada una indica qué se leyó: texto completo, lectura parcial o **solo el resumen**.

---

## 1. Preguntas

| ID | Pregunta |
|---|---|
| P1 | ¿Hay mediciones de campo de la latencia de comandos (downlinks) en LoRaWAN **Clase A** en radiosondas, globos estratosféricos, cargas de gran altitud o nodos móviles a larga distancia? ¿Y de **Clase C**? |
| P2 | ¿Hay mediciones del **exponente de pérdida de trayecto** de LoRa en **US915** (902–928 MHz), en particular en **México o Latinoamérica**, y en enlaces con línea de vista de 10–30 km o de terreno a cerro? |
| P3 | ¿Qué mediciones LoRa de largo alcance con línea de vista (15–30 km y más) existen, y qué dicen sobre la geometría del trayecto frente a la distancia? |
| P4 | Con lo anterior: ¿qué puede ser aporte original de la campaña jul–oct 2026 y de una segunda campaña con Clase C? |

## 2. Método

### 2.1 Fuentes y fechas

Todas las búsquedas se hicieron el **2026-12-19**.

| Fuente | Uso |
|---|---|
| **OpenAlex** (API `api.openalex.org/works`, búsqueda por texto) | Búsqueda principal y metadatos (autores, venue, volumen, páginas, resumen) |
| **Crossref** | Comprobación de títulos y DOI cuando OpenAlex no bastaba |
| **doi.org** (API de *handles*) | Verificación de que **cada DOI resuelve** (38/38 con HTTP 200) |
| Buscador web general (modo extendido) | Descubrir trabajos fuera de los índices: literatura gris, revistas latinoamericanas y actas |
| Páginas de editorial, PubMed Central, HAL y PDF de autor | Lectura del texto completo cuando era accesible |

No se consultaron Scopus, IEEE Xplore ni Web of Science con suscripción. Es una limitación (§7).

### 2.2 Cadenas de búsqueda

En OpenAlex (búsqueda por relevancia; se revisaron los primeros 10–25 resultados de cada cadena):

- P1: `LoRa high altitude balloon` · `LoRaWAN stratospheric balloon` · `LoRa radiosonde` · `LoRa telecommand balloon` · `balloon cut-down command LoRa` · `LoRaWAN The Things Network balloon tracker` · `LoRaWAN downlink latency Class A measurement` · `LoRaWAN Class C latency` · `LoRaWAN downlink round trip time measurement testbed` · `LoRaWAN downlink reliability experimental evaluation gateway` · `LoRaWAN actuator command latency experimental` · `LoRaWAN UAV downlink command control latency experiment` · `LoRaWAN downlink delivery delay measured network server ChirpStack` · `LoRaWAN class C energy latency experimental comparison end device` · `LoRa mobile node vehicle measurement range packet delivery`
- P2: `LoRa path loss 915 MHz measurement Mexico` · `LoRa propagation measurement 915 MHz path loss exponent` · `LoRaWAN coverage measurement Mexico` · `LoRa propagation Brazil 915 MHz path loss model` · `LoRa 915 MHz path loss suburban Brazil measurement` · `LoRaWAN path loss Medellin` · `LoRa propagation Andes measurement` · `LoRaWAN Mexico experimental evaluation` · en español: `LoRa propagacion perdida de trayectoria medicion Mexico` · `LoRaWAN cobertura medicion Colombia Ecuador Peru Chile Argentina`
- P3: `LoRa long range line of sight measurement mountain km` · `LoRa coverage range measurement rural line-of-sight kilometres` · `coverage of LPWANs range evaluation channel attenuation model LoRa` · `LoRa point-to-point path loss measurement campaign censored data` · `LoRa large-scale measurement study known and unknown facts` · `LoRa Doppler mobility coverage measurement 15 km` · `LoRa terrain profile link quality prediction measurement elevation` · `LoRa antenna height Fresnel zone clearance measurement range` · `LoRa ground station long distance elevated site 100 km measurement` · `LoRa mountainous terrain propagation measurement 868 MHz path loss exponent`

En el buscador web (modo extendido), en inglés y en español: globos con LoRaWAN y latencia de comandos; latencia de downlink en Clase C medida en campo; exponente de pérdida a 915 MHz en Latinoamérica; LoRa con línea de vista a 30 km y perfil del trayecto; latencia de downlink en Clase A con nodos móviles; cobertura LoRaWAN a 915 MHz en México, en cerro y con línea de vista.

### 2.3 Criterios

**Inclusión:** (a) trabajos con **mediciones propias** de LoRa o LoRaWAN, de latencia de downlink, de pérdida de trayecto o de alcance; (b) análisis o revisiones que sirven de referencia teórica (latencia Clase A, revisión de modelos de propagación); (c) revisión por pares, o literatura gris si es la única fuente de un dato relevante, y entonces se marca.

**Exclusión:** simulaciones sin medida de campo (salvo la referencia teórica de Clase A); trabajos en 2,4 GHz (SX1280) para P2 y P3; trabajos sin DOI ni URL oficial verificable; informes de curso sin revisión. Un ejemplo de esto último es un informe de clase sobre control por LoRa (no LoRaWAN) de la válvula de un globo, que no reporta mediciones.

**Verificación:** cada referencia pasó por (1) el registro en OpenAlex, (2) la resolución del DOI en doi.org y (3) la lectura del resumen o del texto. Las cifras citadas en este documento salen del texto completo, o del resumen cuando la tabla §6 lo marca como «solo resumen». Si un dato no se pudo confirmar, no se cita.

### 2.4 Volumen

- ~45 cadenas de búsqueda; ~600 registros vistos por título.
- ~60 candidatos revisados por resumen.
- **40 referencias incluidas** (38 con DOI, 1 con registro HAL sin DOI y 1 de literatura gris). De ellas, **7 se leyeron en texto completo o en parte**; el resto, solo en resumen.

---

## 3. Hallazgos por pregunta

### P1 · Latencia de comandos en Clase A y en Clase C

**Respuesta corta: no se encontró ninguna medición publicada de la latencia de downlinks LoRaWAN, ni en Clase A ni en Clase C, en globos, radiosondas o cargas de gran altitud. Tampoco en nodos móviles a más de unos pocos kilómetros.** Las mediciones de latencia de downlink que existen son estáticas, de corto alcance o de laboratorio.

**Globos y radiosondas con LoRa: todo es enlace ascendente.**

- Krueger y Bergmaier (2024, AHAC) volaron cargas con LoRaWAN sobre la red pública Helium y reportan la **recepción de telemetría**, más del 95 % sobre Wyoming según el resumen indexado. No se pudo leer el texto completo, y en lo visto no hay downlinks.
- Gemignani y Marcuccio (2021) midieron el ruido de RF en 868 MHz y 2,4 GHz en la estratosfera, pensando en enlaces de IoT a órbita baja. Abdunabiev et al. (2023) diseñan una red de minirradiosondas LoRa para observar turbulencia en nubes.
- Iizuka et al. (2025) usan globos con altitud controlada como **relés LoRa**, con 481 km de distancia total de comunicación. Iizuka et al. (2026) sueltan nodos LoRa desde un globo y reciben su telemetría hasta 16,6 km de altitud y 76 km en horizontal.
- Techavijit et al. (2024) diseñan picosatélites en globos de superpresión. El récord de 832 km de The Things Network (2020; literatura gris) es un uplink desde un globo a 38 km.
- **Ninguno mide comandos de tierra a globo ni su latencia.**

**Latencia de downlink medida, pero en otros contextos.**

- **Clase C, en campo pero a corta distancia:** Sisinni et al. (2023) miden la latencia de extremo a extremo de SCHC sobre LoRaWAN con el nodo en **Clase C**, con el gateway «muy cerca» del nodo (São Paulo) y backends en tres continentes. El downlink tarda **3,6–3,8 s de media (máximo 6,0 s)**. De eso, ~2,6 s son de la parte LoRaWAN, porque el servidor programa el downlink en RX2 con SF12 (~1,65 s en el aire). Es la cifra de Clase C medida más cercana a lo que interesa aquí. No hay distancia ni movilidad.
- **Lazos de control:** RTPL (Fahmida et al., 2024) propone un protocolo de tiempo real para lazos de control sobre LoRaWAN. La latencia de un lazo, de ~7 s, la vimos solo en un resumen de búsqueda de la versión de congreso y **no se cita como dato verificado**. Tamang et al. (2022) proponen paquetes de control en downlink para reducir la latencia en una fábrica. Perdana et al. (2025) reportan que **más del 95 % de los downlinks se completan en menos de 1,7 s** en invernaderos, entre simulación y pruebas de campo; el resumen no aclara la clase ni la distancia.
- **Clase B:** Amador et al. (2026) miden en banco la sincronización de los *beacons* de Clase B (errores de 1,5–11,5 ms).
- **El servidor de red como cuello de botella:** Fernández Hernández et al. (2026) muestran, con emulador, que The Things Stack programa los downlinks hasta un 23 % por debajo de la capacidad óptima.
- **Teoría y revisiones:** Sørensen et al. (2017) dan modelos analíticos de latencia para Clase A, pero del **uplink** y con el ciclo de trabajo europeo. Cheong et al. (2017) comparan las clases A y C en **consumo**, no en latencia medida. Jebril y Rashid (2022) revisan sistemáticamente las tramas de downlink en LoRaWAN; solo se vieron sus metadatos.

**Nodos móviles a larga distancia.** Petäjäjärvi et al. (2017) miden el uplink LoRa a 30 km sobre el agua y la robustez al Doppler: el rendimiento empeora a partir de ~40 km/h con SF12. No miden downlinks.

**Conclusión P1.** La latencia de Clase A es «conocida» en teoría: el comando espera al siguiente uplink, más el RX1. Lo que **no aparece publicado** es:

1. su distribución empírica en una carga en vuelo o en un enlace largo con pérdidas;
2. una comparación A frente a C **en la misma plataforma, el mismo servidor y el mismo enlace**;
3. una latencia de Clase C medida **en el dispositivo**, de extremo a extremo y a larga distancia.

D-68 ya lo anticipaba, y esta búsqueda lo confirma con más fuentes, aunque **no lo prueba**: la búsqueda no es exhaustiva (§7).

### P2 · Exponente de pérdida en US915, Latinoamérica, línea de vista de 10–30 km

**Respuesta corta: sí hay exponentes medidos en la banda de 915 MHz en Latinoamérica, pero todos son de entornos urbanos, suburbanos, ribereños o con vegetación, y de distancias cortas (≤ ~2–3 km). No se encontró ninguno con línea de vista de 10–30 km ni de terreno a cerro, ni en México ni en el resto de la región.** Lo de México que se encontró es un único trabajo, a decenas de metros sobre un río.

| País | Trabajo | Entorno y distancia | Resultado |
|---|---|---|---|
| **México** (Colima) | Gutiérrez-Gómez et al., 2021 | Enlace punto a punto (P2P) a 915 MHz sobre el río Colima, **20–130 m**, antenas a 0,5–1 m | *n* = 2,8 (σ = 4 dB) y 2,9 (σ = 6 dB). Texto completo, tabla 7 |
| **Brasil** (Belém) | Batalha et al., 2022 | LoRaWAN 915 MHz, uplink **y downlink**, suburbano | Según la tabla 12 de Azevedo y Mendonça (2024), β de **3,1 a 4,7** por ruta, en 80–2800 m |
| **Brasil** (Belém, río Guamá) | Lima et al., 2024 | LoRaWAN 915 MHz, sin línea de vista, ruta de **1,46 km** con 77 % de vegetación | *n*(CI) = 2,69–2,78 según el SF. Texto completo, tabla 5 |
| **Colombia** (Pasto) | Eraso-Misnaza et al., 2021 | LoRa a **905,3 MHz** en bicicletas compartidas, ciudad andina | *n* = 2,4, σ = 7,9 dB |
| **Colombia** (Bogotá) | Suárez-Suárez et al., 2023 | LoRaWAN 915 MHz urbano, gateway a 12 m | Ajuste de modelos (ITU-R P.1546); Okumura es el mejor. No reporta un *n* de log-distancia |
| **Colombia** (Medellín) | González Palacio et al., 2023 | Conjunto de datos LoRaWAN urbano con variables ambientales | Ajustes log-distancia y regresión múltiple |
| **Argentina** (Moreno, Buenos Aires) | Bruno et al., 2026 | LoRaWAN 915 MHz, gateway a **80 m** en una torre | Alcance estable de **19 km**, con transmisiones a más de 25 km (SF9, 22 dBm). **Sin ajuste de exponente**; cobertura asimétrica por la instalación del gateway |

Fuera de Latinoamérica, en 915–923 MHz:

- Boonlom et al. (2026) miden a 923 MHz en Tailandia, en 1,2 km: *n* = 2,31 con línea de vista y 3,22 en bosque. El enlace con línea de vista quedó **31 dB por debajo del espacio libre**.
- Branch (2022) obtiene *n* = 1,25 en una mina, con efecto de guía de onda.
- La revisión de Azevedo y Mendonça (2024) reúne los parámetros log-distancia publicados. Las entradas de 915 MHz son de bosque, campus o suburbano, y **ninguna está etiquetada como línea de vista de largo alcance**. Las de más de 10 km son todas de 868 MHz.

**Conclusión P2.** Un exponente medido en US915 con **línea de vista de 10–30 km, de llano a cerro, en el altiplano mexicano** no aparece en lo buscado. Pero hay que ser críticos con el dato propio:

- el *n* = 1,89 del reporte es un ajuste **descriptivo** que mezcla sitios y geometrías distintos, y el propio reporte lo dice;
- el cerro es **un único enlace a una sola distancia**, y con un punto no se estima un exponente;
- el resultado robusto es el **exceso de pérdida respecto al espacio libre** (~24 dB en el cerro), que es del mismo orden que los ~31 dB de Boonlom et al. (2026) con línea de vista a 1,2 km.

Es un **dato de campo regional nuevo, no un modelo de propagación**. Para que sea aporte haría falta medir varios enlaces con línea de vista a distintas distancias y con el perfil del terreno de cada uno.

### P3 · Largo alcance con línea de vista y geometría del trayecto

**Respuesta corta: hay muchas mediciones a 15–30 km y más, y varias concluyen de forma explícita que el terreno, la altura y el entorno del trayecto pesan más que la distancia. El hallazgo «la geometría pesa más que la distancia» de la campaña confirma literatura existente; no es nuevo.**

**Alcance con línea de vista:**

- Petäjäjärvi et al. (2015) llegan a más de 15 km en tierra y cerca de 30 km sobre el agua a 868 MHz, en Oulu. En la tabla 12 de Azevedo y Mendonça (2024), esos datos dan β ≈ 2,34 en 2–18 km. Petäjäjärvi et al. (2017) reportan más del 60 % de paquetes a 30 km sobre el agua.
- Gaelens et al. (2017) y Van Torre et al. (2018) miden en la Antártida, a 434 y 868 MHz: hasta **30 km con línea de vista**, y concluyen que **«la variación de la elevación del terreno es el factor dominante»** y que a veces obstruye la línea de vista. Es el precedente más directo del hallazgo propio.
- Liando et al. (2019) superan los 10 km con línea de vista y encuentran que, sin ella, los edificios y la vegetación degradan el enlace de forma severa.
- Yousuf et al. (2018) cubren un radio de ~15 km en Calgary con tres gateways en mástiles de ~150 m de altura efectiva.
- Bruno et al. (2026) logran 19–25 km con un gateway a 80 m y observan que **el alcance máximo depende de la instalación del gateway**.
- Rodrigues et al. (2025) alcanzan 16,9 km sobre ríos amazónicos. Iizuka et al. (2026) llegan a 76 km desde un globo y su RSSI sigue el modelo de **dos rayos sobre el mar**.

**Geometría y entorno frente a distancia:**

- Demetri et al. (2019) explican la atenuación con el **tipo de entorno que atraviesa el enlace** (edificios, árboles, campo abierto), clasificado con imágenes de satélite. Con eso, Okumura-Hata predice bien.
- Iova et al. (2017) muestran que la vegetación reduce el alcance de forma drástica y que la antena cambia mucho el resultado.
- Myagmardulam et al. (2021) encuentran, en un bosque con colinas, una correlación entre el RSSI y la apertura del dosel, y difracción cuando el dosel pasa de 23 m.
- Callebaut y Van der Perre (2020) muestran que los terminales bajos sufren más pérdida, con poco más de 4 km con línea de vista en P2P.
- Sanchez-Iborra et al. (2018) comparan escenarios urbano, suburbano y rural con una herramienta de planificación basada en topografía.
- **Matiz en contra:** Rademacher et al. (2021) encuentran que, **en ciudad**, los modelos que usan el terreno (ITM, ITWOM) no mejoran a los empíricos. Alobaidy et al. (2024) reportan que ITM es inadecuado en el trópico. Es decir, el perfil del terreno ayuda sobre todo cuando el obstáculo dominante es el relieve, como en el cerro, no en la ciudad.

**Conclusión P3.** El hallazgo propio es **coherente con lo publicado y está anticipado** por Gaelens et al. (2017), Demetri et al. (2019) y Bruno et al. (2026). Puede contarse como confirmación en otra banda (US915) y otra región, no como aporte.

---

## 4. Huecos en la literatura

1. **Latencia de comandos en cargas en vuelo:** no hay mediciones publicadas de la latencia de downlinks LoRaWAN en globos ni en radiosondas, en ninguna clase.
2. **Clase A frente a Clase C en campo:** no hay una comparación de latencia en la misma plataforma y el mismo enlace, con la latencia medida **en el dispositivo**.
3. **Latencia de Clase A con enlace degradado:** la teoría asume uplinks periódicos. No aparece una caracterización empírica de cómo crece la latencia del comando cuando las pérdidas llegan **en ráfagas**.
4. **US915 en México con línea de vista larga:** no aparece ningún exponente ni exceso de pérdida medido con línea de vista de 10–30 km de terreno a cerro.
5. **Método:** en lo leído es raro el cruce del registro del dispositivo (denominador real) con el del servidor. Muchos estudios estiman el PDR por huecos del contador. No se buscó de forma específica, así que **no se afirma que sea nuevo**.

## 5. Conclusión: ¿qué podría ser aporte original?

Con espíritu crítico, de más a menos defendible:

| Candidato | ¿Publicado ya? | Valoración |
|---|---|---|
| **A. Latencia de comandos Clase A frente a Clase C, medida en el dispositivo, sobre una radiosonda LoRaWAN en enlaces de 2,8–15 km (y en vuelo)** | No se encontró | **El aporte más claro**, pero **depende de la segunda campaña**: hoy no hay latencia de Clase C propia (H4 sin contrastar). Para que valga: hora GNSS de recepción en la sonda, la clase verificada en cada sesión (D-60, D-62), varias sesiones por escenario, y un periodo de ping que no sea múltiplo del de uplink (§4.3 del reporte) |
| **B. Latencia de Clase A con enlace degradado** | No se encontró una caracterización empírica | Valor modesto con los datos actuales: n = 37, una sola sesión, latencia inferida (emisión estimada). **(inferido, por verificar)** En la sesión 64 la mediana observada (46,2 s) parece mayor que la de un modelo de pérdidas independientes con PDR del 47 %, lo que apuntaría a pérdidas en ráfaga. Si se confirma con más sesiones, es el ángulo analítico más interesante: en Clase A, la latencia la gobierna la **estructura temporal de las pérdidas**, no el PDR medio |
| **C. Exceso de pérdida medido en US915 con línea de vista a 15,2 km, en el altiplano mexicano** | Hay datos de 915 MHz en Latinoamérica, pero a corta distancia y sin línea de vista larga | Es un **dato regional nuevo, no un modelo**: un solo enlace y un solo día. Como aporte principal, débil. Como resultado secundario dentro de A, útil |
| D. «La geometría pesa más que la distancia» | **Sí** (Gaelens et al., 2017; Demetri et al., 2019; Bruno et al., 2026, entre otros) | **No es aporte.** Se presenta como confirmación, con las citas |
| E. Fallo operativo por la clase desajustada entre la sonda y el servidor (7 de 14 sesiones anteriores al 29 de agosto) | No se buscó de forma específica | Lección técnica valiosa para otros equipos. Encaja mejor como nota práctica que como contribución científica |

**Recomendación (propuesta, sujeta a la aprobación del autor).** El artículo se sostiene si su pregunta central es **A** (latencia de comandos A frente a C en una radiosonda LoRaWAN), con **B** como análisis y **C** como contexto de propagación. Eso confirma la decisión de D-68 de posponerlo hasta tener los datos de Clase C. Para la segunda campaña conviene:

1. medir la latencia en la sonda, con la hora GNSS de recepción del downlink;
2. variar el periodo de uplink y registrar la secuencia de pérdidas, para B;
3. repetir el cerro en días distintos, para C.

El dato de SatLink 2026 (Clase C, encolado → `txack` ≈ 1,5 s, n = 50) es del lado del servidor y de otra sonda. Sirve como antecedente, no como sustituto.

---

## 6. Tabla de trabajos

Leyenda del alcance de lectura: **TC** = texto completo; **TC-p** = texto completo, lectura parcial; **R** = solo resumen; **M** = solo metadatos.

| Clave | Autor, año | Venue | Banda | Distancia | Qué miden | Cifra clave | Lectura |
|---|---|---|---|---|---|---|---|
| krueger2024 | Krueger y Bergmaier, 2024 | AHAC | US915 (Helium) | Vuelos sobre Wyoming | Telemetría LoRaWAN desde globos (uplink) | > 95 % de telemetría recibida (según el resumen indexado) | M |
| gemignani2021 | Gemignani y Marcuccio, 2021 | *Aerospace* | 868 MHz y 2,4 GHz | Estratosfera | Ruido de RF en las bandas ISM; dinámica de la góndola | Bandas aptas para enlaces de IoT a LEO | R |
| abdunabiev2023 | Abdunabiev et al., 2023 | MetroInd4.0&IoT | LoRa | Nubes | Red de minirradiosondas LoRa | Diseño < 20 g | R |
| iizuka2025 | Iizuka et al., 2025 | IEEE ICC | LoRa | 481 km | Relés LoRa en globos | 481 km de distancia total | R |
| iizuka2026 | Iizuka et al., 2026 | ACM MobiCom (WiP) | LoRa | 76 km horiz.; 16,6 km de altitud | Nodos soltados desde un globo; RSSI | El RSSI sigue el modelo de dos rayos sobre el mar | R |
| techavijit2024 | Techavijit et al., 2024 | *Aerospace* | — | Globos de 20–40 km | Plataforma de picosatélite | Más de 20 vuelos previos | R |
| ttn2020record | The Things Network, 2020 | Web (gris) | EU868 | 832 km | Uplink desde un globo a 38 km | Récord de 832 km | TC |
| sorensen2017 | Sørensen et al., 2017 | *IEEE WCL* | EU868 (análisis) | — | Modelo de latencia del uplink en Clase A | Analítico, sin medida | R |
| cheong2017 | Cheong et al., 2017 | IEEE SCVT | 868 MHz | Banco | Consumo de las clases A y C | Sin latencia | R |
| sisinni2023 | Sisinni et al., 2023 | *Sensors* | EU868, **Clase C** | Gateway «muy cerca» | Latencia de extremo a extremo de SCHC sobre LoRaWAN | Downlink de 3,6–3,8 s de media, máx. 6,0 s (RX2 con SF12) | TC |
| fahmida2024 | Fahmida et al., 2024 | *ACM TECS* | LoRaWAN | Exterior | Protocolo de tiempo real para lazos de control | (cifra de la versión de congreso no verificada) | R |
| tamang2022 | Tamang et al., 2022 | *Sensors* | LoRaWAN | Planta industrial | Paquetes de control en downlink para baja latencia | Validación experimental | R |
| perdana2025 | Perdana et al., 2025 | *IEEE Access* | LoRaWAN | Invernadero | Latencia de actuación (simulación y campo) | > 95 % de los downlinks en < 1,7 s | R |
| amador2026 | Amador et al., 2026 | *Computer Networks* | LoRaWAN, Clase B | Banco | Sincronización y consumo de Clase B | Error de 1,5–11,5 ms | R |
| fernandez2026 | Fernández Hernández et al., 2026 | *Computer Communications* | LoRaWAN | Emulador | Programación de downlinks en TTS | TTS hasta 23 % bajo el óptimo | R |
| jebril2022 | Jebril y Rashid, 2022 | *Comput. Electr. Eng.* | — | — | Revisión sistemática de downlinks | — | M |
| petajajarvi2017 | Petäjäjärvi et al., 2017 | *IJDSN* | 868 MHz | 30 km sobre el agua; móvil | Cobertura, Doppler, escalabilidad | > 60 % de paquetes a 30 km; degradación a ~40 km/h | R |
| gutierrezgomez2021 | Gutiérrez-Gómez et al., 2021 | *Sensors* | **915 MHz, México** | 20–130 m | Pérdida P2P sobre un río | *n* = 2,8–2,9; σ = 4–6 dB | TC |
| batalha2022 | da Silva Batalha et al., 2022 | *IEEE IoT J.* | **915 MHz, Brasil** | 80–2800 m | Pérdida en uplink y downlink, suburbano | β = 3,1–4,7 (vía Azevedo y Mendonça) | R |
| lima2024 | Lima et al., 2024 | *Sensors* | **915 MHz, Brasil** | 1,46 km, sin línea de vista | Modelos CI y FI con vegetación y río | *n* = 2,69–2,78 | TC |
| erasomisnaza2021 | Eraso-Misnaza et al., 2021 | IEEE WF-IoT | **905,3 MHz, Colombia** | Ciudad | Pérdida con nodos en bicicletas | *n* = 2,4; σ = 7,9 dB | R |
| suarez2023 | Suárez-Suárez et al., 2023 | *Int. J. Electron. Telecommun.* | **915 MHz, Colombia** | Urbano | Ajuste de modelos (ITU-R P.1546) | Okumura, el mejor predictor | TC-p |
| gonzalezpalacio2023 | González Palacio et al., 2023 | *Data* | **915 MHz, Colombia** | Urbano | Conjunto de datos de pérdida con variables ambientales | Las variables ambientales mejoran el ajuste | R |
| bruno2026 | Bruno et al., 2026 | *Elektron* | **915 MHz, Argentina** | Hasta 19 km (más de 25 km ocasional) | Cobertura LoRaWAN con gateway a 80 m | El alcance depende de la instalación del gateway | TC-p |
| azevedo2024 | Azevedo y Mendonça, 2024 | *Sensors* | 433/868/915 MHz | Varias | Revisión de modelos; reajuste log-distancia | Tabla 12 de parámetros publicados | TC-p |
| branch2022 | Branch, 2022 | *Sensors* | 915 MHz | Mina | Pérdida en túneles | *n* = 1,25 con línea de vista | R |
| boonlom2026 | Boonlom et al., 2026 | *Sensors* | 923 MHz | 1,2 km | Línea de vista frente a bosque | *n* = 2,31 / 3,22; −31 dB frente al espacio libre | R |
| rodrigues2025 | Rodrigues et al., 2025 | *Sensors* | LoRaWAN, Brasil | 16,9 km | Seguimiento de barcos en el Amazonas | 16,928 km máx. | R |
| petajajarvi2015 | Petäjäjärvi et al., 2015 | ITST | 868 MHz | 15 km en tierra; 30 km sobre el agua | Alcance y modelo de atenuación | β ≈ 2,34 (reajuste de Azevedo y Mendonça) | R |
| gaelens2017 | Gaelens et al., 2017 | *Sensors* | 434 y 868 MHz | Hasta 30 km con línea de vista | Canal de móvil a base en la Antártida | **La elevación del terreno es el factor dominante** | R |
| vantorre2018 | Van Torre et al., 2018 | EuCAP | 434 y 868 MHz | Antártida | SNR y pérdida de paquetes en dos bandas | Relación PER–SNR | R |
| liando2019 | Liando et al., 2019 | *ACM TOSN* | LoRa | > 10 km con línea de vista | Estudio de medición a gran escala | Sin línea de vista, degradación severa | R |
| iova2017 | Iova et al., 2017 | EWSN | 868 MHz | Ciudad y montaña | Vegetación y antenas | La vegetación reduce el alcance drásticamente | R |
| demetri2019 | Demetri et al., 2019 | ACM/IEEE IPSN | 868 MHz | Hasta decenas de km | Calidad de enlace según el entorno (teledetección) | Okumura-Hata con el entorno clasificado | R |
| callebaut2020 | Callebaut y Van der Perre, 2020 | *IEEE IoT J.* | 868 MHz | > 4 km con línea de vista (P2P) | Pérdida con datos censurados | 80 % de PRR a ~200 m en P2P | R |
| yousuf2018 | Yousuf et al., 2018 | IEEE IWQoS | LoRa (Calgary) | Radio de ~15 km | Cobertura y capacidad urbana | 3 gateways en mástiles de ~150 m | TC-p |
| rademacher2021 | Rademacher et al., 2021 | IEEE VTC-Fall | 868 MHz | 200 km² urbanos | 11 modelos de pérdida comparados | ITM/ITWOM sin ventaja en ciudad | R |
| alobaidy2024 | Alobaidy et al., 2024 | *IEEE OJ-COMS* | LoRa, trópico | Rural, suburbano y urbano | Modelos de pérdida con ML | ITM inadecuado en el ecuador | R |
| myagmardulam2021 | Myagmardulam et al., 2021 | *Electronics* | 920 MHz | Bosque con colinas | RSSI frente a la apertura del dosel | Difracción con dosel > 23 m | R |
| sancheziborra2018 | Sanchez-Iborra et al., 2018 | *Sensors* | 868 MHz | Urbano, suburbano y rural | Desempeño LoRaWAN por escenario | Planificación con topografía | R |

## 7. Limitaciones

- **No es una revisión sistemática.** Un solo revisor (agente de IA), sin cribado doble, sin acceso a Scopus, IEEE Xplore ni WoS con suscripción, y con relevancia por defecto de OpenAlex. Puede faltar literatura, en especial actas latinoamericanas no indexadas (SBrT, CONIELECOMP, ROPEC) y tesis.
- **La mayoría de los trabajos se leyó solo en resumen** (columna «Lectura»). Las cifras marcadas R salen del resumen; antes de citarlas en el artículo hay que leer el texto completo.
- La ausencia de hallazgos en P1 y en la parte de línea de vista larga de P2 es **ausencia de evidencia en esta búsqueda, no evidencia de ausencia**. Antes de afirmar «primera medición» en un artículo conviene repetir la búsqueda en IEEE Xplore y Scopus.
- El ángulo B (pérdidas en ráfaga) es una **inferencia** sobre una sola sesión. Está por verificar con los datos.

## 8. Declaración de uso de IA

La búsqueda, el cribado, la extracción de datos y la redacción de este borrador se hicieron con un agente de IA (Claude) y la skill `academic-research-skills:deep-research`. Cada referencia se verificó con su DOI o URL; ninguna se generó sin una fuente consultada. Las valoraciones de §5 son propuestas para que el autor las revise.

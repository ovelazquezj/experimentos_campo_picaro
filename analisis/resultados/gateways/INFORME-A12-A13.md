# A-12 y A-13 · Revisión remota de los gateways

**Fecha:** 2026-12-19 (consultas hechas entre las 02:40 y las 03:40 UTC del 2026-12-20).
**Alcance:** solo lectura. Se usaron `SELECT` sobre la tabla `gateway` de ChirpStack, `HGETALL` sobre
las métricas de Redis, `docker logs` del LNS, los eventos del grabador `picaro-registro` y una escucha
MQTT de 40 min de las tramas de los gateways (sesión limpia, sin persistencia). No se cambió
configuración, contenedores, gateways, DNS ni firewall.

**Gateways:** ITPA-IOT-GW00 (SenseCAP M2, Semtech UDP), ITPA-IOT-GW01 (Kerlink iBTS, `lorafwd` por
UDP, a **81 m** de GW00 en el mismo campus) y el SenseCap del laboratorio (Basics Station, a 26,6 km
de los dos anteriores).

| Fichero | Qué tiene |
|---|---|
| `gateways_estado.csv` | Alta, última conexión, intervalo de estadísticas y región de cada gateway |
| `gateways_mes.csv`, `gateways_dia.csv` | rx/tx por mes (desde jul.) y por día (desde el 19 oct.), con rx por canal |
| `gateways_metricas_largo.csv` | Todas las métricas de Redis (HOUR, DAY, MONTH) en formato largo |
| `a13_gw00_vs_gw01.csv`, `a13_gw00_vs_gw01_canal.csv` | GW00 frente a GW01 con los mismos uplinks propios |
| `a12_cerro_por_canal.csv` | CERRO16-A en el SenseCap del laboratorio, por canal y ventana |
| `escucha_20261220-0259_resumen.csv` | 40 min de todas las tramas, por gateway y canal |

Scripts: `servidor/metricas_gateways.py` (estado y métricas), `servidor/escucha_gateways.py` (escucha
de tramas) y `analisis/gateways_a12_a13.py` (cifras de este informe). Los dos primeros leen el acceso
SSH de `servidor/ids_privados.json` (clave `ssh`) o de variables de entorno, y no escriben nada.

---

## 1. Qué datos existen (y cuáles no)

ChirpStack v4.19 guarda, por gateway, los contadores que recibe en cada estadística (cada 30 s):
`rx_count`, `tx_count`, **`rx_freq_<Hz>`** y `tx_freq_<Hz>`, `rx_dr_<n>` y `tx_status_<estado>`.
Los agrega en Redis con la retención por defecto (no hay sección `[metrics]` en `chirpstack.toml`):

| Agregación | Se conserva | Primer dato disponible hoy |
|---|---|---|
| HOUR | 48 h | 2026-12-18 |
| DAY | ~62 días | **2026-10-19** |
| MONTH | 2 años | jul. 2026 (laboratorio), **ago. 2026** (GW00), oct. 2026 (GW01) |

**No hay métricas de ruido por canal.** Ni Semtech UDP ni Basics Station envían piso de ruido,
ocupación ni RSSI de fondo; ChirpStack no tiene dónde guardarlos. Lo más fino que existe es:

1. el **conteo de paquetes por frecuencia** (arriba);
2. el **RSSI y SNR de cada uplink** recibido (eventos de la aplicación y escucha MQTT de las tramas
   del gateway, que incluye el tráfico ajeno).

**Para septiembre solo queda el agregado mensual.** Los conteos diarios del 20 al 28 de septiembre que
sostuvieron A-13 ya caducaron en Redis, y la copia de métricas del 2 nov. (`_infra`) empieza el 20 oct.

> **Aparte:** el token de la API REST de ChirpStack que apunta `ids_privados.json` devuelve **401**
> (en el log del LNS constan dos borrados de API keys en las últimas 48 h). `servidor/perfil.py` fallará
> hasta que se cree uno nuevo. Por eso las consultas se hicieron por SSH.

---

## 2. A-13 · ITPA-IOT-GW00

### 2.1 Configuración: descartada como causa

| Comprobación | GW00 | GW01 (Kerlink) | Laboratorio |
|---|---|---|---|
| Región en ChirpStack | `us915_1` | `us915_1` | `us915_1` |
| Forwarder | Semtech UDP `:1700` | `lorafwd` (GWMP) `:1700` | Basics Station `:3001` |
| Intervalo de estadísticas | 30 s | 30 s | 30 s |
| Última conexión | 2026-12-20 03:14 UTC (en línea) | en línea | en línea |
| Canales con recepción | **los 8 de SB2 + 904,6 (500 kHz)** | SB2 + 904,6 + algo de SB1 | SB2 + 904,6 |
| Downlinks (`tx_status`) | 1 511 desde ago., **todos OK** salvo 1 `TOO_EARLY` | todos OK | todos OK |

- **El plan de canales es correcto.** GW00 recibe en los 8 canales de la sub-banda 2 y en 904,6 MHz,
  y lo ha hecho desde el primer día: agosto (3 h de alta) 42–46 paquetes en cada canal, septiembre
  90–99, octubre 655–696. Con una sub-banda equivocada no recibiría nada de nuestros nodos.
- **El reparto entre canales es plano (12,5 % ± 1 %)**, que es la firma de nuestros propios nodos
  (RadioLib y LMIC recorren los 8 canales). GW00 **no ha recibido nunca tráfico ajeno apreciable**.
- **La ruta de bajada funciona:** 183 downlinks en septiembre, 760 en octubre. ChirpStack solo elige un
  gateway para bajar si ha oído el uplink, y si lo oyó mejor que los demás.
- No se pudo leer la **versión de firmware** del SenseCAP: Semtech UDP no la informa. Se anota en la
  visita.

### 2.2 «0 paquetes al día» no significa sordo

La comparación del 28 sep. (0 al día en GW00 frente a 7–9 mil en el laboratorio) **no era una buena
referencia**:

- El laboratorio está en la ciudad y casi todo lo que recibe es ajeno: en las últimas 48 h, **59 008 de
  62 935 tramas** fueron JoinRequest de dispositivos que no son nuestros.
- GW00, en Pabellón, solo oye nuestros nodos cuando están cerca. En los **38 días sin downlinks** desde
  el 19 oct. (sin nodos propios activos en el ITPA) recibió una mediana de **8 paquetes al día**
  (máximo 65). Los días con actividad en el ITPA sube a 230–1 705 (el 29 oct., vuelo de SatLink: 1 705).
- Del 20 al 28 de septiembre la campaña estaba en el laboratorio y en el cerro, a 26–34 km: no había
  nodos propios cerca de GW00. **Un GW00 sano habría marcado lo mismo**: casi 0.

### 2.3 GW00 frente al Kerlink, con los mismos uplinks (17 oct. – 2 dic.)

Con los eventos del grabador (5 444 uplinks de nuestras aplicaciones; 4 795 oídos por los dos):

| SNR en el gateway de referencia | GW01 → ¿lo oyó GW00? | GW00 → ¿lo oyó GW01? |
|---|---|---|
| ≥ 5 dB | **97 %** (4 445) | 98 % (4 645) |
| 0 a 5 dB | 96 % (292) | 97 % (134) |
| −5 a 0 dB | 87 % (115) | 89 % (106) |
| −10 a −5 dB | 81 % (70) | 74 % (31) |
| **< −10 dB** | **41 %** (82) | 71 % (7) |

- **Con señal media o fuerte, GW00 y GW01 son equivalentes.** GW00 decodificó hasta **−17,8 dB de SNR
  y −121 dBm**: un receptor sordo o con el cable cortado no hace eso.
- **En el borde (SNR < −10 dB en GW01) GW00 pierde más de la mitad.** Hay un **déficit de unos pocos
  dB** de GW00 frente a GW01 en señales débiles.
- **Con los mismos paquetes, GW00 marca +8 dB de RSSI pero −1,2 dB de SNR** (mediana; igual en los 8
  canales, `a13_gw00_vs_gw01_canal.csv`). Más señal con peor SNR quiere decir que GW00 ve un **piso de
  ruido unos 9 dB más alto**, o que el RSSI de los dos equipos está calibrado distinto. Las dos cosas son
  posibles; la primera explicaría el déficit en el borde.

### 2.4 El tráfico ajeno que oye el Kerlink

GW01 cuenta ~3 900 paquetes al día y GW00 ~8. Pero en las últimas 48 h, de 6 541 tramas de GW01:

| Tipo | Tramas | % |
|---|---|---|
| No son LoRaWAN válido (`join-request payload must be exactly 18 bytes`, `unexpected major`) | 5 507 | 84 % |
| JoinRequest ajenos | 781 | 12 % |
| Datos (propios y ajenos) | 253 | 4 % |

GW00 entregó **39** tramas en ese periodo (37 JoinRequest y 2 de datos). La escucha de 40 min (§2.5) muestra que las tramas ajenas
de GW01 son **SF9 a −118/−120 dBm y SNR −6 a −14 dB**, es decir, junto al límite de demodulación de SF9
(−12,5 dB). Son justo las que un receptor con unos dB menos de margen deja de oír.

### 2.5 Escucha de 40 minutos

Escucha de todas las tramas entregadas al LNS, 2026-12-20 02:59–03:39 UTC (`escucha_20261220-0259_*.csv`):

| Gateway | Tramas | LoRaWAN válido | Cómo llegan |
|---|---|---|---|
| **ITPA-IOT-GW00** | **0** | — | — |
| ITPA-IOT-GW01 | 91 | 4 | 87 tramas SF9 no LoRaWAN, CRC_OK, de 15 a 32 bytes, RSSI −119 dBm y SNR −8,5 dB (medianas), sobre todo en 904,3 y 904,5 MHz. Las 4 válidas: un nodo ajeno SF7 en 905,3 MHz a **−110 dBm y SNR +6 dB** |
| Laboratorio | 1 085 | 1 085 | Casi todas JoinRequest ajenos en SF10, a −126 dBm y SNR −14 dB, repartidos en los 8 canales |

- Lo que más pesa del Kerlink es tráfico **no LoRaWAN** en SF9 (otra red o equipos propietarios), al
  límite. Que GW00 no lo oiga encaja con unos dB menos de margen.
- **Lo que no encaja es el nodo SF7:** llegó 4 veces al Kerlink con SNR +6 dB y ninguna a GW00. Con
  nuestros nodos, GW00 oye el 97 % de lo que llega al Kerlink con SNR ≥ 5 dB. Que falle con esta fuente
  sugiere que **la antena de GW00 está tapada o peor orientada hacia esa dirección** (mástil, edificio,
  menor altura). Son solo 4 tramas: es un indicio para la visita, no una prueba.

### 2.6 El cerro, 27 sep.

El cerro está a **34,3 km** de GW00 y a 15,2 km del laboratorio. Por espacio libre, GW00 debía
recibir ~7 dB menos que el laboratorio (−110,6 dBm, SNR +1,2 dB), es decir, unos −118 dBm con SNR
cercano a −6 dB. Recibió 8 de 275 con **SNR −18 dB**: unos **12 dB peor** de lo esperado. El trayecto
cerro–ITPA no tiene perfil de Fresnel verificado (A-03 solo cubre cerro–laboratorio), así que la
diferencia puede ser obstrucción del trayecto, pero también encaja con el déficit de §2.3.

### 2.7 Conclusión A-13

1. **GW00 no está sordo y su configuración es correcta** (región, sub-banda 2, los 9 canales,
   estadísticas, downlinks). El «0 al día» de septiembre se explica sobre todo porque **no había nodos
   propios cerca** y porque el laboratorio no servía de referencia.
2. **Sí hay un déficit real en señales débiles:** frente al Kerlink a 81 m, GW00 pierde el 59 % de lo
   que llega bajo −10 dB de SNR, tiene ~9 dB más de ruido aparente y no oye el tráfico ajeno SF9 que
   llega al Kerlink en el límite. Eso **apunta a la cadena de RF o al entorno de la antena** (pérdida
   en coaxial o conectores, agua en un conector, antena peor colocada o más baja, o una fuente de ruido
   cercana), **no a la configuración**.
3. **No se puede saber en remoto** si del 20 al 28 de septiembre hubo además una avería que después se
   corrigió: los datos diarios de esas fechas ya no existen. Desde el 17 de octubre GW00 funciona.
4. **Para la campaña:** GW00 sirve como gateway de diversidad para nodos en el ITPA o en Pabellón. Para
   enlaces largos al límite (cerro) no aporta, y la campaña sigue dependiendo del laboratorio.

Propuesta (no ejecutada): pasar A-13 de 🔴 a 🟡 con el título «GW00: déficit de sensibilidad en el
borde», y cerrarla tras la visita.

### 2.8 Lista de comprobación para la visita en sitio

Ordenada de lo que no toca nada a lo que sí. **Antes de desconectar cualquier cosa, apagar el gateway.**
El SenseCAP nunca debe transmitir sin antena.

**A. Antes de subir (desde la red del ITPA)**
1. Entrar a la página web del SenseCAP (sin cambiar nada) y capturar: **LoRa > Channel Plan** (US915,
   sub-banda 2), **LoRa Network** (modo Packet Forward, servidor y puertos), versión de firmware,
   hora del equipo y si tiene GPS.
2. Anotar en el registro del equipo (si la interfaz lo muestra) el conteo de paquetes recibidos con CRC
   bueno y con CRC malo: muchos CRC malos frente a pocos buenos apuntan a ruido o interferencia.
3. Desde el LNS, dejar corriendo `servidor/escucha_gateways.py --minutos 60` durante la visita, para
   ver en tiempo real cómo cambia lo que oyen GW00 y GW01 con cada maniobra.

**B. Inspección visual (gateway encendido, sin tocar)**
4. Antena: modelo, ganancia, banda (debe ser **915 MHz**, no 868), que esté **vertical** y entera,
   sin fisuras ni golpes.
5. Altura y entorno de la antena **comparados con la del Kerlink**: cuál está más alta, qué la tapa en cada dirección (en especial lo que GW01 ve y GW00 no, §2.5), qué tiene cerca
   (mástil metálico, tinacos, otras antenas, transmisores celulares o de radio, fuentes conmutadas,
   cámaras, equipos de aire acondicionado). Fotografiar las dos.
6. Recorrido del coaxial: tipo (RG58, LMR-400…), longitud, dobleces cerrados, aplastamientos, grapas
   que lo pellizquen, cortes en la cubierta.
7. Conectores exteriores: cinta autovulcanizante en buen estado, sin verde de corrosión ni agua.

**C. Pruebas (gateway APAGADO para cada desconexión)**
8. Abrir los conectores N/SMA: buscar agua, óxido, pin central hundido o doblado. Apretar a mano y
   volver a sellar.
9. Si hay protector de rayos (pararrayos coaxial) en línea: revisarlo; es un punto clásico de pérdida.
   Probar sin él solo como diagnóstico.
10. Continuidad del coaxial con multímetro: pin central a pin central y malla a malla con continuidad, y
    **sin continuidad entre pin y malla** (corto). Si hay medidor de ROE/SWR o analizador de antena a
    mano, medir la ROE en 903–905 MHz (debe ser < 1,5).
11. **Prueba de intercambio, la más concluyente:** con un nodo de prueba fijo a unos cientos de metros,
    comparar GW00 y GW01 (RSSI/SNR con la escucha del punto A3) en tres montajes:
    a) como está; b) GW00 con un **coaxial corto de repuesto** directo a la antena; c) GW00 con una
    antena de repuesto o con la antena del Kerlink, si se puede. Si el déficit desaparece en (b), es el
    coaxial o un conector; si desaparece en (c), es la antena.
12. Si el déficit sigue con antena y cable nuevos: **ruido local**. Apagar uno a uno los equipos cercanos
    mientras corre la escucha y ver si el SNR de GW00 sube; considerar subir o alejar la antena.

**D. Al terminar**
13. Volver a sellar todo, comprobar en ChirpStack que GW00 está en línea y recibe, y guardar las
    capturas de la escucha en `analisis/resultados/gateways/`.
14. Si se toca la configuración del SenseCAP para la migración a Basics Station (PLAN-GATEWAYS-TLS.md,
    parte B), hacerlo **después** del diagnóstico de RF, no a la vez, para no mezclar causas.

---

## 3. A-12 · 905,3 MHz en CERRO16-A

### 3.1 Qué se puede analizar

- **Conteos por canal del 27 sep.:** ya no existen (solo el mes de septiembre entero). En el mes, 905,3
  MHz se llevó el 10,1 % de lo que recibió el laboratorio, igual que en octubre (9,5 %).
- **RSSI y SNR de cada uplink del 27 sep. por canal:** sí existen (captura de la jornada). Es la mejor
  medida de ruido por canal que tenemos: si un canal recibe paquetes con RSSI normal pero SNR hundido,
  en ese canal había ruido o interferencia, no desvanecimiento.

### 3.2 El 27 de septiembre, canal por canal (SenseCap del laboratorio)

`a12_cerro_por_canal.csv`. Hasta fCnt 237 (~14:36) está la ventana con pérdidas; después, ninguna.

| Canal (MHz) | Recibidos (≤237 / >237) | SNR mediana (≤237 / >237) | SNR mínima ≤237 | Recibidos con SNR < −8 dB (≤237) |
|---|---|---|---|---|
| 903,9 – 905,1 (los 7) | 204 / 54 | +0,5 a +3,3 / +0,5 a +3,5 | −9,25 | **2 de 204** |
| **905,3** | **9** / 8 | +1,25 / +2,4 | **−19,5** | **3 de 9** |

- De los 9 paquetes que **sí llegaron** por 905,3 MHz en la ventana, 3 lo hicieron con SNR de
  **−12,5, −13,0 y −19,5 dB** y un RSSI normal (−108 a −113 dBm). En los otros siete canales eso pasó
  en 2 de 204. Tras las 14:36, 905,3 MHz vuelve a lo normal (mediana +2,4 dB, mínima +0,75 dB).
- **El ruido estaba en el canal, no en el trayecto:** el RSSI no cambia; lo que se hunde es el SNR. Es
  la firma de un **interferente dentro del canal**, y explica que los paquetes de 371 ms (SF10) se
  perdieran: los que llegaron, llegaron rozando el límite.
- **Es intermitente:** los 5 paquetes del TTGO (SF7, 57 ms) en 905,3 MHz durante la ventana llegaron
  con SNR normal (+1,25 a +2,25 dB). Un paquete corto tiene menos probabilidad de coincidir con una
  ráfaga.
- **No se puede ubicar:** los dos nodos estaban en el cerro y llegaban al mismo gateway. Lo más probable
  es que el interferente estuviera cerca del receptor (el laboratorio), pero los datos no lo distinguen.

### 3.3 Desde entonces

`gateways_dia.csv`, SenseCap del laboratorio, 19 oct. – 19 dic. (62 días):

- La parte de 905,3 MHz en lo que recibe es **9,5 % ± 0,5 %** (coeficiente de variación del 5 %, igual
  que los demás canales). **Ningún día atípico** (el único con |z| > 2 es el 20 dic., incompleto).
- En la escucha de 40 min (§2.5), el laboratorio recibió en 905,3 MHz con la misma mediana de SNR que en
  los demás canales (−13,5 dB frente a −13,0 a −14,25 dB).

**Límite de este dato:** lo que recibe el laboratorio es sobre todo tráfico ajeno, que no reparte
uniforme entre canales. Una interferencia de media hora, como la del 27 sep., quitaría a ese canal
menos del 1 % del día: **los conteos diarios no la verían.** Para eso hacen falta datos por hora o por
trama, en la ventana de la corrida.

### 3.4 Conclusión A-12

1. **Los datos del gateway confirman la interferencia transitoria en 905,3 MHz** entre ~14:05 y 14:36
   del 27 sep.: SNR hundido con RSSI normal, solo en ese canal, solo en esa ventana y solo en una parte
   de los paquetes.
2. **No hay rastro de un problema persistente** en 905,3 MHz: ni en septiembre (mes completo), ni en los
   62 días con datos diarios, ni en la escucha de hoy.
3. **No alcanzan para identificar ni ubicar la fuente.** Ni Semtech UDP ni Basics Station informan ruido
   por canal, y del 27 sep. ya no quedan conteos por hora.

### 3.5 Cómo vigilarlo en la segunda campaña (sin equipo nuevo)

1. **Durante cada corrida**, en el servidor: `python servidor/escucha_gateways.py --minutos <duración>`.
   Guarda RSSI, SNR, SF y CRC de **todas** las tramas de cada gateway, por canal. El tráfico ajeno del
   laboratorio (~1 300 tramas por hora, repartidas en los 8 canales) funciona como **sonda continua**:
   un canal con interferencia muestra el SNR hundido aunque nuestro nodo no transmita en ese momento.
2. **Antes de 48 h después de cada corrida:** `python servidor/metricas_gateways.py`, para guardar los
   conteos por **hora** y por canal (Redis los borra a las 48 h).
3. **Criterio de alarma por corrida**, sobre los uplinks propios y sobre la escucha: marcar un canal si
   su PDR inferido cae por debajo del 80 % mientras los demás están en ≥ 95 %, o si ≥ 2 paquetes llegan
   con un SNR ≥ 10 dB por debajo de la mediana del canal sin que baje el RSSI. Anotar la hora de inicio
   y de fin.
4. **Al comparar A contra C**, mostrar el PDR por canal de las dos corridas (lo pide ya el informe del
   cerro, §3) y excluir del contraste las ventanas marcadas, sin excluirlas del PDR real.
5. **Opcional, requiere aprobación porque cambia el gateway:** algunos concentradores (SX1302 con
   SX1261, o el Kerlink iBTS) permiten un barrido de espectro (*spectral scan*) con el propio equipo.
   Habría que comprobar primero si el SenseCap del laboratorio lo trae. No se ha tocado nada.

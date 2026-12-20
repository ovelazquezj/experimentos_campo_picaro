import 'package:flutter/material.dart';

import '../theme.dart';

/// ⑥ Ayuda: cómo se opera la campaña con el flujo v2, derivado del manual de
/// campo. Es la chuleta que se lee en el cerro, así que va en pasos y sin jerga.
///
/// Flujo v2 (D-48, D-70): la corrida se elige **en la app** y la app la propaga
/// a la sonda, con su nombre. El botón de la sonda es el respaldo.
class AyudaScreen extends StatelessWidget {
  const AyudaScreen({super.key});

  static const _steps = <_Step>[
    _Step(
      '1 · Emparejar (solo la primera vez)',
      'Menú ≡ → Dispositivo (BLE) → Buscar y conectar. En la sonda, pulsación '
          'LARGA desde el menú para abrir la ventana de emparejamiento.\n\n'
          'Al conectar, el móvil te pedirá un código y la sonda lo mostrará en '
          'su pantalla: CODIGO 123456. Son seis dígitos, ceros incluidos.\n\n'
          'Antes de que el móvil lo pida, la sonda NO enseña ningún número. Eso '
          'es normal, no es un fallo.',
    ),
    _Step(
      '2 · Conectar',
      'Una vez emparejada, la sonda se reconecta sola y sin pedir el código. '
          'El indicador de arriba se pone verde y pone «sonda»: mientras esté '
          'gris, el selector de corrida está bloqueado.\n\n'
          'La sonda se puede operar aunque aún no tenga enlace LoRa: el enlace '
          'se ve aparte («uniendo…» / «unida»).',
    ),
    _Step(
      '3 · Elegir la corrida en la app y arrancar',
      'Elige el escenario y la clase y pulsa Arrancar. Esa sola acción:\n'
          '• ajusta el perfil A/C del servidor y abre la sesión de captura;\n'
          '• arranca la misma corrida en la sonda, por Bluetooth;\n'
          '• le pasa a la sonda el nombre de la sesión (p. ej. '
          '20260829-URBANO-A-2). La sonda nombra así su CSV de la microSD, y '
          'las dos mitades de la corrida se llaman igual.\n\n'
          'No hay que elegir nada en la sonda.\n\n'
          'Si cambias de clase (A↔C), puede que la app pida a la sonda un JOIN '
          'nuevo y reintente sola. Espera sin tocar nada.\n\n'
          'Si la sonda aún no tiene enlace, queda «Esperando enlace» y arranca '
          'sola al unir.',
    ),
    _Step(
      '4 · Vigilar los avisos',
      'El bloque SONDA confirma en verde que la corrida está corriendo de '
          'verdad en el equipo, no solo que se envió la orden.\n\n'
          'Si aparece una banda roja, léela: o la sonda corre algo distinto de '
          'la sesión, o la sonda se paró y la sesión sigue abierta sin capturar '
          'nada. Las dos se arreglan antes de seguir tomando datos.\n\n'
          'Si al arrancar sale «la sonda no recibió el nombre», su firmware es '
          'anterior: la corrida vale, pero su CSV puede llamarse distinto. Anota '
          'la hora de inicio y de fin en la hoja de campo.',
    ),
    _Step(
      '5 · Terminar',
      'Al llegar al objetivo la sonda queda en FINALIZADO y la app cierra la '
          'sesión. «Marcar finalizada» da la corrida por buena antes de tiempo: '
          'para la sonda y cierra la sesión.\n\n'
          'Abortar desde la app funciona SIEMPRE, con Bluetooth o sin él, para '
          'que nunca te quedes con una sesión abierta que no puedas cerrar.',
    ),
    _Step(
      '6 · Respaldo: el botón de la sonda',
      'Si te quedas sin móvil, la sonda se opera entera con su botón: corto '
          'cambia de corrida, doble arranca, larga aborta y vuelve al menú. La '
          'corrida en marcha NO depende del Bluetooth: si el móvil se cae o se '
          'apaga, sigue transmitiendo.\n\n'
          'Con el botón, el servidor no abre sesión y la sonda nombra el CSV por '
          'su cuenta: fecha-escenario-clase, y -2, -3… si repites. Anota la hora '
          'de inicio y de fin.',
    ),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Ayuda')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          const Text(
            'Operar una corrida',
            style: TextStyle(
                color: AppColors.gold,
                fontSize: 18,
                fontWeight: FontWeight.bold),
          ),
          const SizedBox(height: 4),
          const Text(
            'La corrida se elige en un solo sitio: aquí. La app la fija a la '
            'vez en el servidor y en la sonda, por Bluetooth, con el mismo '
            'nombre. El botón de la sonda es el respaldo, y es completo.',
            style: TextStyle(color: AppColors.textDim),
          ),
          const SizedBox(height: 16),
          ..._steps.map((s) => _StepCard(step: s)),
          const SizedBox(height: 16),
          const Card(
            child: Padding(
              padding: EdgeInsets.all(14),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text('Regla de oro',
                      style: TextStyle(
                          color: AppColors.gold,
                          fontWeight: FontWeight.bold)),
                  SizedBox(height: 6),
                  Text(
                    'No mezcles los dos caminos en la misma corrida. O la '
                    'arrancas desde la app, o la arrancas con el botón de la '
                    'sonda.\n\n'
                    'Si arrancas con el botón, el servidor no se entera y no '
                    'habrá sesión de captura: tendrás los datos de la microSD '
                    'pero no los del servidor, y sin las dos mitades no se '
                    'puede calcular el PDR.\n\n'
                    'Usa el botón solo si no hay móvil, o para abortar.',
                    style: TextStyle(color: AppColors.text),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _Step {
  final String title;
  final String body;
  const _Step(this.title, this.body);
}

class _StepCard extends StatelessWidget {
  final _Step step;
  const _StepCard({required this.step});

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(step.title,
                style: const TextStyle(
                    color: AppColors.cyan,
                    fontSize: 16,
                    fontWeight: FontWeight.w600)),
            const SizedBox(height: 6),
            Text(step.body, style: const TextStyle(color: AppColors.text)),
          ],
        ),
      ),
    );
  }
}

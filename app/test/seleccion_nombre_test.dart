// Tests de A-10 / D-70: la app fija el run_id de la sonda.
//
// Tras `POST /session/start`, la app manda por BLE el run_label que abrió el
// servidor con el op 0x04 (Addendum C del contrato BLE). Si la sonda no conoce
// el opcode, se degrada al op 0x01 de siempre y se avisa.
//
// Se prueba sin BLE real: bleEscribirSeleccion recibe la escritura por
// inyección, igual que FlujoRejoin.

import 'package:flutter_test/flutter_test.dart';
import 'package:picaro_campo/app_state.dart';
import 'package:picaro_campo/ble/ble_client.dart';

/// Escritura falsa: guarda cada trama y responde con lo que diga [responder].
class _Escritor {
  final BleRespuesta Function(List<int> bytes) responder;
  final List<List<int>> tramas = [];
  final List<bool> largas = [];

  _Escritor(this.responder);

  Future<BleRespuesta> call(List<int> bytes, {bool larga = false}) async {
    tramas.add(bytes);
    largas.add(larga);
    return responder(bytes);
  }
}

const _ok = BleRespuesta(BleCmdResultado.ok, 'Comando aceptado.');

void main() {
  group('bleNombreCorridaValido', () {
    test('acepta los run_label que genera el servidor', () {
      expect(bleNombreCorridaValido('20260829-URBANO-A'), isTrue);
      expect(bleNombreCorridaValido('20260829-URBANO-A-2'), isTrue);
      expect(bleNombreCorridaValido('20260927-CERRO16-C-12'), isTrue);
      expect(bleNombreCorridaValido('00000000-VUELO-A'), isTrue);
      expect(bleNombreCorridaValido('X'), isTrue);
    });

    test('rechaza lo que no puede ser un nombre de fichero seguro', () {
      expect(bleNombreCorridaValido(''), isFalse);
      expect(bleNombreCorridaValido('20260829-urbano-a'), isFalse); // minúsculas
      expect(bleNombreCorridaValido('20260829_URBANO_A'), isFalse); // '_'
      expect(bleNombreCorridaValido('../SECRETO'), isFalse);
      expect(bleNombreCorridaValido('A/B'), isFalse);
      expect(bleNombreCorridaValido('-URBANO'), isFalse);
      expect(bleNombreCorridaValido('URBANO-'), isFalse);
      expect(bleNombreCorridaValido('URBANO A'), isFalse);
      expect(bleNombreCorridaValido('CERRO16-Ñ'), isFalse);
    });

    test('31 caracteres sí, 32 no', () {
      expect(bleNombreCorridaValido('A' * bleNombreCorridaMax), isTrue);
      expect(bleNombreCorridaValido('A' * (bleNombreCorridaMax + 1)), isFalse);
    });
  });

  group('bleTramaSeleccionar', () {
    test('sin nombre es el op 0x01 de 2 B', () {
      expect(bleTramaSeleccionar(3), [0x01, 3]);
    });

    test('con nombre es el op 0x04 seguido del nombre en ASCII', () {
      expect(bleTramaSeleccionar(0, nombre: '2026-A'),
          [0x04, 0, 0x32, 0x30, 0x32, 0x36, 0x2D, 0x41]);
    });

    test('con un nombre no válido cae al op 0x01', () {
      expect(bleTramaSeleccionar(5, nombre: 'mal nombre'), [0x01, 5]);
    });
  });

  group('bleEscribirSeleccion', () {
    test('firmware con D-70: una sola escritura, larga, y nombre fijado',
        () async {
      final w = _Escritor((_) => _ok);
      final r = await bleEscribirSeleccion(w.call, 1,
          nombre: '20260829-URBANO-C-3');

      expect(w.tramas, hasLength(1));
      expect(w.tramas.single.take(2), [0x04, 1]);
      expect(String.fromCharCodes(w.tramas.single.skip(2)),
          '20260829-URBANO-C-3');
      expect(w.largas.single, isTrue);
      expect(r.aceptado, isTrue);
      expect(r.nombreFijado, isTrue);
    });

    test('firmware anterior (ATT 130): repite con el op 0x01', () async {
      final w = _Escritor((b) => b[0] == 0x04
          ? const BleRespuesta(BleCmdResultado.rechazoLongitud, 'longitud',
              codigoAtt: bleAttLongitud)
          : _ok);
      final r = await bleEscribirSeleccion(w.call, 0,
          nombre: '20260829-URBANO-A');

      expect(w.tramas, [
        [0x04, 0, ...'20260829-URBANO-A'.codeUnits],
        [0x01, 0],
      ]);
      expect(w.largas, [true, false]);
      expect(r.aceptado, isTrue);
      expect(r.nombreFijado, isFalse);
    });

    test('opcode desconocido (ATT 131) también se degrada', () async {
      final w = _Escritor((b) => b[0] == 0x04
          ? const BleRespuesta(BleCmdResultado.rechazoParametro, 'parametro',
              codigoAtt: bleAttParametro)
          : _ok);
      final r = await bleEscribirSeleccion(w.call, 2, nombre: '20260829-TERRAZA-A');
      expect(w.tramas.last, [0x01, 2]);
      expect(r.nombreFijado, isFalse);
    });

    test('la pila rechaza la escritura larga (ATT 13): se degrada', () async {
      final w = _Escritor((b) => b[0] == 0x04
          ? const BleRespuesta(BleCmdResultado.fallo, 'longitud de atributo',
              codigoAtt: bleAttLongitudInvalida)
          : _ok);
      final r = await bleEscribirSeleccion(w.call, 4, nombre: '20260927-CERRO16-A');
      expect(w.tramas.last, [0x01, 4]);
      expect(r.aceptado, isTrue);
      expect(r.nombreFijado, isFalse);
    });

    test('un rechazo por estado NO se repite: repetir no cambiaría nada',
        () async {
      final w = _Escritor((_) => const BleRespuesta(
          BleCmdResultado.rechazoEstado, 'corriendo',
          codigoAtt: bleAttEstado));
      final r = await bleEscribirSeleccion(w.call, 1, nombre: '20260829-URBANO-C');
      expect(w.tramas, hasLength(1));
      expect(r.resultado, BleCmdResultado.rechazoEstado);
      expect(r.nombreFijado, isFalse);
    });

    test('un fallo de transporte NO se repite', () async {
      final w = _Escritor(
          (_) => const BleRespuesta(BleCmdResultado.fallo, 'gatt 133', codigoAtt: 133));
      final r = await bleEscribirSeleccion(w.call, 1, nombre: '20260829-URBANO-C');
      expect(w.tramas, hasLength(1));
      expect(r.aceptado, isFalse);
    });

    test('sin nombre, o con uno no válido, va directo al op 0x01', () async {
      final w = _Escritor((_) => _ok);
      final r1 = await bleEscribirSeleccion(w.call, 6);
      final r2 = await bleEscribirSeleccion(w.call, 6, nombre: 'no-vale-');
      expect(w.tramas, [
        [0x01, 6],
        [0x01, 6],
      ]);
      expect(r1.nombreFijado, isFalse);
      expect(r2.nombreFijado, isFalse);
    });
  });

  group('AppState.mensajeNombreCorrida', () {
    test('sin nota si la sonda aceptó el nombre', () {
      expect(
          AppState.mensajeNombreCorrida(
              _ok.conNombreFijado(true), '20260829-URBANO-A'),
          isNull);
    });

    test('avisa si arrancó sin nombre, citando el run_label', () {
      final m = AppState.mensajeNombreCorrida(_ok, '20260829-URBANO-A-2');
      expect(m, isNotNull);
      expect(m, contains('20260829-URBANO-A-2'));
      expect(m, contains('cruzar.py'));
    });

    test('sin nota si la orden ni se aceptó (ya hay otro error que dar)', () {
      const r = BleRespuesta(BleCmdResultado.rechazoEstado, 'corriendo');
      expect(AppState.mensajeNombreCorrida(r, '20260829-URBANO-A'), isNull);
    });
  });
}

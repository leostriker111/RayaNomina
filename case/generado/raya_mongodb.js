// ==========================================================================
// raya_logico · modelo de documentos para MongoDB
// Generado por brModelo (edicion CASE). Ejecutar en mongosh.
// ==========================================================================
//
// Decisiones de la transicion (relacional -> documentos):
//   * CONFLICTO N:M en desglose: une a recibo con concepto. Se incrusta en recibo (el lado con mas relaciones, el que 'es dueno' del dato; el otro es un catalogo) y del otro lado queda solo la referencia.
//   * usuario la usan 2 tablas: se queda como coleccion propia y las demas la referencian (R3).
//   * periodo la usan 2 tablas: se queda como coleccion propia y las demas la referencian (R3).
//   * empleado.id_jefe es recursiva: se guarda como referencia (R4).
//   * empleado la usan 5 tablas: se queda como coleccion propia y las demas la referencian (R3).
//
// Colecciones: usuario, periodo, area, empleado, incidencia, puesto, recibo, descuento, concepto, bitacora

db.createCollection("usuario", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["_id", "correo", "nombre", "hash_contrasena", "rol", "activo", "intentos_fallidos"],
    properties: {
      _id: { bsonType: "int" },
      correo: { bsonType: "string" },
      nombre: { bsonType: "string" },
      hash_contrasena: { bsonType: "string" },
      rol: { bsonType: "string" },
      activo: { bsonType: "bool" },
      intentos_fallidos: { bsonType: "int" },
      bloqueado_hasta: { bsonType: "date" },
      hash_codigo: { bsonType: "string" },
      codigo_vence_en: { bsonType: "date" },
      id_empleado: { bsonType: "int" }
    }
  } }
});
db.usuario.createIndex({ id_empleado: 1 });   // referencia a empleado

db.createCollection("periodo", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["_id", "anio", "numero", "fecha_inicio", "fecha_fin", "fecha_pago", "estado"],
    properties: {
      _id: { bsonType: "int" },
      anio: { bsonType: "int" },
      numero: { bsonType: "int" },
      fecha_inicio: { bsonType: "date" },
      fecha_fin: { bsonType: "date" },
      fecha_pago: { bsonType: "date" },
      estado: { bsonType: "string" },
      autorizado_en: { bsonType: "date" },
      motivo_rechazo: { bsonType: "string" },
      id_usuario: { bsonType: "int" }
    }
  } }
});
db.periodo.createIndex({ id_usuario: 1 });   // referencia a usuario

db.createCollection("area", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["_id", "nombre"],
    properties: {
      _id: { bsonType: "int" },
      nombre: { bsonType: "string" }
    }
  } }
});

db.createCollection("empleado", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["_id", "numero_empleado", "nombre", "apellidos", "rfc", "curp", "nss", "correo", "fecha_ingreso", "salario_diario", "sindicalizado", "forma_pago", "estatus", "id_area", "id_puesto"],
    properties: {
      _id: { bsonType: "int" },
      numero_empleado: { bsonType: "string" },
      nombre: { bsonType: "string" },
      apellidos: { bsonType: "string" },
      rfc: { bsonType: "string" },
      curp: { bsonType: "string" },
      nss: { bsonType: "string" },
      correo: { bsonType: "string" },
      fecha_ingreso: { bsonType: "date" },
      salario_diario: { bsonType: "decimal" },
      sindicalizado: { bsonType: "bool" },
      forma_pago: { bsonType: "string" },
      clabe: { bsonType: "string" },
      estatus: { bsonType: "string" },
      fecha_baja: { bsonType: "date" },
      id_jefe: { bsonType: "int" },
      id_area: { bsonType: "int" },
      id_puesto: { bsonType: "int" }
    }
  } }
});
db.empleado.createIndex({ id_jefe: 1 });   // referencia a empleado
db.empleado.createIndex({ id_area: 1 });   // referencia a area
db.empleado.createIndex({ id_puesto: 1 });   // referencia a puesto

db.createCollection("incidencia", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["_id", "tipo", "cantidad", "estado", "capturada_en", "id_usuario_captura", "id_empleado", "id_periodo"],
    properties: {
      _id: { bsonType: "int" },
      tipo: { bsonType: "string" },
      cantidad: { bsonType: "decimal" },
      estado: { bsonType: "string" },
      comentario: { bsonType: "string" },
      capturada_en: { bsonType: "date" },
      id_usuario_captura: { bsonType: "int" },
      id_usuario_revisa: { bsonType: "int" },
      id_empleado: { bsonType: "int" },
      id_periodo: { bsonType: "int" }
    }
  } }
});
db.incidencia.createIndex({ id_usuario_captura: 1 });   // referencia a usuario
db.incidencia.createIndex({ id_usuario_revisa: 1 });   // referencia a usuario
db.incidencia.createIndex({ id_empleado: 1 });   // referencia a empleado
db.incidencia.createIndex({ id_periodo: 1 });   // referencia a periodo

db.createCollection("puesto", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["_id", "nombre", "salario_minimo", "salario_maximo"],
    properties: {
      _id: { bsonType: "int" },
      nombre: { bsonType: "string" },
      salario_minimo: { bsonType: "decimal" },
      salario_maximo: { bsonType: "decimal" }
    }
  } }
});

db.createCollection("recibo", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["_id", "dias_pagados", "salario_diario", "sbc", "total_percepciones", "total_deducciones", "neto", "id_empleado", "id_periodo"],
    properties: {
      _id: { bsonType: "int" },
      dias_pagados: { bsonType: "decimal" },
      salario_diario: { bsonType: "decimal" },
      sbc: { bsonType: "decimal" },
      total_percepciones: { bsonType: "decimal" },
      total_deducciones: { bsonType: "decimal" },
      neto: { bsonType: "decimal" },
      uuid_timbre: { bsonType: "string" },
      timbrado_en: { bsonType: "date" },
      id_empleado: { bsonType: "int" },
      id_periodo: { bsonType: "int" },
      desglose: { bsonType: "array", items: {
        bsonType: "object",
        required: ["clave_concepto", "importe", "importe_exento", "detalle"],
        properties: {
          clave_concepto: { bsonType: "string" },
          importe: { bsonType: "decimal" },
          importe_exento: { bsonType: "decimal" },
          detalle: { bsonType: "string" },
          id_descuento: { bsonType: "int" }
        }
      } }
    }
  } }
});
db.recibo.createIndex({ id_empleado: 1 });   // referencia a empleado
db.recibo.createIndex({ id_periodo: 1 });   // referencia a periodo

db.createCollection("descuento", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["_id", "tipo", "monto_semanal", "fecha_inicio", "activo", "id_empleado"],
    properties: {
      _id: { bsonType: "int" },
      tipo: { bsonType: "string" },
      monto_semanal: { bsonType: "decimal" },
      monto_total: { bsonType: "decimal" },
      fecha_inicio: { bsonType: "date" },
      activo: { bsonType: "bool" },
      id_empleado: { bsonType: "int" }
    }
  } }
});
db.descuento.createIndex({ id_empleado: 1 });   // referencia a empleado

db.createCollection("concepto", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["_id", "nombre", "tipo", "clave_sat"],
    properties: {
      _id: { bsonType: "string" },
      nombre: { bsonType: "string" },
      tipo: { bsonType: "string" },
      clave_sat: { bsonType: "string" }
    }
  } }
});

db.createCollection("bitacora", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["_id", "tabla", "id_registro", "accion", "usuario_bd", "fecha"],
    properties: {
      _id: { bsonType: "long" },
      tabla: { bsonType: "string" },
      id_registro: { bsonType: "string" },
      accion: { bsonType: "string" },
      antes: { bsonType: "object" },
      despues: { bsonType: "object" },
      id_usuario_app: { bsonType: "int" },
      usuario_bd: { bsonType: "string" },
      fecha: { bsonType: "date" }
    }
  } }
});

// Ejemplo de consulta que en SQL seria un JOIN:
// db.usuario.aggregate([{ $lookup: { from: "empleado", localField: "id_empleado", foreignField: "_id", as: "empleado" } }])

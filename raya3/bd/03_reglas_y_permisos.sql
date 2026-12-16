-- =============================================================================
--  03_reglas_y_permisos.sql · Raya 3.0 · lo que la base hace sola
--
--    R1  bitácora     cada alta, cambio o baja queda anotada con quién la hizo
--    R2  pago         una semana PAGADA ya no se toca (ni se recalcula)
--    R3  permisos     qué puede hacer el usuario de la aplicación (raya_app)
--
--  Por qué en la base y no solo en la aplicación: si alguien entra por pgAdmin,
--  DataGrip o un script, estas reglas se siguen cumpliendo.
--
--      psql -U postgres -d raya3 -f raya3/bd/03_reglas_y_permisos.sql
-- =============================================================================

-- -----------------------------------------------------------------------------
-- R1 · Bitácora
--
-- Una sola función sirve para todas las tablas. Al crear el trigger se le dicen
-- las columnas de la llave (ej. 'id_empleado', o 'id_empleado','fecha','tipo' para
-- la incidencia, que es entidad débil y tiene llave de tres partes).
--
-- La aplicación avisa quién es el usuario con:
--     SELECT set_config('raya.id_usuario', '1', true)     -- true = solo esta transacción
-- y la función lo guarda en bitacora.id_usuario (la liga con seguridad.usuario).
--
-- SECURITY DEFINER: la función corre con los permisos de su dueño (postgres), así
-- escribe en la bitácora aunque la aplicación NO tenga permiso de hacerlo.
-- -----------------------------------------------------------------------------
CREATE FUNCTION seguridad.anotar_en_bitacora() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, seguridad AS $$
DECLARE
    fila_antes   JSONB := NULL;
    fila_despues JSONB := NULL;
    fila         JSONB;
    llave        TEXT := '';
    i            INTEGER;
BEGIN
    IF TG_OP IN ('UPDATE', 'DELETE') THEN
        fila_antes := to_jsonb(OLD) - 'hash_contrasena';       -- el hash nunca se copia
    END IF;
    IF TG_OP IN ('INSERT', 'UPDATE') THEN
        fila_despues := to_jsonb(NEW) - 'hash_contrasena';
    END IF;
    IF TG_OP = 'UPDATE' AND fila_antes = fila_despues THEN
        RETURN NEW;                                            -- no cambió nada que importe
    END IF;

    -- La llave como texto: "7" o, si es compuesta, "7|2026-12-02|FALTA"
    fila := coalesce(fila_despues, fila_antes);
    FOR i IN 0 .. TG_NARGS - 1 LOOP
        IF i > 0 THEN
            llave := llave || '|';
        END IF;
        llave := llave || (fila ->> TG_ARGV[i]);
    END LOOP;

    INSERT INTO seguridad.bitacora (id_usuario, tabla, llave, accion, antes, despues)
    VALUES (nullif(current_setting('raya.id_usuario', true), '')::INTEGER,
            TG_TABLE_NAME, llave,
            CASE TG_OP WHEN 'INSERT' THEN 'ALTA' WHEN 'UPDATE' THEN 'CAMBIO' ELSE 'BAJA' END,
            fila_antes, fila_despues);
    RETURN coalesce(NEW, OLD);
END $$;

CREATE TRIGGER tg_bitacora AFTER INSERT OR UPDATE OR DELETE ON area
    FOR EACH ROW EXECUTE FUNCTION seguridad.anotar_en_bitacora('id_area');
CREATE TRIGGER tg_bitacora AFTER INSERT OR UPDATE OR DELETE ON puesto
    FOR EACH ROW EXECUTE FUNCTION seguridad.anotar_en_bitacora('id_puesto');
CREATE TRIGGER tg_bitacora AFTER INSERT OR UPDATE OR DELETE ON prestacion
    FOR EACH ROW EXECUTE FUNCTION seguridad.anotar_en_bitacora('id_prestacion');
CREATE TRIGGER tg_bitacora AFTER INSERT OR UPDATE OR DELETE ON puesto_prestacion
    FOR EACH ROW EXECUTE FUNCTION seguridad.anotar_en_bitacora('id_puesto', 'id_prestacion');
CREATE TRIGGER tg_bitacora AFTER INSERT OR UPDATE OR DELETE ON empleado
    FOR EACH ROW EXECUTE FUNCTION seguridad.anotar_en_bitacora('id_empleado');
CREATE TRIGGER tg_bitacora AFTER INSERT OR UPDATE OR DELETE ON ocupacion
    FOR EACH ROW EXECUTE FUNCTION seguridad.anotar_en_bitacora('id_empleado', 'fecha_inicio');
CREATE TRIGGER tg_bitacora AFTER INSERT OR UPDATE OR DELETE ON incidencia
    FOR EACH ROW EXECUTE FUNCTION seguridad.anotar_en_bitacora('id_empleado', 'fecha', 'tipo');
CREATE TRIGGER tg_bitacora AFTER INSERT OR UPDATE OR DELETE ON descuento
    FOR EACH ROW EXECUTE FUNCTION seguridad.anotar_en_bitacora('id_descuento');
CREATE TRIGGER tg_bitacora AFTER INSERT OR UPDATE OR DELETE ON periodo
    FOR EACH ROW EXECUTE FUNCTION seguridad.anotar_en_bitacora('id_periodo');
CREATE TRIGGER tg_bitacora AFTER INSERT OR UPDATE OR DELETE ON seguridad.usuario
    FOR EACH ROW EXECUTE FUNCTION seguridad.anotar_en_bitacora('id_usuario');
-- pago y detalle_pago no se anotan uno por uno: son cientos por semana y salen
-- todos del cálculo; lo que sí se anota es el periodo que los generó.

-- -----------------------------------------------------------------------------
-- R2 · Una semana PAGADA ya no se toca
--
-- Si el dinero ya salió, cambiar el pago en la base sería mentir en la evidencia.
-- Este trigger rechaza cualquier alta, cambio o baja en pago o detalle_pago cuando
-- su semana ya está PAGADA, y no deja que una semana PAGADA regrese a CALCULADO.
-- -----------------------------------------------------------------------------
CREATE FUNCTION proteger_semana_pagada() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    estado_semana VARCHAR(10);
BEGIN
    IF TG_TABLE_NAME = 'periodo' THEN
        IF OLD.estado = 'PAGADO' THEN
            RAISE EXCEPTION 'La semana % de % ya está PAGADA: no se puede cambiar', OLD.numero, OLD.anio;
        END IF;
        RETURN NEW;
    END IF;

    IF TG_TABLE_NAME = 'pago' THEN
        SELECT estado INTO estado_semana FROM periodo
         WHERE id_periodo = coalesce(NEW.id_periodo, OLD.id_periodo);
    ELSE   -- detalle_pago: la semana se busca a través de su pago
        SELECT p.estado INTO estado_semana FROM periodo p JOIN pago g ON g.id_periodo = p.id_periodo
         WHERE g.id_pago = coalesce(NEW.id_pago, OLD.id_pago);
    END IF;
    IF estado_semana = 'PAGADO' THEN
        RAISE EXCEPTION 'Esa semana ya está PAGADA: sus pagos no se pueden cambiar';
    END IF;
    RETURN coalesce(NEW, OLD);
END $$;

CREATE TRIGGER tg_semana_pagada BEFORE UPDATE OR DELETE ON periodo
    FOR EACH ROW EXECUTE FUNCTION proteger_semana_pagada();
CREATE TRIGGER tg_semana_pagada BEFORE INSERT OR UPDATE OR DELETE ON pago
    FOR EACH ROW EXECUTE FUNCTION proteger_semana_pagada();
CREATE TRIGGER tg_semana_pagada BEFORE INSERT OR UPDATE OR DELETE ON detalle_pago
    FOR EACH ROW EXECUTE FUNCTION proteger_semana_pagada();

-- -----------------------------------------------------------------------------
-- R3 · Permisos del usuario de la aplicación (raya_app)
--
-- Lee todo, escribe lo que la app captura y borra SOLO lo que se puede rehacer:
-- incidencias mal capturadas, el puesto-prestación, y los pagos de una semana que
-- se va a recalcular. Empleados, puestos y áreas nunca se borran (baja lógica).
-- La bitácora solo se puede leer.
-- -----------------------------------------------------------------------------
GRANT CONNECT ON DATABASE raya3 TO raya_app;
GRANT USAGE ON SCHEMA public, seguridad TO raya_app;

GRANT SELECT ON ALL TABLES IN SCHEMA public TO raya_app;
GRANT INSERT, UPDATE ON area, puesto, prestacion, empleado, ocupacion, incidencia,
                        descuento, periodo, pago, detalle_pago TO raya_app;
GRANT INSERT, DELETE ON puesto_prestacion TO raya_app;
GRANT DELETE ON incidencia, pago, detalle_pago TO raya_app;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA public TO raya_app;

GRANT SELECT ON ALL TABLES IN SCHEMA seguridad TO raya_app;
REVOKE SELECT ON seguridad.usuario FROM raya_app;
GRANT SELECT (id_usuario, correo, nombre, activo, id_rol, id_empleado) ON seguridad.usuario TO raya_app;   -- todo menos el hash

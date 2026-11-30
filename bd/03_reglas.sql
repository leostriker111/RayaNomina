-- =============================================================================
--  03_reglas.sql · Raya 2.0 · reglas que viven EN LA BASE (triggers)
--
--  Por qué aquí y no solo en la aplicación: estas reglas protegen dinero y evidencia
--  legal. Si alguien entra por pgAdmin, DataGrip o un script, la base las sigue
--  cumpliendo. La aplicación también las revisa, pero solo para dar mensajes amables.
--
--    R1  bitacora            quién cambió qué (empleado, usuario, descuento, periodo, incidencia)
--    R2  periodo             el estado solo avanza por el camino permitido
--    R3  recibo / desglose   una semana autorizada ya no se toca
--    R4  incidencia          solo en semanas abiertas, y no más de 7 días de ausencia
--
--      psql -U postgres -d raya -f bd/03_reglas.sql
-- =============================================================================

-- -----------------------------------------------------------------------------
-- R1 · Bitácora
-- SECURITY DEFINER: la función corre con los permisos de su dueño (postgres), así
-- puede escribir en la bitácora aunque el usuario de la app NO tenga ese permiso.
-- Resultado: la aplicación no puede borrar ni falsear la bitácora.
-- La app avisa quién es el usuario con:  SELECT set_config('raya.id_usuario', '7', true)
-- (true = solo dura la transacción). Los hashes de contraseña NUNCA se copian.
-- -----------------------------------------------------------------------------
CREATE FUNCTION registrar_en_bitacora() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path = public AS $$
DECLARE
    fila_antes   JSONB := NULL;
    fila_despues JSONB := NULL;
BEGIN
    IF TG_OP IN ('UPDATE', 'DELETE') THEN
        fila_antes := to_jsonb(OLD) - 'hash_contrasena' - 'hash_codigo';
    END IF;
    IF TG_OP IN ('INSERT', 'UPDATE') THEN
        fila_despues := to_jsonb(NEW) - 'hash_contrasena' - 'hash_codigo';
    END IF;
    IF TG_OP = 'UPDATE' AND fila_antes = fila_despues THEN
        RETURN NEW;                       -- solo cambió un hash o nada: no se anota
    END IF;

    INSERT INTO bitacora (tabla, id_registro, accion, antes, despues, id_usuario_app)
    VALUES (TG_TABLE_NAME,
            coalesce(fila_despues, fila_antes) ->> TG_ARGV[0],     -- TG_ARGV[0] = nombre de la llave
            CASE TG_OP WHEN 'INSERT' THEN 'ALTA' WHEN 'UPDATE' THEN 'CAMBIO' ELSE 'BAJA' END,
            fila_antes, fila_despues,
            nullif(current_setting('raya.id_usuario', true), '')::INTEGER);
    RETURN coalesce(NEW, OLD);
END $$;

CREATE TRIGGER tg_bitacora_empleado  AFTER INSERT OR UPDATE OR DELETE ON empleado
    FOR EACH ROW EXECUTE FUNCTION registrar_en_bitacora('id_empleado');
CREATE TRIGGER tg_bitacora_usuario   AFTER INSERT OR UPDATE OR DELETE ON usuario
    FOR EACH ROW EXECUTE FUNCTION registrar_en_bitacora('id_usuario');
CREATE TRIGGER tg_bitacora_descuento AFTER INSERT OR UPDATE OR DELETE ON descuento
    FOR EACH ROW EXECUTE FUNCTION registrar_en_bitacora('id_descuento');
CREATE TRIGGER tg_bitacora_periodo   AFTER INSERT OR UPDATE OR DELETE ON periodo
    FOR EACH ROW EXECUTE FUNCTION registrar_en_bitacora('id_periodo');
CREATE TRIGGER tg_bitacora_incidencia AFTER INSERT OR UPDATE OR DELETE ON incidencia
    FOR EACH ROW EXECUTE FUNCTION registrar_en_bitacora('id_incidencia');

-- -----------------------------------------------------------------------------
-- R2 · El camino del periodo (diagrama de estados)
--
--      ABIERTO ──calcular──► CALCULADO ──autorizar──► AUTORIZADO ──pagar──► PAGADO
--         ▲                     │
--         └──rechazar/reabrir───┘
--
-- Además, antes de AUTORIZAR revisa que cada recibo cuadre con sus renglones, y antes
-- de PAGAR que todos estén timbrados. Ni el superusuario puede saltarse un paso.
-- -----------------------------------------------------------------------------
CREATE FUNCTION validar_transicion_periodo() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    descuadrados INTEGER;
BEGIN
    IF NEW.estado = OLD.estado THEN
        RETURN NEW;                                     -- recalcular deja el mismo estado
    END IF;
    IF (OLD.estado, NEW.estado) NOT IN (('ABIERTO', 'CALCULADO'), ('CALCULADO', 'ABIERTO'),
                                        ('CALCULADO', 'AUTORIZADO'), ('AUTORIZADO', 'PAGADO')) THEN
        RAISE EXCEPTION 'Una semana no puede pasar de % a %', OLD.estado, NEW.estado
            USING ERRCODE = 'check_violation';
    END IF;

    IF NEW.estado = 'AUTORIZADO' THEN
        IF NOT EXISTS (SELECT 1 FROM recibo WHERE id_periodo = NEW.id_periodo) THEN
            RAISE EXCEPTION 'La semana % no tiene recibos: calcule antes de autorizar', NEW.numero;
        END IF;
        -- Cada recibo debe valer exactamente la suma de sus renglones
        SELECT count(*) INTO descuadrados
        FROM recibo r
        CROSS JOIN LATERAL (
            SELECT coalesce(sum(d.importe) FILTER (WHERE c.tipo = 'PERCEPCION'), 0) AS percepciones,
                   coalesce(sum(d.importe) FILTER (WHERE c.tipo = 'DEDUCCION'), 0)  AS deducciones
            FROM desglose d JOIN concepto c ON c.clave = d.clave_concepto
            WHERE d.id_recibo = r.id_recibo) suma
        WHERE r.id_periodo = NEW.id_periodo
          AND (r.total_percepciones <> suma.percepciones OR r.total_deducciones <> suma.deducciones);
        IF descuadrados > 0 THEN
            RAISE EXCEPTION '% recibo(s) de la semana % no cuadran con sus renglones', descuadrados, NEW.numero;
        END IF;
    END IF;

    IF NEW.estado = 'PAGADO' AND EXISTS (SELECT 1 FROM recibo
                                         WHERE id_periodo = NEW.id_periodo AND uuid_timbre IS NULL) THEN
        RAISE EXCEPTION 'Hay recibos sin timbrar en la semana %', NEW.numero;
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER tg_periodo_transicion BEFORE UPDATE OF estado ON periodo
    FOR EACH ROW EXECUTE FUNCTION validar_transicion_periodo();

-- -----------------------------------------------------------------------------
-- R3 · Una semana autorizada ya no se toca
-- Se permite UNA sola excepción: poner el timbre (uuid_timbre, timbrado_en) a un
-- recibo de una semana AUTORIZADA, que es justo lo que hace "pagar".
-- -----------------------------------------------------------------------------
CREATE FUNCTION proteger_recibo() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    estado_semana VARCHAR(10);
BEGIN
    SELECT estado INTO estado_semana FROM periodo
    WHERE id_periodo = coalesce(NEW.id_periodo, OLD.id_periodo);

    IF estado_semana IN ('ABIERTO', 'CALCULADO') THEN
        RETURN coalesce(NEW, OLD);
    END IF;
    IF TG_OP = 'UPDATE' AND estado_semana = 'AUTORIZADO'
       AND (NEW.id_periodo, NEW.id_empleado, NEW.dias_pagados, NEW.salario_diario, NEW.sbc,
            NEW.total_percepciones, NEW.total_deducciones, NEW.neto)
           IS NOT DISTINCT FROM
           (OLD.id_periodo, OLD.id_empleado, OLD.dias_pagados, OLD.salario_diario, OLD.sbc,
            OLD.total_percepciones, OLD.total_deducciones, OLD.neto) THEN
        RETURN NEW;                                     -- solo se está timbrando
    END IF;
    RAISE EXCEPTION 'La semana ya está % y sus recibos no se pueden cambiar', estado_semana
        USING ERRCODE = 'check_violation';
END $$;

CREATE TRIGGER tg_recibo_protegido BEFORE INSERT OR UPDATE OR DELETE ON recibo
    FOR EACH ROW EXECUTE FUNCTION proteger_recibo();

CREATE FUNCTION proteger_desglose() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    estado_semana VARCHAR(10);
BEGIN
    SELECT p.estado INTO estado_semana
    FROM recibo r JOIN periodo p ON p.id_periodo = r.id_periodo
    WHERE r.id_recibo = coalesce(NEW.id_recibo, OLD.id_recibo);
    IF estado_semana NOT IN ('ABIERTO', 'CALCULADO') THEN
        RAISE EXCEPTION 'La semana ya está % y sus renglones no se pueden cambiar', estado_semana
            USING ERRCODE = 'check_violation';
    END IF;
    -- Un renglón solo puede cobrar un descuento del MISMO empleado del recibo
    IF TG_OP <> 'DELETE' AND NEW.id_descuento IS NOT NULL AND NOT EXISTS (
            SELECT 1 FROM descuento d JOIN recibo r ON r.id_empleado = d.id_empleado
            WHERE d.id_descuento = NEW.id_descuento AND r.id_recibo = NEW.id_recibo) THEN
        RAISE EXCEPTION 'El descuento % no es del empleado de este recibo', NEW.id_descuento
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN coalesce(NEW, OLD);
END $$;

CREATE TRIGGER tg_desglose_protegido BEFORE INSERT OR UPDATE OR DELETE ON desglose
    FOR EACH ROW EXECUTE FUNCTION proteger_desglose();

-- -----------------------------------------------------------------------------
-- R4 · Incidencias: solo en semanas ABIERTAS, y faltas + incapacidad <= 7 días
-- -----------------------------------------------------------------------------
CREATE FUNCTION validar_incidencia() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    estado_semana VARCHAR(10);
    dias_ausente  NUMERIC;
BEGIN
    SELECT estado INTO estado_semana FROM periodo
    WHERE id_periodo = coalesce(NEW.id_periodo, OLD.id_periodo);
    IF estado_semana <> 'ABIERTO' THEN
        RAISE EXCEPTION 'La semana está %: ya no se pueden capturar ni cambiar incidencias (pida reabrirla)', estado_semana
            USING ERRCODE = 'check_violation';
    END IF;

    IF TG_OP <> 'DELETE' AND NEW.tipo IN ('FALTA', 'INCAPACIDAD') THEN
        -- Solo se suma el OTRO tipo: del mismo tipo hay una sola fila por semana (UNIQUE) y es
        -- justo la que se está escribiendo (si se recaptura, su cantidad vieja ya no cuenta).
        SELECT coalesce(sum(cantidad), 0) INTO dias_ausente
        FROM incidencia
        WHERE id_empleado = NEW.id_empleado AND id_periodo = NEW.id_periodo
          AND tipo IN ('FALTA', 'INCAPACIDAD') AND tipo <> NEW.tipo AND estado <> 'RECHAZADA';
        IF NEW.estado <> 'RECHAZADA' AND dias_ausente + NEW.cantidad > 7 THEN
            RAISE EXCEPTION 'Faltas más incapacidad suman % días: una semana tiene 7', dias_ausente + NEW.cantidad
                USING ERRCODE = 'check_violation';
        END IF;
    END IF;
    RETURN coalesce(NEW, OLD);
END $$;

CREATE TRIGGER tg_incidencia_valida BEFORE INSERT OR UPDATE OR DELETE ON incidencia
    FOR EACH ROW EXECUTE FUNCTION validar_incidencia();

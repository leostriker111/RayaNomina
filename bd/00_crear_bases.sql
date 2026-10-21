-- =============================================================================
--  00_crear_bases.sql · Raya · crea las DOS bases del sistema
--
--    nomina          datos de la empresa: empleados, periodos, recibos, CFDI...
--    nomina_acceso   usuarios, roles, permisos y bitácora de inicios de sesión
--
--  Separadas para que una consulta mal hecha o una inyección en la parte de nómina
--  nunca alcance las contraseñas, y para respaldarlas y darles permisos por separado.
--
--      psql -U postgres -d postgres -f bd/00_crear_bases.sql
-- =============================================================================

DROP DATABASE IF EXISTS nomina;
DROP DATABASE IF EXISTS nomina_acceso;

CREATE DATABASE nomina        ENCODING 'UTF8' TEMPLATE template0;
CREATE DATABASE nomina_acceso ENCODING 'UTF8' TEMPLATE template0;

COMMENT ON DATABASE nomina        IS 'Raya · nómina de Molinos y Hornos Teocintle (datos ficticios)';
COMMENT ON DATABASE nomina_acceso IS 'Raya · usuarios, roles, permisos (contraseñas como hash Argon2id)';

-- La aplicación NO entra como superusuario: entra con raya_app, que solo puede
-- leer y escribir lo que le den los GRANT de cada script.
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'raya_app') THEN
        CREATE ROLE raya_app LOGIN PASSWORD 'cambia_esta_clave';
    END IF;
END $$;

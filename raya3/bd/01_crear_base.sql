-- =============================================================================
--  01_crear_base.sql · Raya 3.0 · PostgreSQL 16 o más reciente
--
--  Crea la base `raya3` y el usuario con el que entra la aplicación.
--  Se corre conectado a la base `postgres` con un superusuario:
--      psql -U postgres -f raya3/bd/01_crear_base.sql
--
--  Por qué una base nueva y no reusar `raya`: la 2.0 (la "versión plus") sigue
--  funcionando con su propia base. Las dos pueden vivir en la misma computadora.
--
--  Por qué un usuario aparte (raya_app) y no `postgres`: la aplicación solo puede
--  hacer lo que necesita. Por ejemplo, no puede escribir ni borrar la bitácora.
-- =============================================================================

DROP DATABASE IF EXISTS raya3;
CREATE DATABASE raya3 ENCODING 'UTF8' TEMPLATE template0;

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'raya_app') THEN
        CREATE ROLE raya_app LOGIN PASSWORD 'raya_app_2026';
    END IF;
END $$;

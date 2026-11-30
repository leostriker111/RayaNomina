-- =============================================================================
--  01_crear_base.sql · Raya 2.0 · PostgreSQL 16 o más reciente
--
--  Crea la base `raya` y el usuario con el que se conecta la aplicación.
--  Se corre conectado a la base `postgres` con un superusuario:
--      psql -U postgres -f bd/01_crear_base.sql
--
--  Por qué un usuario aparte (raya_app) y no `postgres`: la aplicación solo debe poder
--  hacer lo que necesita (principio de menor privilegio). Por ejemplo, no puede escribir
--  en la bitácora ni borrar empleados; eso lo dicen los permisos de 04_vistas_y_permisos.sql.
-- =============================================================================

DROP DATABASE IF EXISTS raya;
CREATE DATABASE raya ENCODING 'UTF8' TEMPLATE template0;

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'raya_app') THEN
        CREATE ROLE raya_app LOGIN PASSWORD 'raya_app_2026';
    END IF;
END $$;

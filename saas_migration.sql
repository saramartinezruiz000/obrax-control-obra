-- ==============================================================================
-- SCRIPT DE MIGRACIÓN: MULTITENANT (SaaS)
-- ADVERTENCIA: Ejecutar este script en el SQL Editor de Supabase.
-- ==============================================================================

-- 1. Crear tabla de Organizaciones
CREATE TABLE IF NOT EXISTS organizaciones (
  id uuid DEFAULT gen_random_uuid() PRIMARY KEY,
  nombre text NOT NULL,
  plan text DEFAULT 'Pro',
  created_at timestamp with time zone DEFAULT now()
);

-- 2. Crear una Organización Inicial para los datos existentes
DO $$
DECLARE
  org_id uuid;
BEGIN
  -- Revisa si ya existe, si no, la crea
  IF NOT EXISTS (SELECT 1 FROM organizaciones LIMIT 1) THEN
    INSERT INTO organizaciones (nombre) VALUES ('Constructora Inicial') RETURNING id INTO org_id;
  ELSE
    SELECT id INTO org_id FROM organizaciones LIMIT 1;
  END IF;

  -- 3. Añadir columna organizacion_id a todas las tablas (permitiendo nulos temporalmente)
  -- Perfiles
  ALTER TABLE perfiles ADD COLUMN IF NOT EXISTS organizacion_id uuid REFERENCES organizaciones(id);
  UPDATE perfiles SET organizacion_id = org_id WHERE organizacion_id IS NULL;
  
  -- Tipologias
  ALTER TABLE tipologias ADD COLUMN IF NOT EXISTS organizacion_id uuid REFERENCES organizaciones(id);
  UPDATE tipologias SET organizacion_id = org_id WHERE organizacion_id IS NULL;

  -- Proyectos
  ALTER TABLE proyectos ADD COLUMN IF NOT EXISTS organizacion_id uuid REFERENCES organizaciones(id);
  UPDATE proyectos SET organizacion_id = org_id WHERE organizacion_id IS NULL;

  -- Inventario
  ALTER TABLE inventario ADD COLUMN IF NOT EXISTS organizacion_id uuid REFERENCES organizaciones(id);
  UPDATE inventario SET organizacion_id = org_id WHERE organizacion_id IS NULL;

  -- Timeline
  ALTER TABLE timeline ADD COLUMN IF NOT EXISTS organizacion_id uuid REFERENCES organizaciones(id);
  UPDATE timeline SET organizacion_id = org_id WHERE organizacion_id IS NULL;

END $$;

-- 4. Hacer que la columna sea OBLIGATORIA (NOT NULL)
ALTER TABLE perfiles ALTER COLUMN organizacion_id SET NOT NULL;
ALTER TABLE tipologias ALTER COLUMN organizacion_id SET NOT NULL;
ALTER TABLE proyectos ALTER COLUMN organizacion_id SET NOT NULL;
ALTER TABLE inventario ALTER COLUMN organizacion_id SET NOT NULL;
ALTER TABLE timeline ALTER COLUMN organizacion_id SET NOT NULL;

-- 5. Crear Función Segura para obtener la Organización del Usuario Actual
CREATE OR REPLACE FUNCTION get_current_user_org_id()
RETURNS uuid
LANGUAGE sql
STABLE
SECURITY DEFINER
SET search_path = public
AS $$
  SELECT organizacion_id FROM perfiles WHERE id = auth.uid();
$$;

-- 6. Habilitar RLS estricto para que los datos sean privados por Organización
-- PERFILES
DROP POLICY IF EXISTS "Lectura perfiles" ON perfiles;
CREATE POLICY "Aislamiento Perfiles SELECT" ON perfiles FOR SELECT USING (organizacion_id = get_current_user_org_id());

-- TIPOLOGIAS
ALTER TABLE tipologias ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS "Aislamiento Tipologias SELECT" ON tipologias;
CREATE POLICY "Aislamiento Tipologias SELECT" ON tipologias FOR SELECT USING (organizacion_id = get_current_user_org_id());
CREATE POLICY "Aislamiento Tipologias INSERT" ON tipologias FOR INSERT WITH CHECK (organizacion_id = get_current_user_org_id());

-- PROYECTOS
DROP POLICY IF EXISTS "Supervisores ven sus proyectos" ON proyectos;
CREATE POLICY "Aislamiento Proyectos SELECT" ON proyectos FOR SELECT USING (organizacion_id = get_current_user_org_id());
CREATE POLICY "Aislamiento Proyectos INSERT" ON proyectos FOR INSERT WITH CHECK (organizacion_id = get_current_user_org_id());

-- INVENTARIO
DROP POLICY IF EXISTS "Lectura inventario" ON inventario;
CREATE POLICY "Aislamiento Inventario SELECT" ON inventario FOR SELECT USING (organizacion_id = get_current_user_org_id());
CREATE POLICY "Aislamiento Inventario INSERT" ON inventario FOR INSERT WITH CHECK (organizacion_id = get_current_user_org_id());
CREATE POLICY "Aislamiento Inventario UPDATE" ON inventario FOR UPDATE USING (organizacion_id = get_current_user_org_id());

-- TIMELINE
DROP POLICY IF EXISTS "Permitir inserción a usuarios autenticados" ON timeline;
DROP POLICY IF EXISTS "Permitir lectura a usuarios autenticados" ON timeline;
CREATE POLICY "Aislamiento Timeline SELECT" ON timeline FOR SELECT USING (organizacion_id = get_current_user_org_id());
CREATE POLICY "Aislamiento Timeline INSERT" ON timeline FOR INSERT WITH CHECK (organizacion_id = get_current_user_org_id());

-- 7. RLS para Organizaciones
ALTER TABLE organizaciones ENABLE ROW LEVEL SECURITY;
-- Solo SuperAdmins o usuarios que pertenecen a esa org pueden verla
CREATE POLICY "Aislamiento Org SELECT" ON organizaciones FOR SELECT 
USING (
  id = get_current_user_org_id() OR 
  (SELECT rol FROM perfiles WHERE id = auth.uid()) = 'SUPERADMIN'
);

-- Migración para añadir los nuevos campos de facturación/suscripción a las empresas
-- Ejecuta este código en el editor SQL de tu panel de Supabase

ALTER TABLE public.organizaciones 
ADD COLUMN IF NOT EXISTS nit VARCHAR(255),
ADD COLUMN IF NOT EXISTS dueno VARCHAR(255),
ADD COLUMN IF NOT EXISTS correo_contacto VARCHAR(255),
ADD COLUMN IF NOT EXISTS celular VARCHAR(255),
ADD COLUMN IF NOT EXISTS suscripcion_inicio TIMESTAMP WITH TIME ZONE;

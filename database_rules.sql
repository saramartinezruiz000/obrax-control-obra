-- 1. Restricción para evitar inventario negativo
ALTER TABLE public.inventario 
ADD CONSTRAINT check_stock_nonnegative CHECK (stock_actual >= 0);

-- Las otras reglas de RLS ya las tienes implementadas en tu script (timeline ENABLE ROW LEVEL SECURITY, etc.)

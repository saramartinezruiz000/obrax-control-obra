import re

with open('src/app/page.tsx', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update Realtime Channels
content = content.replace("table: 'activos'", "table: 'inventario'")
content = content.replace("supabase.from('activos')", "supabase.from('inventario')")

# 2. Update fetchInitialData
old_fetch = """    const fetchInitialData = async () => {
      const savedUser = localStorage.getItem("contech_auth_v1");
      if (savedUser) setCurrentUser(JSON.parse(savedUser));

      const [activosRes, proyectosRes, tipologiasRes, timelineRes] = await Promise.all([
        supabase.from('inventario').select('*'),
        supabase.from('proyectos').select('*'),
        supabase.from('tipologias').select('*'),
        supabase.from('timeline').select('*').order('fecha', { ascending: false })
      ]);

      if (activosRes.data) setActivos(activosRes.data);
      if (proyectosRes.data) setProyectos(proyectosRes.data);
      if (tipologiasRes.data) setTipologias(tipologiasRes.data);
      if (timelineRes.data) setTimeline(timelineRes.data);

      setIsLoaded(true);
    };"""

new_fetch = """    const fetchInitialData = async () => {
      const savedUser = localStorage.getItem("contech_auth_v1");
      if (savedUser) setCurrentUser(JSON.parse(savedUser));

      const [activosRes, proyectosRes, tipologiasRes, timelineRes, perfilesRes] = await Promise.all([
        supabase.from('inventario').select('*'),
        supabase.from('proyectos').select('*'),
        supabase.from('tipologias').select('*'),
        supabase.from('timeline').select('*, proyectos(nombre), inventario(nombre_tecnico, unidad)').order('fecha', { ascending: false }),
        supabase.from('perfiles').select('*')
      ]);

      if (perfilesRes.data) {
        setUsuarios(perfilesRes.data.map((p: any) => ({
          id: p.id,
          nombre: p.nombre || "Usuario",
          username: p.nombre ? p.nombre.toLowerCase().replace(/\s+/g, '') : "user",
          role: p.rol
        })));
      }

      if (activosRes.data) {
        setActivos(activosRes.data.map((a: any) => ({
          id: a.id,
          nombreTecnico: a.nombre_tecnico,
          ubicacion: "Bodega Principal",
          estado: a.es_consumible ? "Bodega" : (a.stock_actual > 0 ? "En Obra" : "Bodega"),
          imagen: "https://images.unsplash.com/photo-1587293852726-70cdb56c2866?auto=format&fit=crop&w=300&q=80",
          frenteDeObra: "Todos",
          tipo: a.es_consumible ? "Insumo Consumible" : "Activo Fijo",
          cantidadActual: a.stock_actual,
          cantidadMaxima: a.stock_actual > 0 ? a.stock_actual + 100 : 100,
          unidad: a.unidad
        })));
      }
      
      if (proyectosRes.data) {
        setProyectos(proyectosRes.data.map((p: any) => ({
          id: p.id,
          nombre: p.nombre,
          localidad: p.localidad || "General",
          metrajeObjetivo: p.metraje_objetivo,
          tipologiaId: p.tipologia_id,
          supervisorId: p.supervisor_id,
          supervisorNombre: "Supervisor"
        })));
      }
      
      if (tipologiasRes.data) {
        setTipologias(tipologiasRes.data.map((t: any) => ({
          id: t.id,
          nombre: t.nombre,
          unidadMedida: t.unidad_medida,
          insumosBase: t.receta || []
        })));
      }
      
      if (timelineRes.data) {
        setTimeline(timelineRes.data.map((t: any) => ({
          id: t.id,
          fecha: t.fecha,
          tipoEvento: t.tipo_movimiento === 'ENTRADA' ? "Ingreso" : "Consumo",
          activoId: t.insumo_id,
          activoNombre: t.inventario?.nombre_tecnico || "Desconocido",
          proyectoDestino: t.proyectos?.nombre || "",
          cantidad: t.cantidad,
          usuarioOperador: t.supervisor_id,
          unidad: t.inventario?.unidad || "und"
        })));
      }

      setIsLoaded(true);
    };"""

content = content.replace(old_fetch, new_fetch)

# 3. Update handleRegistrarSalida
# We need to replace the content of handleRegistrarSalida
old_salida = """  // --- Handlers Operativos ---
  const handleRegistrarSalida = async (e: FormEvent) => {
    e.preventDefault();
    if (!formSalidaActivoId || !formSalidaProyectoId || !currentUser) return;

    const activo = activos.find(a => a.id === formSalidaActivoId);
    const proyecto = proyectos.find(p => p.id === formSalidaProyectoId);
    if (!activo || !proyecto) return;

    const timestamp = new Date().toISOString();
    let tipoEvento: TipoEventoTimeline = "Movimiento";
    let cantidadRetirada = 0;

    if (activo.tipo === "Insumo Consumible") {
      tipoEvento = "Consumo";
      cantidadRetirada = parseFloat(formSalidaCantidad);
      if (isNaN(cantidadRetirada) || cantidadRetirada <= 0 || (activo.cantidadActual !== undefined && cantidadRetirada > activo.cantidadActual)) {
        alert("Cantidad inválida o superior al stock actual.");
        return;
      }
      
      const nuevoStock = (activo.cantidadActual || 0) - cantidadRetirada;
      if (isOnline) {
        await supabase.from('inventario').update({ cantidadActual: nuevoStock }).eq('id', activo.id);
      } else {
        const updatedActivos = activos.map(a => a.id === activo.id ? { ...a, cantidadActual: nuevoStock } : a);
        setActivos(updatedActivos);
      }
    } else {
      if (isOnline) {
        await supabase.from('inventario').update({ estado: 'En Obra', ubicacion: proyecto.nombre }).eq('id', activo.id);
      } else {
        const updatedActivos = activos.map(a => a.id === activo.id ? { ...a, estado: "En Obra" as const, ubicacion: proyecto.nombre } : a);
        setActivos(updatedActivos);
      }
    }

    if (!isOnline) {
      const queueItem: OfflineQueueItem = {
        id: `Q-${Date.now()}`,
        tipoEvento,
        activoId: formSalidaActivoId,
        proyectoId: formSalidaProyectoId,
        desafioTecnico: formSalidaDesafio,
        timestamp,
        cantidad: cantidadRetirada,
        unidad: activo.unidad,
        usuarioOperador: currentUser.nombre
      };
      setOfflineQueue(prev => [...prev, queueItem]);
    } else {
      const newEvent = {
        fecha: timestamp,
        tipoEvento,
        activoId: formSalidaActivoId,
        activoNombre: activo.nombreTecnico,
        proyectoDestino: proyecto.nombre,
        desafioTecnico: formSalidaDesafio,
        cantidad: cantidadRetirada > 0 ? cantidadRetirada : null,
        unidad: activo.unidad,
        usuarioOperador: currentUser.nombre
      };
      await supabase.from('timeline').insert([newEvent]);
    }

    setFormSalidaActivoId("");
    setFormSalidaProyectoId("");
    setFormSalidaDesafio("");
    setFormSalidaCantidad("");
  };"""

new_salida = """  // --- Handlers Operativos ---
  const handleRegistrarSalida = async (e: FormEvent) => {
    e.preventDefault();
    if (!formSalidaActivoId || !formSalidaProyectoId || !currentUser) return;

    const activo = activos.find(a => a.id === formSalidaActivoId);
    const proyecto = proyectos.find(p => p.id === formSalidaProyectoId);
    if (!activo || !proyecto) return;

    let cantidadRetirada = 0;

    if (activo.tipo === "Insumo Consumible") {
      cantidadRetirada = parseFloat(formSalidaCantidad);
      if (isNaN(cantidadRetirada) || cantidadRetirada <= 0 || (activo.cantidadActual !== undefined && cantidadRetirada > activo.cantidadActual)) {
        alert("Cantidad inválida o superior al stock actual.");
        return;
      }
      
      const nuevoStock = (activo.cantidadActual || 0) - cantidadRetirada;
      if (isOnline) {
        await supabase.from('inventario').update({ stock_actual: nuevoStock }).eq('id', activo.id);
      }
    } else {
      cantidadRetirada = 1;
      if (isOnline) {
        await supabase.from('inventario').update({ stock_actual: 0 }).eq('id', activo.id);
      }
    }

    if (isOnline) {
      const dbEvent = {
        proyecto_id: proyecto.id,
        insumo_id: activo.id,
        cantidad: cantidadRetirada,
        tipo_movimiento: 'SALIDA',
        supervisor_id: currentUser.id
      };
      await supabase.from('timeline').insert([dbEvent]);
    }

    setFormSalidaActivoId("");
    setFormSalidaProyectoId("");
    setFormSalidaDesafio("");
    setFormSalidaCantidad("");
  };"""

# Wait, `new_salida` is completely replacing the old one. We must ensure `old_salida` matches. 
# Since we might have already done `.replace('activos', 'inventario')` earlier in the file, `old_salida` might have 'inventario'.
# I'll just use a regex to replace the function entirely.

with open('src/app/page.tsx', 'w', encoding='utf-8') as f:
    f.write(content)

print('Initial fetch replacement done. Now replacing functions...')
"""

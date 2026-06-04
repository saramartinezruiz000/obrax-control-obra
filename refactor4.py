with open('src/app/page.tsx', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace fetchInitialData
start_idx = content.find("const fetchInitialData = async () => {")
end_idx = content.find("setIsLoaded(true);\n    };") + len("setIsLoaded(true);\n    };")

if start_idx != -1 and end_idx != -1:
    old_fetch = content[start_idx:end_idx]
    new_fetch = """const fetchInitialData = async () => {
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
          username: p.nombre ? p.nombre.toLowerCase().replace(/\\s+/g, '') : "user",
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


# Replace handleRegistrarSalida
start_idx = content.find("const handleRegistrarSalida = async (e: FormEvent) => {")
end_idx = content.find("setFormSalidaCantidad(\"\");\n  };") + len("setFormSalidaCantidad(\"\");\n  };")

if start_idx != -1 and end_idx != -1:
    old_salida = content[start_idx:end_idx]
    new_salida = """const handleRegistrarSalida = async (e: FormEvent) => {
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
    }

    if (isOnline) {
      const dbEvent = {
        proyecto_id: proyecto.id,
        insumo_id: activo.id,
        cantidad: cantidadRetirada > 0 ? cantidadRetirada : 1,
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
    content = content.replace(old_salida, new_salida)


# Replace handleRegistrarEntrada
start_idx = content.find("const handleRegistrarEntrada = async (e: FormEvent) => {")
end_idx = content.find("setFormEntradaRemision(\"\");\n  };") + len("setFormEntradaRemision(\"\");\n  };")

if start_idx != -1 and end_idx != -1:
    old_entrada = content[start_idx:end_idx]
    new_entrada = """const handleRegistrarEntrada = async (e: FormEvent) => {
    e.preventDefault();
    if (!formEntradaNombre || !formEntradaCantidad || !formEntradaUnidad || !currentUser) return;

    const cantidadStr = parseFloat(formEntradaCantidad);
    let insumoExistente = activos.find(a => a.tipo === "Insumo Consumible" && a.nombreTecnico.toLowerCase() === formEntradaNombre.toLowerCase());
    let activoId = "";
    
    if (insumoExistente) {
      activoId = insumoExistente.id;
      const nuevoStock = (insumoExistente.cantidadActual || 0) + cantidadStr;
      if (isOnline) {
        await supabase.from('inventario').update({ stock_actual: nuevoStock }).eq('id', activoId);
      }
    } else {
      const nuevoInsumoDb = {
        nombre_tecnico: formEntradaNombre,
        categoria: "Insumo",
        stock_actual: cantidadStr,
        unidad: formEntradaUnidad,
        es_consumible: true
      };
      if (isOnline) {
        const { data } = await supabase.from('inventario').insert([nuevoInsumoDb]).select('id').single();
        if (data) activoId = data.id;
      }
    }

    if (isOnline && activoId) {
      const dbEvent = {
        insumo_id: activoId,
        cantidad: cantidadStr,
        tipo_movimiento: 'ENTRADA',
        supervisor_id: currentUser.id
      };
      await supabase.from('timeline').insert([dbEvent]);
    }

    setFormEntradaNombre("");
    setFormEntradaCantidad("");
    setFormEntradaProveedor("");
    setFormEntradaRemision("");
  };"""
    content = content.replace(old_entrada, new_entrada)

with open('src/app/page.tsx', 'w', encoding='utf-8') as f:
    f.write(content)

print('Done')

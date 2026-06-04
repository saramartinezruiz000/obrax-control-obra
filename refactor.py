import re

with open('src/app/page.tsx', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add import
content = content.replace('import React, { useState, useEffect, FormEvent } from "react";', 
'import React, { useState, useEffect, FormEvent } from "react";\nimport { supabase } from "@/lib/supabase";')

# 2. Modify initial state
content = content.replace('const [usuarios, setUsuarios] = useState<Usuario[]>(usuariosMock);', 'const [usuarios, setUsuarios] = useState<Usuario[]>([]);')
content = content.replace('const [tipologias, setTipologias] = useState<TipologiaObra[]>(tipologiasMock);', 'const [tipologias, setTipologias] = useState<TipologiaObra[]>([]);')
content = content.replace('const [proyectos, setProyectos] = useState<Proyecto[]>(proyectosMock);', 'const [proyectos, setProyectos] = useState<Proyecto[]>([]);')
content = content.replace('const [activos, setActivos] = useState<Activo[]>(initialActivos);', 'const [activos, setActivos] = useState<Activo[]>([]);')
content = content.replace('const [timeline, setTimeline] = useState<TimelineEvent[]>(initialTimeline);', 'const [timeline, setTimeline] = useState<TimelineEvent[]>([]);')

# 3. Replace useEffect for Data Resilience Layer (localStorage)
old_use_effect = """  // --- Data Resilience Layer (localStorage) ---
  useEffect(() => {
    const savedUser = localStorage.getItem("contech_auth_v1");
    if (savedUser) setCurrentUser(JSON.parse(savedUser));

    const savedUsers = localStorage.getItem("contech_users_v1");
    if (savedUsers) setUsuarios(JSON.parse(savedUsers));

    const savedTipos = localStorage.getItem("contech_tipologias_v1");
    if (savedTipos) setTipologias(JSON.parse(savedTipos));

    const savedProjs = localStorage.getItem("contech_projects_v1");
    if (savedProjs) setProyectos(JSON.parse(savedProjs));

    const savedActivos = localStorage.getItem("contech_activos_v4");
    if (savedActivos) setActivos(JSON.parse(savedActivos));

    const savedTimeline = localStorage.getItem("contech_timeline_v4");
    if (savedTimeline) setTimeline(JSON.parse(savedTimeline));

    const savedQueue = localStorage.getItem("contech_offlineQueue_v4");
    if (savedQueue) setOfflineQueue(JSON.parse(savedQueue));
    
    setIsLoaded(true);

    setIsOnline(navigator.onLine);
    const handleOnline = () => setIsOnline(true);
    const handleOffline = () => setIsOnline(false);

    window.addEventListener("online", handleOnline);
    window.addEventListener("offline", handleOffline);

    return () => {
      window.removeEventListener("online", handleOnline);
      window.removeEventListener("offline", handleOffline);
    };
  }, []);

  useEffect(() => {
    if (isLoaded) {
      if (currentUser) {
        localStorage.setItem("contech_auth_v1", JSON.stringify(currentUser));
      } else {
        localStorage.removeItem("contech_auth_v1");
      }
      localStorage.setItem("contech_users_v1", JSON.stringify(usuarios));
      localStorage.setItem("contech_tipologias_v1", JSON.stringify(tipologias));
      localStorage.setItem("contech_projects_v1", JSON.stringify(proyectos));
      localStorage.setItem("contech_activos_v4", JSON.stringify(activos));
      localStorage.setItem("contech_timeline_v4", JSON.stringify(timeline));
      localStorage.setItem("contech_offlineQueue_v4", JSON.stringify(offlineQueue));
    }
  }, [currentUser, usuarios, tipologias, proyectos, activos, timeline, offlineQueue, isLoaded]);"""

new_use_effect = """  // --- Supabase Integration Layer ---
  useEffect(() => {
    const fetchInitialData = async () => {
      const savedUser = localStorage.getItem("contech_auth_v1");
      if (savedUser) setCurrentUser(JSON.parse(savedUser));

      const [activosRes, proyectosRes, tipologiasRes, timelineRes] = await Promise.all([
        supabase.from('activos').select('*'),
        supabase.from('proyectos').select('*'),
        supabase.from('tipologias').select('*'),
        supabase.from('timeline').select('*').order('fecha', { ascending: false })
      ]);

      if (activosRes.data) setActivos(activosRes.data);
      if (proyectosRes.data) setProyectos(proyectosRes.data);
      if (tipologiasRes.data) setTipologias(tipologiasRes.data);
      if (timelineRes.data) setTimeline(timelineRes.data);

      setIsLoaded(true);
    };

    fetchInitialData();

    // Supabase Realtime Dashboard
    const channel = supabase.channel('realtime_dashboard')
      .on('postgres_changes', { event: '*', schema: 'public', table: 'activos' }, () => {
        supabase.from('activos').select('*').then(res => res.data && setActivos(res.data));
      })
      .on('postgres_changes', { event: '*', schema: 'public', table: 'timeline' }, () => {
        supabase.from('timeline').select('*').order('fecha', { ascending: false }).then(res => res.data && setTimeline(res.data));
      })
      .subscribe();

    setIsOnline(navigator.onLine);
    const handleOnline = () => setIsOnline(true);
    const handleOffline = () => setIsOnline(false);

    window.addEventListener("online", handleOnline);
    window.addEventListener("offline", handleOffline);

    return () => {
      supabase.removeChannel(channel);
      window.removeEventListener("online", handleOnline);
      window.removeEventListener("offline", handleOffline);
    };
  }, []);

  // Sync auth state locally
  useEffect(() => {
    if (isLoaded) {
      if (currentUser) {
        localStorage.setItem("contech_auth_v1", JSON.stringify(currentUser));
      } else {
        localStorage.removeItem("contech_auth_v1");
      }
    }
  }, [currentUser, isLoaded]);"""

content = content.replace(old_use_effect, new_use_effect)

# 4. Modify handleLogin
old_login = """  // --- Login Handler ---
  const handleLogin = (e: FormEvent) => {
    e.preventDefault();
    const user = usuarios.find(u => u.username === loginUsername && u.password === loginPassword);
    if (user) {
      setCurrentUser(user);
      setLoginError("");
      setMainView("Inventario");
    } else {
      setLoginError("Credenciales incorrectas");
    }
  };"""

new_login = """  // --- Login Handler ---
  const handleLogin = async (e: FormEvent) => {
    e.preventDefault();
    const email = loginUsername.includes('@') ? loginUsername : `${loginUsername}@contech.com`;
    const { data, error } = await supabase.auth.signInWithPassword({
      email: email,
      password: loginPassword,
    });

    if (error) {
      setLoginError("Credenciales incorrectas o error en Supabase.");
    } else if (data.user) {
      const role = email.includes('admin') ? "ADMIN" : "SUPERVISOR";
      setCurrentUser({
        id: data.user.id,
        nombre: data.user.user_metadata?.nombre || loginUsername,
        username: loginUsername,
        role: role as any
      });
      setLoginError("");
      setMainView("Inventario");
    }
  };"""

content = content.replace(old_login, new_login)

# 5. Modify handleLogout
old_logout = """  const handleLogout = () => {
    setCurrentUser(null);
    setLoginUsername("");
    setLoginPassword("");
    setMainView("Inventario");
  };"""

new_logout = """  const handleLogout = async () => {
    await supabase.auth.signOut();
    setCurrentUser(null);
    setLoginUsername("");
    setLoginPassword("");
    setMainView("Inventario");
  };"""

content = content.replace(old_logout, new_logout)

# 6. Modify handleRegistrarSalida
old_salida = """  // --- Handlers Operativos ---
  const handleRegistrarSalida = (e: FormEvent) => {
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
      
      const updatedActivos = activos.map(a => 
        a.id === formSalidaActivoId ? { ...a, cantidadActual: (a.cantidadActual || 0) - cantidadRetirada } : a
      );
      setActivos(updatedActivos);
    } else {
      const updatedActivos = activos.map(a => 
        a.id === formSalidaActivoId ? { ...a, estado: "En Obra" as const, ubicacion: proyecto.nombre } : a
      );
      setActivos(updatedActivos);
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
      const newEvent: TimelineEvent = {
        id: `T-${Date.now()}`,
        fecha: timestamp,
        tipoEvento,
        activoId: formSalidaActivoId,
        activoNombre: activo.nombreTecnico,
        proyectoDestino: proyecto.nombre,
        desafioTecnico: formSalidaDesafio,
        cantidad: cantidadRetirada > 0 ? cantidadRetirada : undefined,
        unidad: activo.unidad,
        usuarioOperador: currentUser.nombre
      };
      setTimeline(prev => [newEvent, ...prev]);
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
        await supabase.from('activos').update({ cantidadActual: nuevoStock }).eq('id', activo.id);
      } else {
        const updatedActivos = activos.map(a => a.id === activo.id ? { ...a, cantidadActual: nuevoStock } : a);
        setActivos(updatedActivos);
      }
    } else {
      if (isOnline) {
        await supabase.from('activos').update({ estado: 'En Obra', ubicacion: proyecto.nombre }).eq('id', activo.id);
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

content = content.replace(old_salida, new_salida)

# 7. Modify handleRegistrarEntrada
old_entrada = """  const handleRegistrarEntrada = (e: FormEvent) => {
    e.preventDefault();
    if (!formEntradaNombre || !formEntradaCantidad || !formEntradaUnidad || !currentUser) return;

    const timestamp = new Date().toISOString();
    const cantidadStr = parseFloat(formEntradaCantidad);
    let insumoExistente = activos.find(a => a.tipo === "Insumo Consumible" && a.nombreTecnico.toLowerCase() === formEntradaNombre.toLowerCase());
    let activoId = "";
    
    if (insumoExistente) {
      activoId = insumoExistente.id;
      const updatedActivos = activos.map(a => 
        a.id === activoId ? { 
          ...a, 
          cantidadActual: (a.cantidadActual || 0) + cantidadStr,
          cantidadMaxima: Math.max((a.cantidadMaxima || 0), (a.cantidadActual || 0) + cantidadStr)
        } : a
      );
      setActivos(updatedActivos);
    } else {
      activoId = `I-${Date.now().toString().slice(-4)}`;
      const nuevoInsumo: Activo = {
        id: activoId,
        tipo: "Insumo Consumible",
        nombreTecnico: formEntradaNombre,
        ubicacion: "Bodega Principal",
        estado: "Bodega",
        imagen: "https://images.unsplash.com/photo-1587293852726-70cdb56c2866?auto=format&fit=crop&w=300&q=80",
        cantidadActual: cantidadStr,
        cantidadMaxima: cantidadStr,
        unidad: formEntradaUnidad,
        frenteDeObra: "Todos"
      };
      setActivos(prev => [...prev, nuevoInsumo]);
    }

    if (!isOnline) {
      const queueItem: OfflineQueueItem = {
        id: `Q-${Date.now()}`,
        tipoEvento: "Ingreso",
        activoId,
        activoNombre: formEntradaNombre,
        timestamp,
        cantidad: cantidadStr,
        unidad: formEntradaUnidad,
        proveedor: formEntradaProveedor,
        remision: formEntradaRemision,
        usuarioOperador: currentUser.nombre
      };
      setOfflineQueue(prev => [...prev, queueItem]);
    } else {
      const newEvent: TimelineEvent = {
        id: `T-${Date.now()}`,
        fecha: timestamp,
        tipoEvento: "Ingreso",
        activoId,
        activoNombre: formEntradaNombre,
        cantidad: cantidadStr,
        unidad: formEntradaUnidad,
        proveedor: formEntradaProveedor,
        remision: formEntradaRemision,
        usuarioOperador: currentUser.nombre
      };
      setTimeline(prev => [newEvent, ...prev]);
    }

    setFormEntradaNombre("");
    setFormEntradaCantidad("");
    setFormEntradaProveedor("");
    setFormEntradaRemision("");
  };"""

new_entrada = """  const handleRegistrarEntrada = async (e: FormEvent) => {
    e.preventDefault();
    if (!formEntradaNombre || !formEntradaCantidad || !formEntradaUnidad || !currentUser) return;

    const timestamp = new Date().toISOString();
    const cantidadStr = parseFloat(formEntradaCantidad);
    let insumoExistente = activos.find(a => a.tipo === "Insumo Consumible" && a.nombreTecnico.toLowerCase() === formEntradaNombre.toLowerCase());
    let activoId = "";
    
    if (insumoExistente) {
      activoId = insumoExistente.id;
      const nuevoStock = (insumoExistente.cantidadActual || 0) + cantidadStr;
      const nuevaMax = Math.max((insumoExistente.cantidadMaxima || 0), nuevoStock);
      if (isOnline) {
        await supabase.from('activos').update({ cantidadActual: nuevoStock, cantidadMaxima: nuevaMax }).eq('id', activoId);
      } else {
        const updatedActivos = activos.map(a => a.id === activoId ? { ...a, cantidadActual: nuevoStock, cantidadMaxima: nuevaMax } : a);
        setActivos(updatedActivos);
      }
    } else {
      activoId = `I-${Date.now().toString().slice(-4)}`;
      const nuevoInsumo = {
        id: activoId,
        tipo: "Insumo Consumible",
        nombreTecnico: formEntradaNombre,
        ubicacion: "Bodega Principal",
        estado: "Bodega",
        imagen: "https://images.unsplash.com/photo-1587293852726-70cdb56c2866?auto=format&fit=crop&w=300&q=80",
        cantidadActual: cantidadStr,
        cantidadMaxima: cantidadStr,
        unidad: formEntradaUnidad,
        frenteDeObra: "Todos"
      };
      if (isOnline) {
        await supabase.from('activos').insert([nuevoInsumo]);
      } else {
        setActivos(prev => [...prev, nuevoInsumo as Activo]);
      }
    }

    if (!isOnline) {
      const queueItem: OfflineQueueItem = {
        id: `Q-${Date.now()}`,
        tipoEvento: "Ingreso",
        activoId,
        activoNombre: formEntradaNombre,
        timestamp,
        cantidad: cantidadStr,
        unidad: formEntradaUnidad,
        proveedor: formEntradaProveedor,
        remision: formEntradaRemision,
        usuarioOperador: currentUser.nombre
      };
      setOfflineQueue(prev => [...prev, queueItem]);
    } else {
      const newEvent = {
        fecha: timestamp,
        tipoEvento: "Ingreso",
        activoId,
        activoNombre: formEntradaNombre,
        cantidad: cantidadStr,
        unidad: formEntradaUnidad,
        proveedor: formEntradaProveedor,
        remision: formEntradaRemision,
        usuarioOperador: currentUser.nombre
      };
      await supabase.from('timeline').insert([newEvent]);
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

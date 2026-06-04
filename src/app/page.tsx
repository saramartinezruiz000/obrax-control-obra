"use client";

import React, { useState, useEffect, FormEvent } from "react";
import { supabase } from "@/lib/supabase";
import { 
  PackageSearch, 
  HardHat, 
  AlertTriangle, 
  WifiOff, 
  Wifi,
  CloudUpload,
  Clock,
  Camera,
  FileText,
  MapPin,
  CheckCircle2,
  ArrowRightLeft,
  ArrowDownToLine,
  Box,
  BarChart3,
  ListTodo,
  Settings,
  LogOut,
  UserPlus,
  FolderPlus,
  Lock,
  PlusCircle
} from "lucide-react";

// --- TypeScript Interfaces ---
type Role = "ADMIN" | "SUPERVISOR" | "SUPERADMIN";

interface Organizacion {
  id: string;
  nombre: string;
  plan: string;
  created_at: string;
  adminNombre?: string;
  adminEmail?: string;
}

interface Usuario {
  id: string;
  nombre: string;
  username: string;
  password?: string;
  role: Role;
  organizacionId?: string;
}

type TipoActivo = "Activo Fijo" | "Insumo Consumible";

interface Activo {
  id: string;
  nombreTecnico: string;
  ubicacion: string;
  estado: "Bodega" | "En Obra" | "Mantenimiento";
  imagen: string;
  frenteDeObra?: string;
  tipo: TipoActivo;
  cantidadActual?: number;
  cantidadMaxima?: number;
  unidad?: string;
}

interface RecetaInsumo {
  nombreTecnico: string;
  cantidadPorUnidad: number;
  unidad: string;
}

interface TipologiaObra {
  id: string;
  nombre: string;
  unidadMedida: string;
  insumosBase: RecetaInsumo[];
}

interface Proyecto {
  id: string;
  nombre: string;
  supervisorId: string;
  supervisorNombre: string;
  tipologiaId: string;
  metrajeObjetivo: number;
  localidad: string;
}

type TipoEventoTimeline = "Movimiento" | "Ingreso" | "Consumo";

interface TimelineEvent {
  id: string;
  fecha: string;
  tipoEvento: TipoEventoTimeline;
  activoId: string;
  activoNombre: string;
  proyectoDestino?: string;
  desafioTecnico?: string;
  cantidad?: number;
  unidad?: string;
  proveedor?: string;
  remision?: string;
  usuarioOperador: string;
}

interface OfflineQueueItem {
  id: string;
  tipoEvento: TipoEventoTimeline;
  activoId: string;
  timestamp: string;
  proyectoId?: string;
  supervisor?: string;
  desafioTecnico?: string;
  cantidad?: number;
  proveedor?: string;
  remision?: string;
  activoNombre?: string;
  unidad?: string;
  usuarioOperador: string;
}

// --- Mock Data Inicial ---
const usuariosMock: Usuario[] = [
  { id: "U-ADMIN", nombre: "Administrador Principal", username: "admin", password: "123", role: "ADMIN" },
  { id: "U-001", nombre: "Carlos Martinez", username: "cmartinez", password: "123", role: "SUPERVISOR" }
];

const tipologiasMock: TipologiaObra[] = [
  {
    id: "TIPO-1",
    nombre: "Vivienda Tipo A",
    unidadMedida: "m2",
    insumosBase: [
      { nombreTecnico: "Cemento Portland Tipo 1", cantidadPorUnidad: 2.5, unidad: "sacos" },
      { nombreTecnico: "Varilla de Acero 1/2\"", cantidadPorUnidad: 15, unidad: "unidades" }
    ]
  },
  {
    id: "TIPO-2",
    nombre: "Vía Asfáltica",
    unidadMedida: "ml",
    insumosBase: [
      { nombreTecnico: "Cemento Portland Tipo 1", cantidadPorUnidad: 0.5, unidad: "sacos" }
    ]
  },
  {
    id: "TIPO-3",
    nombre: "Remodelación Cocina",
    unidadMedida: "unidad",
    insumosBase: [
      { nombreTecnico: "Cemento Portland Tipo 1", cantidadPorUnidad: 10, unidad: "sacos" },
      { nombreTecnico: "Varilla de Acero 1/2\"", cantidadPorUnidad: 5, unidad: "unidades" }
    ]
  }
];

const proyectosMock: Proyecto[] = [
  { id: "P-01", nombre: "Obra X - Edificio Central", supervisorId: "U-001", supervisorNombre: "Carlos Martinez", tipologiaId: "TIPO-1", metrajeObjetivo: 120, localidad: "Norte" },
];

const initialActivos: Activo[] = [
  { id: "A-001", tipo: "Activo Fijo", nombreTecnico: "Excavadora Cat 320", ubicacion: "Bodega A", estado: "Bodega", imagen: "https://images.unsplash.com/photo-1572025442646-866d16c84a54?auto=format&fit=crop&w=300&q=80", frenteDeObra: "Norte" },
  { id: "A-002", tipo: "Activo Fijo", nombreTecnico: "Generador Diésel 50kW", ubicacion: "Obra X - Edificio Central", estado: "En Obra", imagen: "https://images.unsplash.com/photo-1518709268805-4e9042af9f23?auto=format&fit=crop&w=300&q=80", frenteDeObra: "Sur" },
  { id: "I-001", tipo: "Insumo Consumible", nombreTecnico: "Cemento Portland Tipo 1", ubicacion: "Bodega Principal", estado: "Bodega", imagen: "https://images.unsplash.com/photo-1518709766631-90aace3fef23?auto=format&fit=crop&w=300&q=80", frenteDeObra: "Norte", cantidadActual: 150, cantidadMaxima: 500, unidad: "sacos" },
  { id: "I-002", tipo: "Insumo Consumible", nombreTecnico: "Varilla de Acero 1/2\"", ubicacion: "Bodega Sur", estado: "Bodega", imagen: "https://images.unsplash.com/photo-1589939705384-5185137a7f0f?auto=format&fit=crop&w=300&q=80", frenteDeObra: "Sur", cantidadActual: 450, cantidadMaxima: 500, unidad: "unidades" },
];

const initialTimeline: TimelineEvent[] = [
  { id: "T-1", fecha: new Date(Date.now() - 86400000).toISOString(), tipoEvento: "Movimiento", activoId: "A-002", activoNombre: "Generador Diésel 50kW", proyectoDestino: "Obra X - Edificio Central", desafioTecnico: "Corte de suministro eléctrico", usuarioOperador: "Carlos Martinez" },
];

export default function App() {
  // --- Auth State ---
  const [currentUser, setCurrentUser] = useState<Usuario | null>(null);
  const [loginUsername, setLoginUsername] = useState("");
  const [loginPassword, setLoginPassword] = useState("");
  const [loginError, setLoginError] = useState("");

  // --- Global States ---
  const [usuarios, setUsuarios] = useState<Usuario[]>([]);
  const [organizaciones, setOrganizaciones] = useState<Organizacion[]>([]);
  const [formOrgNombre, setFormOrgNombre] = useState("");
  const [formOrgAdmin, setFormOrgAdmin] = useState("");
  const [formOrgEmail, setFormOrgEmail] = useState("");
  const [formOrgPassword, setFormOrgPassword] = useState("");
  const [formOrgNit, setFormOrgNit] = useState("");
  const [formOrgCelular, setFormOrgCelular] = useState("");
  const [formOrgFecha, setFormOrgFecha] = useState("");
  const [tipologias, setTipologias] = useState<TipologiaObra[]>([]);
  const [proyectos, setProyectos] = useState<Proyecto[]>([]);
  const [activos, setActivos] = useState<Activo[]>([]);
  const [timeline, setTimeline] = useState<TimelineEvent[]>([]);
  
  const [mainView, setMainView] = useState<"Inventario" | "Rendimientos" | "Config" | "SuperAdmin">("Inventario");
  const [offlineQueue, setOfflineQueue] = useState<OfflineQueueItem[]>([]);
  const [isOnline, setIsOnline] = useState<boolean>(true);
  const [isLoaded, setIsLoaded] = useState<boolean>(false);
  
  // UI Tabs State (Inventory View)
  const [activeTab, setActiveTab] = useState<"Salida" | "Entrada">("Salida");
  const [filtroFrente, setFiltroFrente] = useState<string>("Todos");

  // Form state: Salida
  const [formSalidaActivoId, setFormSalidaActivoId] = useState("");
  const [formSalidaProyectoId, setFormSalidaProyectoId] = useState("");
  const [formSalidaDesafio, setFormSalidaDesafio] = useState("");
  const [formSalidaCantidad, setFormSalidaCantidad] = useState("");

  // Form state: Entrada
  const [formEntradaNombre, setFormEntradaNombre] = useState("");
  const [formEntradaCantidad, setFormEntradaCantidad] = useState("");
  const [formEntradaUnidad, setFormEntradaUnidad] = useState("sacos");
  const [formEntradaProveedor, setFormEntradaProveedor] = useState("");
  const [formEntradaRemision, setFormEntradaRemision] = useState("");

  // Form state: Admin Users
  const [formUserNombre, setFormUserNombre] = useState("");
  const [formUserUsername, setFormUserUsername] = useState("");
  const [formUserPassword, setFormUserPassword] = useState("");

  // Form state: Admin Tipologias
  const [formTipoNombre, setFormTipoNombre] = useState("");
  const [formTipoUnidad, setFormTipoUnidad] = useState("m2");
  const [formTipoInsumos, setFormTipoInsumos] = useState<RecetaInsumo[]>([]);
  const [tempInsumoNombre, setTempInsumoNombre] = useState("");
  const [tempInsumoCantidad, setTempInsumoCantidad] = useState("");

  // Form state: Admin Projects
  const [formProjNombre, setFormProjNombre] = useState("");
  const [formProjLocalidad, setFormProjLocalidad] = useState("");
  const [formProjTipologia, setFormProjTipologia] = useState("");
  const [formProjMetraje, setFormProjMetraje] = useState("");
  const [formProjSupervisor, setFormProjSupervisor] = useState("");

  // --- Supabase Integration Layer ---
  useEffect(() => {
    const fetchInitialData = async () => {
      try {
      const savedUser = localStorage.getItem("contech_auth_v1");
      if (savedUser) setCurrentUser(JSON.parse(savedUser));

      const [activosRes, proyectosRes, tipologiasRes, timelineRes, perfilesRes, orgsRes] = await Promise.all([
        supabase.from('inventario').select('*'),
        supabase.from('proyectos').select('*'),
        supabase.from('tipologias').select('*'),
        supabase.from('timeline').select('*, proyectos(nombre), inventario(nombre_tecnico, unidad)').order('fecha', { ascending: false }),
        supabase.from('perfiles').select('*'),
        supabase.from('organizaciones').select('*').order('created_at', { ascending: false })
      ]);
      
      if (orgsRes.data) {
        const orgsWithAdmins = orgsRes.data.map((org: any) => {
          const admin = perfilesRes.data?.find((p: any) => p.organizacion_id === org.id && p.rol === 'ADMIN');
          return {
            id: org.id,
            nombre: org.nombre,
            plan: org.plan || 'Pro',
            created_at: org.created_at,
            adminNombre: admin ? admin.nombre : 'Sin Administrador asignado'
          };
        });
        setOrganizaciones(orgsWithAdmins);
      }
      
      const isSuper = savedUser && JSON.parse(savedUser).role === 'SUPERADMIN';
      if (isSuper && typeof window !== 'undefined' && window.location.pathname === '/') {
          // Just to ensure view is SuperAdmin on reload
          setMainView('SuperAdmin');
      }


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

      } catch (err) {
        console.error('Error en fetchInitialData:', err);
      } finally {
        setIsLoaded(true);
      }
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
  }, [currentUser, isLoaded]);

  // --- Sync Queue ---
  useEffect(() => {
    if (isOnline && offlineQueue.length > 0 && isLoaded) {
      const newTimelineEvents: TimelineEvent[] = offlineQueue.map(item => {
        const activo = activos.find(a => a.id === item.activoId);
        const proyecto = item.proyectoId ? proyectos.find(p => p.id === item.proyectoId) : null;
        return {
          id: `T-SYNC-${Date.now()}-${Math.random()}`,
          fecha: item.timestamp,
          tipoEvento: item.tipoEvento,
          activoId: item.activoId,
          activoNombre: item.activoNombre || (activo ? activo.nombreTecnico : "Desconocido"),
          proyectoDestino: proyecto ? proyecto.nombre : undefined,
          desafioTecnico: item.desafioTecnico,
          cantidad: item.cantidad,
          unidad: item.unidad,
          proveedor: item.proveedor,
          remision: item.remision,
          usuarioOperador: item.usuarioOperador
        };
      });

      setTimeline(prev => [...newTimelineEvents, ...prev]);
      setOfflineQueue([]);
    }
  }, [isOnline, offlineQueue, activos, proyectos, isLoaded]);

  // --- Login Handler ---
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
      let role = email.includes('admin') ? "ADMIN" : "SUPERVISOR";
      let orgId = "";
      
      const { data: profile } = await supabase.from('perfiles').select('rol, organizacion_id').eq('id', data.user.id).single();
      if (profile) {
        role = profile.rol;
        orgId = profile.organizacion_id;
      }
      
      setCurrentUser({
        id: data.user.id,
        nombre: data.user.user_metadata?.nombre || loginUsername,
        username: loginUsername,
        role: role as any,
        organizacionId: orgId
      });
      if (role === 'SUPERADMIN') setMainView('SuperAdmin');
      else setMainView('Inventario');
      setLoginError("");
      setMainView("Inventario");
    }
  };

  const handleLogout = async () => {
    await supabase.auth.signOut();
    setCurrentUser(null);
    setLoginUsername("");
    setLoginPassword("");
    setMainView("Inventario");
  };

  // --- Handlers Operativos ---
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
    }

    if (isOnline) {
      const dbEvent = {
        proyecto_id: proyecto.id,
        insumo_id: activo.id,
        cantidad: cantidadRetirada > 0 ? cantidadRetirada : 1,
        tipo_movimiento: 'SALIDA',
        organizacion_id: currentUser.organizacionId,
        supervisor_id: currentUser.id
      };
      await supabase.from('timeline').insert([dbEvent]);
    }

    setFormSalidaActivoId("");
    setFormSalidaProyectoId("");
    setFormSalidaDesafio("");
    setFormSalidaCantidad("");
  };

  const handleRegistrarEntrada = async (e: FormEvent) => {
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
        es_consumible: true,
        organizacion_id: currentUser.organizacionId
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
        organizacion_id: currentUser.organizacionId,
        supervisor_id: currentUser.id
      };
      await supabase.from('timeline').insert([dbEvent]);
    }

    setFormEntradaNombre("");
    setFormEntradaCantidad("");
    setFormEntradaProveedor("");
    setFormEntradaRemision("");
  };

  // --- Handlers Admin ---
  const handleCrearEmpresa = async (e: FormEvent) => {
    e.preventDefault();
    if (!formOrgNombre || !formOrgAdmin || !formOrgEmail || !formOrgPassword) return;

    try {
      const response = await fetch('/api/admin/create-user', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          nombre: formOrgAdmin,
          email: formOrgEmail,
          password: formOrgPassword,
          rol: "ADMIN",
          isNewOrg: true,
          orgName: formOrgNombre,
          nit: formOrgNit,
          celular: formOrgCelular,
          suscripcion_inicio: formOrgFecha
        })
      });

      const data = await response.json();
      if (!response.ok) {
        alert("Error creando empresa: " + (data.error || 'Desconocido'));
        return;
      }

      alert("¡Empresa y Administrador creados exitosamente!");
      
      const newOrg = {
        id: data.organizacion_id || `ORG-${Date.now()}`,
        nombre: formOrgNombre,
        plan: "Pro",
        created_at: new Date().toISOString(),
        adminNombre: formOrgAdmin
      };
      setOrganizaciones([newOrg, ...organizaciones]);
      
      setFormOrgNombre("");
      setFormOrgAdmin("");
      setFormOrgEmail("");
      setFormOrgPassword("");
      setFormOrgNit("");
      setFormOrgCelular("");
      setFormOrgFecha("");
    } catch (err) {
      alert("Error de conexión");
    }
  };


  const handleCrearUsuario = async (e: FormEvent) => {
    e.preventDefault();
    if (!formUserNombre || !formUserUsername || !formUserPassword) return;
    
    if (usuarios.find(u => u.username === formUserUsername)) {
      alert("El nombre de usuario ya existe en esta vista local");
    }

    try {
      const email = formUserUsername.includes('@') ? formUserUsername : `${formUserUsername}@contech.com`;
      const isSuperAdmin = currentUser?.role === 'SUPERADMIN';
      const response = await fetch('/api/admin/create-user', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          nombre: formUserNombre,
          email: email,
          password: formUserPassword,
          rol: isSuperAdmin ? "ADMIN" : "SUPERVISOR",
          isNewOrg: isSuperAdmin,
          orgName: isSuperAdmin ? (window.prompt("Nombre de la nueva Constructora/Organización:") || "Constructora X") : undefined,
          organizacion_id: currentUser?.organizacionId
        })
      });

      const data = await response.json();

      if (!response.ok) {
        alert("Error creando usuario: " + (data.error || 'Desconocido'));
        return;
      }

      alert("Usuario creado exitosamente: " + formUserNombre);

      const newUser: Usuario = {
        id: data.user?.id || `U-${Date.now()}`,
        nombre: formUserNombre,
        username: formUserUsername,
        password: formUserPassword,
        role: isSuperAdmin ? "ADMIN" : "SUPERVISOR",
        organizacionId: data.organizacion_id || currentUser?.organizacionId
      };

      setUsuarios(prev => [...prev, newUser]);
      setFormUserNombre("");
      setFormUserUsername("");
      setFormUserPassword("");
    } catch (err) {
      console.error(err);
      alert("Ocurrió un error al contactar al servidor.");
    }
  };

  const handleCrearProyecto = (e: FormEvent) => {
    e.preventDefault();
    if (!formProjNombre || !formProjLocalidad || !formProjTipologia || !formProjMetraje || !formProjSupervisor) return;

    const supervisor = usuarios.find(u => u.id === formProjSupervisor);
    if (!supervisor) return;

    const newProj: Proyecto = {
      id: `P-${Date.now()}`,
      nombre: formProjNombre,
      localidad: formProjLocalidad,
      tipologiaId: formProjTipologia,
      metrajeObjetivo: parseFloat(formProjMetraje),
      supervisorId: supervisor.id,
      supervisorNombre: supervisor.nombre
    };

    setProyectos(prev => [...prev, newProj]);
    setFormProjNombre("");
    setFormProjLocalidad("");
    setFormProjTipologia("");
    setFormProjMetraje("");
    setFormProjSupervisor("");
    alert("Proyecto creado correctamente.");
  };

  const handleAddInsumoToRecipe = () => {
    if (!tempInsumoNombre || !tempInsumoCantidad) return;
    const insumoActivo = activos.find(a => a.nombreTecnico === tempInsumoNombre);
    if (!insumoActivo) return;

    const newInsumo: RecetaInsumo = {
      nombreTecnico: tempInsumoNombre,
      cantidadPorUnidad: parseFloat(tempInsumoCantidad),
      unidad: insumoActivo.unidad || "und"
    };

    setFormTipoInsumos(prev => [...prev, newInsumo]);
    setTempInsumoNombre("");
    setTempInsumoCantidad("");
  };

  const handleCrearTipologia = () => {
    if (!formTipoNombre || formTipoInsumos.length === 0) return;

    const newTipologia: TipologiaObra = {
      id: `TIPO-${Date.now()}`,
      nombre: formTipoNombre,
      unidadMedida: formTipoUnidad,
      insumosBase: formTipoInsumos
    };

    setTipologias(prev => [...prev, newTipologia]);
    setFormTipoNombre("");
    setFormTipoUnidad("m2");
    setFormTipoInsumos([]);
    alert("Tipología guardada en la base de datos.");
  };

  // --- Motor de Cálculo Teórico vs Real ---
  const calcularDesviacionProyecto = (proyecto: Proyecto) => {
    const tipologia = tipologias.find(t => t.id === proyecto.tipologiaId);
    if (!tipologia) return [];

    return tipologia.insumosBase.map(insumo => {
      const teorico = insumo.cantidadPorUnidad * proyecto.metrajeObjetivo;
      const consumoReal = timeline
        .filter(t => t.tipoEvento === "Consumo" && t.proyectoDestino === proyecto.nombre && t.activoNombre === insumo.nombreTecnico)
        .reduce((sum, evt) => sum + (evt.cantidad || 0), 0);

      const porcentajeConsumo = teorico > 0 ? (consumoReal / teorico) * 100 : 0;
      const tieneSobreconsumo = porcentajeConsumo > 110;

      return {
        nombre: insumo.nombreTecnico,
        unidad: insumo.unidad,
        teorico,
        real: consumoReal,
        porcentaje: porcentajeConsumo,
        tieneSobreconsumo
      };
    });
  };

  // --- Derived State / Constants ---
  const activosFiltrados = activos.filter(a => filtroFrente === "Todos" || a.frenteDeObra === filtroFrente);
  const totalActivos = activos.length;
  const desplegados = activos.filter(a => a.estado === "En Obra").length;
  const totalAlertas = activos.filter(a => a.cantidadActual !== undefined && a.cantidadMaxima !== undefined && a.cantidadActual < a.cantidadMaxima * 0.2).length;
  const activoSeleccionadoParaSalida = formSalidaActivoId ? activos.find(a => a.id === formSalidaActivoId) : null;

  // --- Pre-renders ---
  if (!isLoaded) return <div className="min-h-screen flex items-center justify-center bg-slate-900 text-white">Cargando...</div>;

  // --- Pantalla de Login ---
  if (!currentUser) {
    return (
      <div className="min-h-screen bg-slate-900 flex items-center justify-center p-4">
        <div className="bg-slate-800 p-8 rounded-xl border border-slate-700 w-full max-w-md shadow-2xl">
          <div className="flex flex-col items-center mb-8">
            <div className="bg-industrial-blue/20 p-4 rounded-full mb-4">
              <Lock className="text-industrial-blue" size={32} />
            </div>
            <h1 className="text-2xl font-bold text-white tracking-tight">ConTech ERP</h1>
            <p className="text-slate-400 text-sm mt-1">Santuario Digital - Portal de Acceso</p>
          </div>
          
          <form onSubmit={handleLogin} className="space-y-5">
            {loginError && (
              <div className="bg-safety-orange/10 border border-safety-orange/50 text-safety-orange p-3 rounded text-sm text-center">
                {loginError}
              </div>
            )}
            <div>
              <label className="block text-xs font-medium text-slate-400 mb-1">Usuario</label>
              <input 
                type="text" 
                value={loginUsername}
                onChange={(e) => setLoginUsername(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-3 text-white focus:outline-none focus:border-industrial-blue focus:ring-1 focus:ring-industrial-blue transition-colors"
                required
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-400 mb-1">Contraseña</label>
              <input 
                type="password" 
                value={loginPassword}
                onChange={(e) => setLoginPassword(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-3 text-white focus:outline-none focus:border-industrial-blue focus:ring-1 focus:ring-industrial-blue transition-colors"
                required
              />
            </div>
            <button 
              type="submit"
              className="w-full py-3 bg-industrial-blue hover:bg-blue-700 rounded-lg font-bold text-white transition-colors flex justify-center items-center"
            >
              Iniciar Sesión
            </button>
          </form>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-900 font-sans text-slate-200">
      <nav className="bg-slate-800 border-b border-slate-700 sticky top-0 z-50 shadow-md">
        <div className="max-w-7xl mx-auto px-4 h-16 flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="bg-industrial-blue p-2 rounded-lg">
              <HardHat className="text-white" size={20} />
            </div>
            <span className="font-bold text-lg text-white tracking-tight">ConTech ERP</span>
          </div>
          
          <div className="flex flex-1 justify-center space-x-1 md:space-x-2 px-4 overflow-x-auto">
            {currentUser.role !== 'SUPERADMIN' && (
              <>
                <button 
                  onClick={() => setMainView("Inventario")}
                  className={`flex-none px-4 py-2 text-sm font-medium rounded-md transition-colors flex items-center justify-center ${mainView === "Inventario" ? 'bg-slate-700 text-white shadow' : 'text-slate-400 hover:text-slate-200'}`}
                >
                  <ListTodo size={16} className="mr-2" />
                  Operación
                </button>
                <button 
                  onClick={() => setMainView("Rendimientos")}
                  className={`flex-none px-4 py-2 text-sm font-medium rounded-md transition-colors flex items-center justify-center ${mainView === "Rendimientos" ? 'bg-slate-700 text-white shadow' : 'text-slate-400 hover:text-slate-200'}`}
                >
                  <BarChart3 size={16} className="mr-2" />
                  Rendimientos
                </button>
              </>
            )}
            
            {currentUser.role === 'SUPERADMIN' && (
              <button 
                onClick={() => setMainView("SuperAdmin")}
                className={`flex-none px-4 py-2 text-sm font-medium rounded-md transition-colors flex items-center justify-center ${mainView === "SuperAdmin" ? 'bg-indigo-600 text-white shadow' : 'text-slate-400 hover:text-slate-200'}`}
              >
                <Settings size={16} className="mr-2" />
                Panel SaaS
              </button>
            )}

            {(currentUser.role === "ADMIN" || currentUser.role === "SUPERADMIN") && (
              <button 
                onClick={() => setMainView("Config")}
                className={`flex-none px-4 py-2 text-sm font-medium rounded-md transition-colors flex items-center justify-center ${mainView === "Config" ? 'bg-industrial-blue text-white shadow' : 'text-slate-400 hover:text-slate-200'}`}
              >
                <Settings size={16} className="mr-2" />
                Admin
              </button>
            )}
          </div>
          
          <div className="hidden md:flex items-center space-x-4">
            {offlineQueue.length > 0 && (
              <div className="flex items-center space-x-2 bg-slate-700 px-3 py-1 rounded-full border border-safety-orange/50">
                <span className="relative flex h-3 w-3">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-safety-orange opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-3 w-3 bg-safety-orange"></span>
                </span>
                <span className="text-xs text-safety-orange font-medium">
                  {offlineQueue.length} Pendientes
                </span>
              </div>
            )}
            
            <div className={`flex items-center space-x-1 px-3 py-1 rounded-full text-xs font-semibold ${isOnline ? 'bg-green-900/50 text-green-400' : 'bg-red-900/50 text-red-400'}`}>
              {isOnline ? <Wifi size={14} /> : <WifiOff size={14} />}
            </div>
            
            {/* User Dropdown / Logout */}
            <div className="flex items-center pl-4 border-l border-slate-700">
              <div className="text-right mr-3 hidden lg:block">
                <p className="text-sm font-bold text-white">{currentUser.nombre}</p>
                <p className="text-xs text-slate-400">{currentUser.role}</p>
              </div>
              <button onClick={handleLogout} className="p-2 bg-slate-900 hover:bg-slate-700 text-slate-300 rounded-lg transition-colors border border-slate-700" title="Cerrar Sesión">
                <LogOut size={18} />
              </button>
            </div>
          </div>
        </div>
      </nav>

      <main className="max-w-7xl mx-auto p-4 space-y-8 animate-in fade-in duration-300">
        
        {mainView === "Config" && (currentUser.role === "ADMIN" || currentUser.role === "SUPERADMIN") && (
          /* =========================================
             VISTA: CONFIGURACIÓN ERP (ADMIN)
             ========================================= */
          <div className="space-y-6">
            <div>
              <h2 className="text-2xl font-bold text-white mb-2">Panel de Administración ERP</h2>
              <p className="text-slate-400 text-sm">Gestión de credenciales, tipologías (recetas de obra) y creación de proyectos.</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              {/* Form Crear Usuario */}
              <div className="bg-slate-800 p-6 rounded-xl border border-slate-700">
                <h3 className="text-lg font-bold text-white mb-4 flex items-center border-b border-slate-700 pb-2">
                  <UserPlus className="mr-2 text-industrial-blue" size={20} />
                  Crear Nuevo Supervisor
                </h3>
                <form onSubmit={handleCrearUsuario} className="space-y-4">
                  <div>
                    <label className="block text-xs font-medium text-slate-400 mb-1">Nombre Completo</label>
                    <input 
                      type="text" value={formUserNombre} onChange={(e) => setFormUserNombre(e.target.value)} required
                      className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-white focus:border-industrial-blue focus:ring-1 focus:ring-industrial-blue"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-medium text-slate-400 mb-1">Nombre de Usuario (Login)</label>
                    <input 
                      type="text" value={formUserUsername} onChange={(e) => setFormUserUsername(e.target.value)} required
                      className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-white focus:border-industrial-blue focus:ring-1 focus:ring-industrial-blue"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-medium text-slate-400 mb-1">Contraseña</label>
                    <input 
                      type="password" value={formUserPassword} onChange={(e) => setFormUserPassword(e.target.value)} required
                      className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-white focus:border-industrial-blue focus:ring-1 focus:ring-industrial-blue"
                    />
                  </div>
                  <button type="submit" className="w-full py-3 bg-industrial-blue hover:bg-blue-700 rounded-lg font-bold text-white transition-colors">
                    Registrar Supervisor
                  </button>
                </form>
                
                <div className="mt-6">
                  <h4 className="text-sm font-bold text-slate-300 mb-2">Supervisores Registrados</h4>
                  <ul className="space-y-2 max-h-40 overflow-y-auto">
                    {usuarios.filter(u => u.role === "SUPERVISOR").map(u => (
                      <li key={u.id} className="bg-slate-900 p-2 rounded border border-slate-700 text-sm flex justify-between">
                        <span className="text-white">{u.nombre}</span>
                        <span className="text-slate-500">@{u.username}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>

              {/* Form Crear Proyecto */}
              <div className="bg-slate-800 p-6 rounded-xl border border-slate-700">
                <h3 className="text-lg font-bold text-white mb-4 flex items-center border-b border-slate-700 pb-2">
                  <FolderPlus className="mr-2 text-emerald-500" size={20} />
                  Crear Nuevo Proyecto
                </h3>
                <form onSubmit={handleCrearProyecto} className="space-y-4">
                  <div>
                    <label className="block text-xs font-medium text-slate-400 mb-1">Nombre del Proyecto</label>
                    <input 
                      type="text" value={formProjNombre} onChange={(e) => setFormProjNombre(e.target.value)} required
                      className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-white focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500"
                    />
                  </div>
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="block text-xs font-medium text-slate-400 mb-1">Localidad</label>
                      <input 
                        type="text" value={formProjLocalidad} onChange={(e) => setFormProjLocalidad(e.target.value)} required
                        className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-white focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500"
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-medium text-slate-400 mb-1">Supervisor a Cargo</label>
                      <select 
                        value={formProjSupervisor} onChange={(e) => setFormProjSupervisor(e.target.value)} required
                        className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-white appearance-none focus:border-emerald-500"
                      >
                        <option value="">Seleccionar...</option>
                        {usuarios.filter(u => u.role === "SUPERVISOR").map(u => (
                          <option key={u.id} value={u.id}>{u.nombre}</option>
                        ))}
                      </select>
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="block text-xs font-medium text-slate-400 mb-1">Tipología de Obra</label>
                      <select 
                        value={formProjTipologia} onChange={(e) => setFormProjTipologia(e.target.value)} required
                        className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-white appearance-none focus:border-emerald-500"
                      >
                        <option value="">Seleccionar...</option>
                        {tipologias.map(t => (
                          <option key={t.id} value={t.id}>{t.nombre}</option>
                        ))}
                      </select>
                    </div>
                    <div>
                      <label className="block text-xs font-medium text-slate-400 mb-1">Metraje / Unidades</label>
                      <input 
                        type="number" min="1" step="any" value={formProjMetraje} onChange={(e) => setFormProjMetraje(e.target.value)} required
                        className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-white focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500"
                      />
                    </div>
                  </div>
                  <button type="submit" className="w-full py-3 bg-emerald-600 hover:bg-emerald-700 rounded-lg font-bold text-white transition-colors">
                    Registrar Proyecto
                  </button>
                </form>
              </div>

              {/* Form Crear Tipología (Ocupa ambas columnas en grid-cols-2) */}
              <div className="bg-slate-800 p-6 rounded-xl border border-slate-700 md:col-span-2 shadow-[0_0_15px_rgba(245,158,11,0.05)]">
                <h3 className="text-lg font-bold text-white mb-4 flex items-center border-b border-slate-700 pb-2">
                  <HardHat className="mr-2 text-amber-500" size={20} />
                  Crear Nueva Tipología de Obra (Receta Base)
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  {/* Left: Info Básica */}
                  <div className="space-y-4">
                    <div>
                      <label className="block text-xs font-medium text-slate-400 mb-1">Nombre de la Tipología</label>
                      <input 
                        type="text" value={formTipoNombre} onChange={(e) => setFormTipoNombre(e.target.value)}
                        className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-white focus:border-amber-500 focus:ring-1 focus:ring-amber-500 transition-colors"
                        placeholder="Ej: Muro de Ladrillo"
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-medium text-slate-400 mb-1">Unidad de Medida Principal</label>
                      <select 
                        value={formTipoUnidad} onChange={(e) => setFormTipoUnidad(e.target.value)}
                        className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-white appearance-none focus:border-amber-500 focus:ring-1 focus:ring-amber-500 transition-colors"
                      >
                        <option value="m2">Metros Cuadrados (m2)</option>
                        <option value="ml">Metros Lineales (ml)</option>
                        <option value="m3">Metros Cúbicos (m3)</option>
                        <option value="unidad">Unidad / Pieza</option>
                      </select>
                    </div>
                  </div>
                  
                  {/* Center: Agregar Insumo a la Receta */}
                  <div className="space-y-4 border-t md:border-t-0 md:border-l border-slate-700 pt-4 md:pt-0 md:pl-6">
                    <h4 className="text-sm font-bold text-slate-300">Añadir Insumo a la Receta</h4>
                    <div>
                      <label className="block text-xs font-medium text-slate-400 mb-1">Insumo Requerido</label>
                      <select 
                        value={tempInsumoNombre} onChange={(e) => setTempInsumoNombre(e.target.value)}
                        className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-white appearance-none focus:border-amber-500 transition-colors"
                      >
                        <option value="">Seleccionar Insumo de Bodega...</option>
                        {activos.filter(a => a.tipo === "Insumo Consumible").map(a => (
                          <option key={a.id} value={a.nombreTecnico}>{a.nombreTecnico} ({a.unidad})</option>
                        ))}
                      </select>
                    </div>
                    <div>
                      <label className="block text-xs font-medium text-slate-400 mb-1">Cantidad necesaria por cada {formTipoUnidad}</label>
                      <div className="flex space-x-2">
                        <input 
                          type="number" min="0.01" step="any" value={tempInsumoCantidad} onChange={(e) => setTempInsumoCantidad(e.target.value)}
                          className="flex-1 bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-white focus:border-amber-500 transition-colors"
                          placeholder="Ej: 2.5"
                        />
                        <button 
                          type="button" 
                          onClick={handleAddInsumoToRecipe}
                          className="px-4 py-2 bg-slate-700 hover:bg-slate-600 text-white rounded-lg font-bold transition-colors flex items-center shadow-md active:scale-95"
                        >
                          <PlusCircle size={18} />
                        </button>
                      </div>
                    </div>
                  </div>

                  {/* Right: Resumen de la Receta */}
                  <div className="border-t md:border-t-0 md:border-l border-slate-700 pt-4 md:pt-0 md:pl-6 flex flex-col h-full min-h-[200px]">
                    <h4 className="text-sm font-bold text-slate-300 mb-2 flex justify-between">
                      Resumen de Receta
                      <span className="bg-slate-700 px-2 py-0.5 rounded text-xs">{formTipoInsumos.length} items</span>
                    </h4>
                    
                    <ul className="flex-1 space-y-2 overflow-y-auto mb-4 bg-slate-900/50 p-2 rounded-lg border border-slate-700/50">
                      {formTipoInsumos.length === 0 ? (
                        <li className="text-xs text-slate-500 text-center py-6">Selecciona un insumo y cantidad para añadirlo a la receta.</li>
                      ) : (
                        formTipoInsumos.map((ins, idx) => (
                          <li key={idx} className="text-xs text-slate-300 flex justify-between bg-slate-800 p-2 rounded border border-slate-700">
                            <span className="truncate mr-2 font-medium">{ins.nombreTecnico}</span>
                            <span className="font-bold text-amber-500 whitespace-nowrap">{ins.cantidadPorUnidad} {ins.unidad}</span>
                          </li>
                        ))
                      )}
                    </ul>
                    
                    <button 
                      type="button" 
                      onClick={handleCrearTipologia}
                      disabled={!formTipoNombre || formTipoInsumos.length === 0}
                      className="w-full py-3 bg-amber-600 hover:bg-amber-700 disabled:opacity-50 disabled:cursor-not-allowed rounded-lg font-bold text-white transition-all active:scale-95 mt-auto shadow-lg shadow-amber-900/20"
                    >
                      Guardar Tipología
                    </button>
                  </div>
                </div>
              </div>

            </div>
          </div>
        )}

        {mainView === "Rendimientos" && (
          /* =========================================
             VISTA: RENDIMIENTOS (PROYECTOS)
             ========================================= */
          <div className="space-y-6">
            <div>
              <h2 className="text-2xl font-bold text-white mb-2">Panel de Rendimientos de Obra</h2>
              <p className="text-slate-400 text-sm">Control de desviación entre consumo teórico basado en tipología y despachos reales.</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {proyectos.map(proyecto => {
                const tipologia = tipologias.find(t => t.id === proyecto.tipologiaId);
                const rendimientos = calcularDesviacionProyecto(proyecto);
                const tieneAlertas = rendimientos.some(r => r.tieneSobreconsumo);

                return (
                  <div key={proyecto.id} className={`bg-slate-800 rounded-xl overflow-hidden border ${tieneAlertas ? 'border-safety-orange/50 shadow-[0_0_15px_rgba(255,103,0,0.1)]' : 'border-slate-700'} flex flex-col`}>
                    <div className="p-5 border-b border-slate-700 bg-slate-800/50 flex justify-between items-start">
                      <div>
                        <h3 className="font-bold text-lg text-white">{proyecto.nombre}</h3>
                        <p className="text-sm text-slate-400 mt-1">
                          Sup: {proyecto.supervisorNombre} | Loc: {proyecto.localidad}
                        </p>
                      </div>
                      <div className="text-right">
                        <span className="inline-block px-2.5 py-1 rounded bg-slate-700 text-xs font-medium text-slate-300 mb-1">
                          {tipologia?.nombre}
                        </span>
                        <p className="text-xs text-slate-500">
                          Objetivo: <span className="font-bold text-white">{proyecto.metrajeObjetivo} {tipologia?.unidadMedida}</span>
                        </p>
                      </div>
                    </div>
                    
                    <div className="p-5 space-y-6 flex-grow">
                      <h4 className="text-sm font-semibold text-slate-300 border-b border-slate-700 pb-2">Progreso de Consumo de Insumos</h4>
                      
                      {rendimientos.map((rend, idx) => (
                        <div key={idx} className="space-y-2">
                          <div className="flex justify-between text-sm">
                            <span className="font-medium text-slate-200">{rend.nombre}</span>
                            <span className="text-slate-400">
                              Real: <strong className={rend.tieneSobreconsumo ? "text-safety-orange" : "text-white"}>{rend.real}</strong> / Teórico: {rend.teorico} {rend.unidad}
                            </span>
                          </div>
                          
                          <div className="w-full bg-slate-900 rounded-full h-3 overflow-hidden border border-slate-700">
                            <div 
                              className={`h-full rounded-full transition-all duration-700 ${rend.tieneSobreconsumo ? 'bg-safety-orange' : 'bg-industrial-blue'}`}
                              style={{ width: `${Math.min(100, rend.porcentaje)}%` }}
                            ></div>
                          </div>
                          
                          <div className="flex justify-between items-center text-xs">
                            <span className="text-slate-500">{rend.porcentaje.toFixed(1)}% Consumido</span>
                            {rend.tieneSobreconsumo && (
                              <span className="text-safety-orange font-bold flex items-center bg-safety-orange/10 px-2 py-0.5 rounded">
                                <AlertTriangle size={12} className="mr-1" /> ALERTA: SOBRECONSUMO
                              </span>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                );
              })}
              {proyectos.length === 0 && (
                <div className="col-span-1 md:col-span-2 text-center py-12 bg-slate-800 rounded-xl border border-slate-700">
                  <p className="text-slate-400">No hay proyectos registrados aún.</p>
                </div>
              )}
            </div>
          </div>
        )}

        {mainView === "Inventario" && (
          /* =========================================
             VISTA: INVENTARIO FÍSICO
             ========================================= */
          <>
            <section className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="bg-slate-800 p-6 rounded-xl border border-slate-700 flex items-center justify-between">
                <div>
                  <p className="text-slate-400 text-sm font-medium">Total Registros</p>
                  <p className="text-3xl font-bold text-white mt-1">{totalActivos}</p>
                </div>
                <PackageSearch className="text-industrial-blue opacity-80" size={40} />
              </div>
              <div className="bg-slate-800 p-6 rounded-xl border border-slate-700 flex items-center justify-between">
                <div>
                  <p className="text-slate-400 text-sm font-medium">Equipos en Obra</p>
                  <p className="text-3xl font-bold text-white mt-1">{desplegados}</p>
                </div>
                <MapPin className="text-emerald-500 opacity-80" size={40} />
              </div>
              <div className={`bg-slate-800 p-6 rounded-xl flex items-center justify-between relative overflow-hidden ${totalAlertas > 0 ? 'border border-safety-orange/30' : 'border border-slate-700'}`}>
                {totalAlertas > 0 && <div className="absolute top-0 left-0 w-1 h-full bg-safety-orange"></div>}
                <div>
                  <p className="text-slate-400 text-sm font-medium">Alertas de Inventario</p>
                  <p className={`text-3xl font-bold mt-1 ${totalAlertas > 0 ? 'text-safety-orange' : 'text-white'}`}>{totalAlertas}</p>
                </div>
                <AlertTriangle className={`${totalAlertas > 0 ? 'text-safety-orange' : 'text-slate-500'} opacity-80`} size={40} />
              </div>
            </section>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
              
              <div className="lg:col-span-2 space-y-6">
                <div className="flex items-center justify-between bg-slate-800 p-2 rounded-lg border border-slate-700 overflow-x-auto">
                  <span className="text-sm text-slate-400 px-3 whitespace-nowrap">Frente de Obra:</span>
                  <div className="flex space-x-2">
                    {["Todos", "Norte", "Sur", "Centro"].map(frente => (
                      <button
                        key={frente}
                        onClick={() => setFiltroFrente(frente)}
                        className={`px-4 py-1.5 rounded-md text-sm font-medium transition-colors ${
                          filtroFrente === frente 
                            ? 'bg-industrial-blue text-white' 
                            : 'text-slate-300 hover:bg-slate-700'
                        }`}
                      >
                        {frente}
                      </button>
                    ))}
                  </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  {activosFiltrados.map((activo) => {
                    const esInsumo = activo.tipo === "Insumo Consumible";
                    let porcentajeStock = 0;
                    let requiereReabastecimiento = false;
                    
                    if (esInsumo && activo.cantidadMaxima) {
                      porcentajeStock = (activo.cantidadActual! / activo.cantidadMaxima) * 100;
                      requiereReabastecimiento = porcentajeStock < 20;
                    }

                    return (
                    <div key={activo.id} className="bg-slate-800 rounded-xl overflow-hidden border border-slate-700 hover:border-slate-500 transition-all group flex flex-col">
                      <div className="h-40 w-full relative bg-slate-900 shrink-0">
                        <img src={activo.imagen} alt={activo.nombreTecnico} className="w-full h-full object-cover opacity-80 group-hover:opacity-100 transition-opacity" />
                        <div className="absolute top-2 right-2">
                          <span className={`px-2.5 py-1 rounded-full text-xs font-bold uppercase tracking-wider shadow-lg backdrop-blur-sm
                            ${esInsumo ? 'bg-slate-700/90 text-white border border-slate-500' :
                              activo.estado === 'En Obra' ? 'bg-emerald-500/90 text-white' : 
                              activo.estado === 'Bodega' ? 'bg-slate-600/90 text-white' : 
                              'bg-safety-orange/90 text-white'}`}>
                            {esInsumo ? 'Insumo' : activo.estado}
                          </span>
                        </div>
                      </div>
                      
                      <div className="p-4 flex flex-col flex-grow">
                        <h3 className="font-bold text-lg text-white truncate">{activo.nombreTecnico}</h3>
                        <div className="flex items-center text-slate-400 text-sm mt-2">
                          <MapPin size={14} className="mr-1 shrink-0" />
                          <span className="truncate">{activo.ubicacion}</span>
                        </div>
                        
                        {esInsumo && (
                          <div className="mt-4 bg-slate-900/50 p-3 rounded-lg border border-slate-700/50">
                            <div className="flex justify-between text-xs mb-1 font-medium">
                              <span className={requiereReabastecimiento ? "text-safety-orange" : "text-slate-300"}>
                                Stock Disponible
                              </span>
                              <span className={requiereReabastecimiento ? "text-safety-orange" : "text-white"}>
                                {activo.cantidadActual} / {activo.cantidadMaxima} {activo.unidad}
                              </span>
                            </div>
                            <div className="w-full bg-slate-700 rounded-full h-2 overflow-hidden">
                              <div 
                                className={`h-2 rounded-full transition-all duration-500 ${requiereReabastecimiento ? "bg-safety-orange" : "bg-industrial-blue"}`}
                                style={{ width: `${Math.max(0, Math.min(100, porcentajeStock))}%` }}
                              ></div>
                            </div>
                            {requiereReabastecimiento && (
                              <p className="text-[10px] text-safety-orange mt-1 flex items-center">
                                <AlertTriangle size={10} className="mr-1" /> Reabastecimiento sugerido
                              </p>
                            )}
                          </div>
                        )}

                        <div className="mt-auto pt-4 text-xs text-slate-500 flex justify-between">
                          <span>ID: {activo.id}</span>
                          {!esInsumo && <span>Frente: {activo.frenteDeObra}</span>}
                        </div>
                      </div>
                    </div>
                  )})}
                </div>
              </div>

              {/* Sidebar Area */}
              <div className="space-y-6">
                
                <div className="bg-slate-800 p-1 rounded-xl border border-slate-700 flex">
                  <button 
                    onClick={() => setActiveTab("Salida")}
                    className={`flex-1 py-2 text-sm font-medium rounded-lg flex justify-center items-center transition-colors ${activeTab === "Salida" ? 'bg-industrial-blue text-white shadow' : 'text-slate-400 hover:text-slate-200'}`}
                  >
                    <ArrowRightLeft size={16} className="mr-2" />
                    Salida / Despliegue
                  </button>
                  <button 
                    onClick={() => setActiveTab("Entrada")}
                    className={`flex-1 py-2 text-sm font-medium rounded-lg flex justify-center items-center transition-colors ${activeTab === "Entrada" ? 'bg-emerald-600 text-white shadow' : 'text-slate-400 hover:text-slate-200'}`}
                  >
                    <ArrowDownToLine size={16} className="mr-2" />
                    Abastecimiento
                  </button>
                </div>

                {activeTab === "Salida" && (
                  <div className="bg-slate-800 p-6 rounded-xl border border-industrial-blue shadow-[0_0_15px_rgba(29,78,216,0.15)] animate-in fade-in zoom-in-95 duration-200">
                    <h2 className="text-lg font-bold text-white mb-4 flex items-center border-b border-slate-700 pb-2">
                      <PackageSearch className="mr-2 text-industrial-blue" size={20} />
                      Reportar Salida
                    </h2>
                    <form onSubmit={handleRegistrarSalida} className="space-y-4">
                      <div>
                        <label className="block text-xs font-medium text-slate-400 mb-1">Activo / Insumo</label>
                        <select 
                          value={formSalidaActivoId}
                          onChange={(e) => setFormSalidaActivoId(e.target.value)}
                          className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-white focus:outline-none focus:border-industrial-blue focus:ring-1 focus:ring-industrial-blue transition-colors appearance-none"
                          required
                        >
                          <option value="">Selecciona un item...</option>
                          <optgroup label="Equipos en Bodega">
                            {activos.filter(a => a.tipo === "Activo Fijo" && a.estado === "Bodega").map(a => (
                              <option key={a.id} value={a.id}>{a.id} - {a.nombreTecnico}</option>
                            ))}
                          </optgroup>
                          <optgroup label="Insumos Disponibles">
                            {activos.filter(a => a.tipo === "Insumo Consumible" && (a.cantidadActual || 0) > 0).map(a => (
                              <option key={a.id} value={a.id}>{a.nombreTecnico} (Disp: {a.cantidadActual} {a.unidad})</option>
                            ))}
                          </optgroup>
                        </select>
                      </div>

                      {activoSeleccionadoParaSalida?.tipo === "Insumo Consumible" && (
                        <div>
                          <label className="block text-xs font-medium text-slate-400 mb-1">Cantidad a Retirar ({activoSeleccionadoParaSalida.unidad})</label>
                          <input 
                            type="number"
                            min="0.1"
                            step="any"
                            max={activoSeleccionadoParaSalida.cantidadActual}
                            value={formSalidaCantidad}
                            onChange={(e) => setFormSalidaCantidad(e.target.value)}
                            className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-white focus:outline-none focus:border-industrial-blue focus:ring-1 focus:ring-industrial-blue transition-colors"
                            placeholder={`Máximo: ${activoSeleccionadoParaSalida.cantidadActual}`}
                            required
                          />
                        </div>
                      )}
                      
                      <div>
                        <label className="block text-xs font-medium text-slate-400 mb-1">Proyecto Destino</label>
                        <select 
                          value={formSalidaProyectoId}
                          onChange={(e) => setFormSalidaProyectoId(e.target.value)}
                          className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-white focus:outline-none focus:border-industrial-blue focus:ring-1 focus:ring-industrial-blue transition-colors appearance-none"
                          required
                        >
                          <option value="">Selecciona proyecto...</option>
                          {proyectos.map(p => (
                            <option key={p.id} value={p.id}>{p.nombre} ({p.localidad})</option>
                          ))}
                        </select>
                      </div>

                      <div>
                        <label className="block text-xs font-medium text-slate-400 mb-1">Supervisor Responsable (Logueado)</label>
                        <input 
                          type="text" 
                          value={currentUser.nombre}
                          readOnly
                          className="w-full bg-slate-900/50 border border-slate-700 rounded-lg px-4 py-2.5 text-slate-400 font-medium cursor-not-allowed"
                        />
                      </div>

                      <div>
                        <label className="block text-xs font-medium text-slate-400 mb-1">Nota / Desafío a Resolver</label>
                        <textarea 
                          value={formSalidaDesafio}
                          onChange={(e) => setFormSalidaDesafio(e.target.value)}
                          className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-white focus:outline-none focus:border-industrial-blue focus:ring-1 focus:ring-industrial-blue transition-colors resize-none h-20"
                          placeholder="Ej: Necesidad de material para cimentación..."
                          required
                        ></textarea>
                      </div>

                      <button 
                        type="submit" 
                        className={`w-full py-3 rounded-lg font-bold text-white shadow-lg transition-transform active:scale-95 flex justify-center items-center ${
                          !isOnline ? 'bg-safety-orange hover:bg-orange-600' : 'bg-industrial-blue hover:bg-blue-700'
                        }`}
                      >
                        {isOnline ? "Registrar Salida" : "Guardar Offline"}
                        {!isOnline && <CloudUpload size={18} className="ml-2" />}
                      </button>
                    </form>
                  </div>
                )}

                {activeTab === "Entrada" && (
                  <div className="bg-slate-800 p-6 rounded-xl border border-emerald-600/50 shadow-[0_0_15px_rgba(5,150,105,0.1)] animate-in fade-in zoom-in-95 duration-200">
                    <h2 className="text-lg font-bold text-white mb-4 flex items-center border-b border-slate-700 pb-2">
                      <Box className="mr-2 text-emerald-500" size={20} />
                      Entrada de Material
                    </h2>
                    <form onSubmit={handleRegistrarEntrada} className="space-y-4">
                      <div>
                        <label className="block text-xs font-medium text-slate-400 mb-1">Nombre del Insumo</label>
                        <input 
                          type="text"
                          list="insumos-list"
                          value={formEntradaNombre}
                          onChange={(e) => setFormEntradaNombre(e.target.value)}
                          className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-white focus:outline-none focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500 transition-colors"
                          placeholder="Ej: Arena fina, Clavos..."
                          required
                        />
                        <datalist id="insumos-list">
                          {activos.filter(a => a.tipo === "Insumo Consumible").map(a => (
                            <option key={a.id} value={a.nombreTecnico} />
                          ))}
                        </datalist>
                      </div>

                      <div className="flex space-x-4">
                        <div className="flex-1">
                          <label className="block text-xs font-medium text-slate-400 mb-1">Cantidad</label>
                          <input 
                            type="number"
                            min="0.1"
                            step="any"
                            value={formEntradaCantidad}
                            onChange={(e) => setFormEntradaCantidad(e.target.value)}
                            className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-white focus:outline-none focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500 transition-colors"
                            required
                          />
                        </div>
                        <div className="w-1/3">
                          <label className="block text-xs font-medium text-slate-400 mb-1">Unidad</label>
                          <select 
                            value={formEntradaUnidad}
                            onChange={(e) => setFormEntradaUnidad(e.target.value)}
                            className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-white focus:outline-none focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500 transition-colors appearance-none"
                          >
                            <option value="sacos">Sacos</option>
                            <option value="kg">Kg</option>
                            <option value="m3">m³</option>
                            <option value="unidades">Und</option>
                            <option value="litros">Litros</option>
                          </select>
                        </div>
                      </div>

                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div>
                          <label className="block text-xs font-medium text-slate-400 mb-1">Proveedor (Opcional)</label>
                          <input 
                            type="text"
                            value={formEntradaProveedor}
                            onChange={(e) => setFormEntradaProveedor(e.target.value)}
                            className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-white focus:outline-none focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500 transition-colors"
                          />
                        </div>
                        <div>
                          <label className="block text-xs font-medium text-slate-400 mb-1">Responsable de Recepción</label>
                          <input 
                            type="text" 
                            value={currentUser.nombre}
                            readOnly
                            className="w-full bg-slate-900/50 border border-slate-700 rounded-lg px-4 py-2.5 text-slate-400 font-medium cursor-not-allowed"
                          />
                        </div>
                      </div>

                      <button 
                        type="submit" 
                        className={`w-full py-3 rounded-lg font-bold text-white shadow-lg transition-transform active:scale-95 flex justify-center items-center ${
                          !isOnline ? 'bg-safety-orange hover:bg-orange-600' : 'bg-emerald-600 hover:bg-emerald-700'
                        }`}
                      >
                        {isOnline ? "Registrar Entrada" : "Guardar Offline"}
                      </button>
                    </form>
                  </div>
                )}

                {/* Timeline Module */}
                <div className="bg-slate-800 p-6 rounded-xl border border-slate-700">
                  <h2 className="text-lg font-bold text-white mb-6 flex items-center border-b border-slate-700 pb-2">
                    <Clock className="mr-2 text-industrial-blue" size={20} />
                    Historia de Soluciones
                  </h2>
                  
                  <div className="space-y-6 relative before:absolute before:inset-0 before:ml-5 before:-translate-x-px md:before:mx-auto md:before:translate-x-0 before:h-full before:w-0.5 before:bg-gradient-to-b before:from-transparent before:via-slate-700 before:to-transparent">
                    {timeline.map((event) => {
                      const isIngreso = event.tipoEvento === "Ingreso";
                      const isConsumo = event.tipoEvento === "Consumo";

                      return (
                      <div key={event.id} className="relative flex items-center justify-between md:justify-normal md:odd:flex-row-reverse group is-active">
                        <div className={`flex items-center justify-center w-10 h-10 rounded-full border-4 border-slate-800 text-white shadow shrink-0 md:order-1 md:group-odd:-translate-x-1/2 md:group-even:translate-x-1/2 z-10 
                          ${isIngreso ? 'bg-emerald-500' : isConsumo ? 'bg-amber-500' : 'bg-industrial-blue'}`}>
                          {isIngreso ? <ArrowDownToLine size={16} /> : isConsumo ? <PackageSearch size={16} /> : <CheckCircle2 size={16} />}
                        </div>
                        
                        <div className={`w-[calc(100%-4rem)] md:w-[calc(50%-2.5rem)] bg-slate-900/50 p-4 rounded border transition-colors
                          ${isIngreso ? 'border-emerald-900/50 hover:border-emerald-500/50' : 
                            isConsumo ? 'border-amber-900/50 hover:border-amber-500/50' : 
                            'border-slate-700/50 hover:border-industrial-blue/50'}`}>
                          
                          <div className="flex items-center justify-between mb-1">
                            <span className="font-bold text-slate-200 text-sm">
                              {isIngreso ? `Entrada: ${event.activoNombre}` : event.activoNombre}
                            </span>
                            <span className="text-xs text-slate-500">{new Date(event.fecha).toLocaleDateString()}</span>
                          </div>
                          
                          {isIngreso && (
                            <p className="text-xs text-emerald-400 mb-2">
                              Ingreso de {event.cantidad} {event.unidad} por {event.usuarioOperador}
                            </p>
                          )}

                          {isConsumo && (
                            <>
                              <p className="text-xs text-slate-400 mb-1">Despacho de: <span className="text-amber-400 font-medium">{event.cantidad} {event.unidad}</span></p>
                              <p className="text-xs text-slate-400 mb-1">Para obra: <span className="text-slate-300">{event.proyectoDestino}</span></p>
                              <p className="text-xs text-slate-500 mb-2">Sup. Responsable: <span className="text-slate-400">{event.usuarioOperador}</span></p>
                            </>
                          )}

                          {!isIngreso && !isConsumo && (
                            <p className="text-xs text-slate-400 mb-2">Movido a: <span className="text-slate-300">{event.proyectoDestino}</span> por {event.usuarioOperador}</p>
                          )}

                          {(event.desafioTecnico) && (
                            <div className={`bg-slate-800/80 p-2 rounded text-xs border-l-2 
                              ${isIngreso ? 'border-emerald-500' : isConsumo ? 'border-amber-500' : 'border-industrial-blue'}`}>
                              <p className="text-slate-300 italic">"{event.desafioTecnico}"</p>
                            </div>
                          )}

                        </div>
                      </div>
                    )})}
                    {timeline.length === 0 && (
                      <p className="text-center text-slate-500 text-sm py-4 relative z-10">No hay movimientos recientes.</p>
                    )}
                  </div>
                </div>

              </div>
            </div>
          </>
        )}
      
        {mainView === "SuperAdmin" && currentUser.role === "SUPERADMIN" && (
          <div className="relative -m-4 p-8 min-h-[calc(100vh-64px)] bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-indigo-900/40 via-slate-900 to-black fade-in">
            <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500"></div>
            
            <div className="max-w-6xl mx-auto space-y-8">
              <div className="flex justify-between items-center bg-slate-900/50 p-6 rounded-2xl border border-indigo-500/20 backdrop-blur-sm shadow-2xl">
                  <div>
                    <h2 className="text-3xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-indigo-400 to-purple-400 flex items-center gap-3">
                        <span className="p-2 bg-indigo-500/20 text-indigo-400 rounded-xl shadow-inner">⚡</span>
                        ConTech Central SaaS
                    </h2>
                    <p className="text-slate-400 mt-2 text-sm">Centro de control global de constructoras y suscripciones</p>
                  </div>
                  <div className="text-right">
                    <span className="px-4 py-2 bg-indigo-500/10 text-indigo-300 rounded-full text-sm font-bold border border-indigo-500/30 shadow-[0_0_15px_rgba(99,102,241,0.2)]">
                        Empresas Activas: <span className="text-white ml-1">{organizaciones.length}</span>
                    </span>
                  </div>
              </div>
              
              <div className="grid grid-cols-1 xl:grid-cols-3 gap-8">
                
                {/* Formulario de Nueva Empresa */}
                <div className="xl:col-span-1 bg-slate-900/80 border border-slate-700/50 p-6 rounded-2xl shadow-[0_8px_30px_rgb(0,0,0,0.5)] backdrop-blur-sm relative overflow-hidden">
                  <div className="absolute top-0 right-0 w-32 h-32 bg-indigo-500/10 rounded-full blur-3xl -mr-10 -mt-10"></div>
                  
                  <h3 className="text-lg font-extrabold text-white mb-6 flex items-center gap-2 border-b border-slate-700/50 pb-4">
                    <span className="p-2 bg-indigo-500/20 text-indigo-400 rounded-lg">🏢</span>
                    Registrar Constructora
                  </h3>
                  
                  <form onSubmit={handleCrearEmpresa} className="space-y-4 relative z-10">
                    <div>
                      <label className="block text-[11px] font-bold text-slate-400 mb-1 tracking-wider">NOMBRE DE LA CONSTRUCTORA</label>
                      <input type="text" value={formOrgNombre} onChange={(e) => setFormOrgNombre(e.target.value)}
                        className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-white text-sm focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 outline-none transition-all placeholder:text-slate-600"
                        placeholder="Ej: Constructora El Sol S.A." required />
                    </div>
                    <div>
                      <label className="block text-[11px] font-bold text-slate-400 mb-1 tracking-wider">NIT DE LA EMPRESA</label>
                      <input type="text" value={formOrgNit} onChange={(e) => setFormOrgNit(e.target.value)}
                        className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-white text-sm focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 outline-none transition-all placeholder:text-slate-600"
                        placeholder="Ej: 900.123.456-7" required />
                    </div>
                    <div>
                      <label className="block text-[11px] font-bold text-slate-400 mb-1 tracking-wider">NOMBRE DEL DUEÑO / GERENTE</label>
                      <input type="text" value={formOrgAdmin} onChange={(e) => setFormOrgAdmin(e.target.value)}
                        className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-white text-sm focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 outline-none transition-all placeholder:text-slate-600"
                        placeholder="Ej: Juan Pérez" required />
                    </div>
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <label className="block text-[11px] font-bold text-slate-400 mb-1 tracking-wider">CORREO ACCESO</label>
                        <input type="email" value={formOrgEmail} onChange={(e) => setFormOrgEmail(e.target.value)}
                          className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-white text-sm focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 outline-none transition-all placeholder:text-slate-600"
                          placeholder="gerente@empresa.com" required />
                      </div>
                      <div>
                        <label className="block text-[11px] font-bold text-slate-400 mb-1 tracking-wider">CELULAR</label>
                        <input type="text" value={formOrgCelular} onChange={(e) => setFormOrgCelular(e.target.value)}
                          className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-white text-sm focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 outline-none transition-all placeholder:text-slate-600"
                          placeholder="Ej: 300 123 4567" required />
                      </div>
                    </div>
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <label className="block text-[11px] font-bold text-slate-400 mb-1 tracking-wider">INICIO DE SUSCRIPCIÓN</label>
                        <input type="date" value={formOrgFecha} onChange={(e) => setFormOrgFecha(e.target.value)}
                          className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-white text-sm focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 outline-none transition-all text-slate-300"
                          required />
                      </div>
                      <div>
                        <label className="block text-[11px] font-bold text-slate-400 mb-1 tracking-wider">CLAVE TEMPORAL</label>
                        <input type="text" value={formOrgPassword} onChange={(e) => setFormOrgPassword(e.target.value)}
                          className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-white text-sm focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 outline-none transition-all placeholder:text-slate-600"
                          placeholder="****" required />
                      </div>
                    </div>
                    
                    <button type="submit" className="w-full bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 text-white font-bold py-3.5 px-4 rounded-xl transition-all mt-6 shadow-[0_0_20px_rgba(99,102,241,0.4)] active:scale-95 flex justify-center items-center gap-2">
                      <span>Crear Cuenta Empresarial</span>
                      <span>✨</span>
                    </button>
                  </form>
                </div>
  
                {/* Tabla de Empresas */}
                <div className="xl:col-span-2 bg-slate-900/80 border border-slate-700/50 p-6 rounded-2xl shadow-[0_8px_30px_rgb(0,0,0,0.5)] backdrop-blur-sm flex flex-col relative overflow-hidden">
                  <h3 className="text-lg font-extrabold text-slate-200 mb-6 flex items-center gap-2 border-b border-slate-700/50 pb-4">
                    <span className="p-2 bg-blue-500/20 text-blue-400 rounded-lg">📋</span>
                    Directorio de Suscriptores
                  </h3>
                  
                  {organizaciones.length === 0 ? (
                    <div className="flex-1 flex flex-col items-center justify-center text-slate-500">
                      <div className="w-20 h-20 bg-slate-800 rounded-full flex items-center justify-center mb-4 border border-slate-700">
                        <span className="text-4xl opacity-50">🏢</span>
                      </div>
                      <p className="font-medium">No hay constructoras registradas en la plataforma.</p>
                      <p className="text-xs mt-1 opacity-75">Utiliza el formulario para añadir el primer cliente.</p>
                    </div>
                  ) : (
                    <div className="overflow-x-auto rounded-xl border border-slate-800">
                      <table className="w-full text-sm text-left">
                        <thead className="text-[10px] font-bold text-slate-400 uppercase bg-slate-950 tracking-wider">
                          <tr>
                            <th className="px-5 py-4">Constructora & NIT</th>
                            <th className="px-5 py-4">Contacto (Dueño)</th>
                            <th className="px-5 py-4">Suscripción</th>
                            <th className="px-5 py-4 text-center">Estado</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-800/50">
                          {organizaciones.map((org: any) => (
                            <tr key={org.id} className="bg-slate-900/50 hover:bg-slate-800/50 transition-colors">
                              <td className="px-5 py-4">
                                <div className="font-bold text-white text-base">{org.nombre}</div>
                                <div className="text-xs text-slate-500 mt-0.5">NIT: {org.nit || 'No registrado'}</div>
                              </td>
                              <td className="px-5 py-4">
                                <div className="font-medium text-slate-300 flex items-center gap-2">
                                  <div className="w-6 h-6 rounded bg-indigo-500/20 text-indigo-400 flex items-center justify-center text-xs font-bold">
                                    {org.dueno ? org.dueno.charAt(0).toUpperCase() : (org.adminNombre ? org.adminNombre.charAt(0).toUpperCase() : 'A')}
                                  </div>
                                  {org.dueno || org.adminNombre || 'Administrador'}
                                </div>
                                <div className="text-[11px] text-slate-500 mt-1">{org.correo_contacto || 'Sin correo'} | {org.celular || 'Sin celular'}</div>
                              </td>
                              <td className="px-5 py-4">
                                <div className="text-slate-300">
                                  {org.suscripcion_inicio ? new Date(org.suscripcion_inicio).toLocaleDateString() : (org.created_at ? new Date(org.created_at).toLocaleDateString() : 'N/A')}
                                </div>
                              </td>
                              <td className="px-5 py-4 text-center">
                                <span className="px-3 py-1 bg-emerald-500/10 text-emerald-400 text-xs font-bold rounded-full border border-emerald-500/20 shadow-[0_0_10px_rgba(16,185,129,0.1)]">
                                  {org.plan || 'Activa'}
                                </span>
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}
                </div>
  
              </div>
            </div>
          </div>
        )}

      </main>
    </div>
  );
}

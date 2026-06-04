import re

with open('src/app/page.tsx', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add new state variables
state_vars_old = "  const [formOrgPassword, setFormOrgPassword] = useState(\"\");"
state_vars_new = """  const [formOrgPassword, setFormOrgPassword] = useState("");
  const [formOrgNit, setFormOrgNit] = useState("");
  const [formOrgCelular, setFormOrgCelular] = useState("");
  const [formOrgFecha, setFormOrgFecha] = useState("");"""
content = content.replace(state_vars_old, state_vars_new)

# 2. Update handleCrearEmpresa
handle_crear_old = """          isNewOrg: true,
          orgName: formOrgNombre
        })"""
handle_crear_new = """          isNewOrg: true,
          orgName: formOrgNombre,
          nit: formOrgNit,
          celular: formOrgCelular,
          suscripcion_inicio: formOrgFecha
        })"""
content = content.replace(handle_crear_old, handle_crear_new)

handle_clear_old = """      setFormOrgPassword("");
    } catch (err) {"""
handle_clear_new = """      setFormOrgPassword("");
      setFormOrgNit("");
      setFormOrgCelular("");
      setFormOrgFecha("");
    } catch (err) {"""
content = content.replace(handle_clear_old, handle_clear_new)

# 3. Update the UI for SuperAdmin
ui_old_start = """        {mainView === "SuperAdmin" && currentUser.role === "SUPERADMIN" && ("""
ui_old_end = """              </div>
            </div>
          </div>
        )}"""

start_idx = content.find(ui_old_start)
if start_idx != -1:
    end_idx = content.find(ui_old_end, start_idx) + len(ui_old_end)
    
    new_ui = """        {mainView === "SuperAdmin" && currentUser.role === "SUPERADMIN" && (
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
        )}"""
    
    content = content[:start_idx] + new_ui + content[end_idx:]
    with open('src/app/page.tsx', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Replaced UI")
else:
    print("Could not find old UI block")

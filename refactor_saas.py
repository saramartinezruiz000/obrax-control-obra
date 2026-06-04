import re

with open('src/app/page.tsx', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update Usuario Interface
content = content.replace(
    "role: Role;",
    "role: Role;\n  organizacionId?: string;"
)

# 2. Update handleLogin to fetch organizacion_id
old_login = """const role = email.includes('admin') ? "ADMIN" : "SUPERVISOR";
      setCurrentUser({
        id: data.user.id,
        nombre: data.user.user_metadata?.nombre || loginUsername,
        username: loginUsername,
        role: role as any
      });"""

new_login = """let role = email.includes('admin') ? "ADMIN" : "SUPERVISOR";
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
      });"""
content = content.replace(old_login, new_login)

# 3. Update handleCrearUsuario to use originacionId or isNewOrg if SuperAdmin
old_create_user = """const response = await fetch('/api/admin/create-user', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          nombre: formUserNombre,
          email: email,
          password: formUserPassword,
          rol: "SUPERVISOR"
        })
      });"""

new_create_user = """const isSuperAdmin = currentUser?.role === 'SUPERADMIN';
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
      });"""
content = content.replace(old_create_user, new_create_user)

# Update the appended newUser to have organizacionId
content = content.replace(
    'role: "SUPERVISOR"',
    'role: isSuperAdmin ? "ADMIN" : "SUPERVISOR",\n        organizacionId: data.organizacion_id || currentUser?.organizacionId'
)

# 4. Insert operations -> add organizacion_id
# handleRegistrarSalida -> timeline
content = content.replace(
    "tipo_movimiento: 'SALIDA',",
    "tipo_movimiento: 'SALIDA',\n        organizacion_id: currentUser.organizacionId,"
)

# handleRegistrarEntrada -> inventario & timeline
content = content.replace(
    "es_consumible: true",
    "es_consumible: true,\n        organizacion_id: currentUser.organizacionId"
)
content = content.replace(
    "tipo_movimiento: 'ENTRADA',",
    "tipo_movimiento: 'ENTRADA',\n        organizacion_id: currentUser.organizacionId,"
)

# handleCrearProyecto -> proyectos
content = content.replace(
    "supervisor_id: supervisor.id",
    "supervisor_id: supervisor.id,\n      organizacion_id: currentUser.organizacionId"
)


# 5. Handle SuperAdmin View in the Admin Tab
# Find the Admin Tab rendering
old_admin_tab_header = """<h2 className="text-xl font-bold text-white mb-6">Administración de Usuarios y Proyectos</h2>"""
new_admin_tab_header = """<h2 className="text-xl font-bold text-white mb-6">
                  {currentUser?.role === 'SUPERADMIN' ? "Panel de SuperAdmin: Crear Nueva Empresa" : "Administración de Usuarios y Proyectos"}
                </h2>"""
content = content.replace(old_admin_tab_header, new_admin_tab_header)

old_admin_tab_card_title = """<h3 className="text-lg font-bold text-slate-200 mb-4 flex items-center gap-2">
                  <span className="p-1.5 bg-blue-500/20 text-blue-400 rounded">👤</span>
                  Crear Nuevo Supervisor
                </h3>"""
new_admin_tab_card_title = """<h3 className="text-lg font-bold text-slate-200 mb-4 flex items-center gap-2">
                  <span className="p-1.5 bg-blue-500/20 text-blue-400 rounded">👤</span>
                  {currentUser?.role === 'SUPERADMIN' ? "Crear Administrador y Nueva Empresa" : "Crear Nuevo Supervisor"}
                </h3>"""
content = content.replace(old_admin_tab_card_title, new_admin_tab_card_title)

# Hide "Crear Nuevo Proyecto" if SuperAdmin
old_crear_proyecto = """<h3 className="text-lg font-bold text-slate-200 mb-4 flex items-center gap-2">
                  <span className="p-1.5 bg-emerald-500/20 text-emerald-400 rounded">🏗️</span>
                  Crear Nuevo Proyecto
                </h3>"""
new_crear_proyecto = """{currentUser?.role !== 'SUPERADMIN' && (
                <div className="bg-slate-800 border border-slate-700/50 p-6 rounded-xl">
                  <h3 className="text-lg font-bold text-slate-200 mb-4 flex items-center gap-2">
                    <span className="p-1.5 bg-emerald-500/20 text-emerald-400 rounded">🏗️</span>
                    Crear Nuevo Proyecto
                  </h3>
"""

# Need to accurately wrap the "Crear Nuevo Proyecto" block using Regex to avoid breaking the JSX tree.
# Instead of regex, I'll use multi_replace_file_content or a precise replace.

with open('src/app/page.tsx', 'w', encoding='utf-8') as f:
    f.write(content)

print("Page updated!")

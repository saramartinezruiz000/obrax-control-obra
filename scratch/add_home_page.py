import os

html_path = 'index.html'
with open(html_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update AppState activeTab default
old_appstate = '''      // Control de pestañas del panel local (ADMIN y GERENTE)
      activeTab: 'dashboard','''

new_appstate = '''      // Control de pestañas del panel local (ADMIN y GERENTE)
      activeTab: 'home','''

if old_appstate in content:
    content = content.replace(old_appstate, new_appstate)
    print("Updated AppState default tab to 'home'")
else:
    print("WARNING: Could not find old AppState activeTab definition")

# 2. Update Navbar Logo
old_navbar_logo = '''        <div class="flex items-center space-x-2.5 cursor-pointer" onclick="resetToHome()">
          <div class="bg-accent text-slate-900 p-2 rounded-xl shadow-md shadow-accent/25 flex items-center justify-center">
            <i data-lucide="hard-hat" class="w-5 h-5"></i>
          </div>
          <div>
            <h1 class="font-extrabold text-lg tracking-tight text-white flex items-center gap-1.5">
              Obrax <span class="text-[9px] bg-accent/20 text-accent border border-accent/30 px-2 py-0.5 rounded-full uppercase tracking-wider font-bold">ERP</span>
            </h1>
            <p class="text-[9px] text-slate-300 font-medium tracking-wide">Construcción & Control</p>
          </div>
        </div>'''

new_navbar_logo = '''        <div class="flex items-center space-x-2.5 cursor-pointer" onclick="resetToHome()">
          <div class="bg-white p-1 rounded-xl shadow-md flex items-center justify-center overflow-hidden h-9 px-2">
            <img src="logo_obrax.png" alt="Obrax Logo" class="h-full object-contain">
          </div>
        </div>'''

if old_navbar_logo in content:
    content = content.replace(old_navbar_logo, new_navbar_logo)
    print("Updated Navbar logo to brand image")
else:
    print("WARNING: Could not find old Navbar logo markup")

# 3. Update Login Page Logo
old_login_logo = '''            <div class="text-center relative z-10">
              <div class="mx-auto h-14 w-14 bg-primary text-white p-3 rounded-2xl shadow-lg flex items-center justify-center mb-4">
                <i data-lucide="hard-hat" class="w-8 h-8 text-accent"></i>
              </div>
              <h2 class="text-3xl font-extrabold text-slate-900 tracking-tight">Obrax</h2>
              <p class="mt-2 text-[10px] text-slate-500 font-bold tracking-wider uppercase">Control de Obra y Rendimientos</p>
            </div>'''

new_login_logo = '''            <div class="text-center relative z-10">
              <div class="mx-auto mb-4 flex justify-center">
                <img src="logo_obrax.png" alt="Obrax Logo" class="h-20 object-contain">
              </div>
              <p class="mt-2 text-[10px] text-slate-500 font-bold tracking-wider uppercase">Control de Obra y Rendimientos</p>
            </div>'''

if old_login_logo in content:
    content = content.replace(old_login_logo, new_login_logo)
    print("Updated Login Page logo to brand image")
else:
    print("WARNING: Could not find old Login Page logo markup")

# 4. Update Sidebar Menu Items
old_sidebar_menu = '''      // Opciones de menú
      let menuItems = [];
      if (role === 'SUPERADMIN') {
        menuItems.push({ id: 'dashboard', label: 'Directorio', icon: 'building-2' });
      } else if (role === 'ADMIN') {
        menuItems.push({ id: 'dashboard', label: 'Rendimientos', icon: 'bar-chart-3' });
        menuItems.push({ id: 'inventario', label: 'Inventario Físico', icon: 'package' });
        menuItems.push({ id: 'operaciones', label: 'Operaciones Bodega', icon: 'arrow-left-right' });
        menuItems.push({ id: 'usuarios', label: 'Gestión de Gerentes', icon: 'users-round' });
        menuItems.push({ id: 'proyectos', label: 'Gestión de Proyectos', icon: 'folder-kanban' });
        menuItems.push({ id: 'tipologias', label: 'Recetas de Obra', icon: 'notepad-text' });
      } else if (role === 'GERENTE') {
        menuItems.push({ id: 'dashboard', label: 'Rendimientos', icon: 'bar-chart-3' });
        menuItems.push({ id: 'inventario', label: 'Inventario Físico', icon: 'package' });
        menuItems.push({ id: 'operaciones', label: 'Operaciones Bodega', icon: 'arrow-left-right' });
        menuItems.push({ id: 'proyectos', label: 'Gestión de Proyectos', icon: 'folder-kanban' });
        menuItems.push({ id: 'tipologias', label: 'Recetas de Obra', icon: 'notepad-text' });
      }'''

new_sidebar_menu = '''      // Opciones de menú
      let menuItems = [];
      if (role === 'SUPERADMIN') {
        menuItems.push({ id: 'home', label: 'Inicio', icon: 'home' });
        menuItems.push({ id: 'dashboard', label: 'Directorio', icon: 'building-2' });
      } else if (role === 'ADMIN') {
        menuItems.push({ id: 'home', label: 'Inicio', icon: 'home' });
        menuItems.push({ id: 'dashboard', label: 'Rendimientos', icon: 'bar-chart-3' });
        menuItems.push({ id: 'inventario', label: 'Inventario Físico', icon: 'package' });
        menuItems.push({ id: 'operaciones', label: 'Operaciones Bodega', icon: 'arrow-left-right' });
        menuItems.push({ id: 'usuarios', label: 'Gestión de Gerentes', icon: 'users-round' });
        menuItems.push({ id: 'proyectos', label: 'Gestión de Proyectos', icon: 'folder-kanban' });
        menuItems.push({ id: 'tipologias', label: 'Recetas de Obra', icon: 'notepad-text' });
      } else if (role === 'GERENTE') {
        menuItems.push({ id: 'home', label: 'Inicio', icon: 'home' });
        menuItems.push({ id: 'dashboard', label: 'Rendimientos', icon: 'bar-chart-3' });
        menuItems.push({ id: 'inventario', label: 'Inventario Físico', icon: 'package' });
        menuItems.push({ id: 'operaciones', label: 'Operaciones Bodega', icon: 'arrow-left-right' });
        menuItems.push({ id: 'proyectos', label: 'Gestión de Proyectos', icon: 'folder-kanban' });
        menuItems.push({ id: 'tipologias', label: 'Recetas de Obra', icon: 'notepad-text' });
      }'''

if old_sidebar_menu in content:
    content = content.replace(old_sidebar_menu, new_sidebar_menu)
    print("Updated Sidebar Menu Items to include 'home'")
else:
    print("WARNING: Could not find old Sidebar Menu Items configuration")

# 5. Update onRoleChange activeTab
old_rolechange_sa = '''      if (role === 'SUPERADMIN') {
        empresaSelectorContainer.classList.add('hidden');
        gerenteSelectorContainer.classList.add('hidden');
        AppState.activeTab = 'dashboard';'''

new_rolechange_sa = '''      if (role === 'SUPERADMIN') {
        empresaSelectorContainer.classList.add('hidden');
        gerenteSelectorContainer.classList.add('hidden');
        AppState.activeTab = 'home';'''

if old_rolechange_sa in content:
    content = content.replace(old_rolechange_sa, new_rolechange_sa)
    print("Updated SuperAdmin activeTab on role change")
else:
    print("WARNING: Could not find old SuperAdmin activeTab in onRoleChange")

old_rolechange_ger = '''          if (AppState.activeTab === 'usuarios') {
            AppState.activeTab = 'dashboard'; // Gerente no tiene acceso a pestaña usuarios
          }'''

new_rolechange_ger = '''          if (AppState.activeTab === 'usuarios') {
            AppState.activeTab = 'home'; // Gerente no tiene acceso a pestaña usuarios
          }'''

if old_rolechange_ger in content:
    content = content.replace(old_rolechange_ger, new_rolechange_ger)
    print("Updated Gerente activeTab check on role change")
else:
    print("WARNING: Could not find old Gerente activeTab check in onRoleChange")

# 6. Update resetToHome
old_resethome = '''    function resetToHome() {
      AppState.activeTab = 'dashboard';
      renderApp();
    }'''

new_resethome = '''    function resetToHome() {
      AppState.activeTab = 'home';
      renderApp();
    }'''

if old_resethome in content:
    content = content.replace(old_resethome, new_resethome)
    print("Updated resetToHome function")
else:
    print("WARNING: Could not find old resetToHome function definition")

# 7. Define renderHomeView and insert before renderApp
home_view_definition = """    function renderHomeView(container) {
      const user = AppState.currentUser;
      const roleName = AppState.currentRole === 'SUPERADMIN' ? 'Propietario SaaS' : AppState.currentRole === 'ADMIN' ? 'Administrador de Empresa' : 'Gerente de Proyecto';
      
      container.innerHTML = `
        <div class="space-y-8 animate-fade-in">
          
          <!-- Welcome Hero Banner -->
          <div class="bg-white border border-slate-200 p-6 md:p-8 rounded-3xl shadow-sm relative overflow-hidden flex flex-col md:flex-row items-center justify-between gap-6">
            <div class="absolute top-0 right-0 w-80 h-80 bg-primary/5 rounded-full blur-3xl -mr-16 -mt-16"></div>
            <div class="absolute -bottom-16 -left-16 w-80 h-80 bg-accent/5 rounded-full blur-3xl"></div>
            
            <div class="relative z-10 space-y-3 text-center md:text-left max-w-xl">
              <span class="bg-primary/10 text-primary border border-primary/20 text-[10px] font-extrabold px-3 py-1 rounded-full uppercase tracking-wider">
                Bienvenido, ${user ? user.nombre : 'Usuario'}
              </span>
              <h1 class="text-3xl md:text-4xl font-extrabold text-slate-900 tracking-tight leading-tight">
                Panel de Control de <span class="text-primary">Obrax</span>
              </h1>
              <p class="text-sm text-slate-650 leading-relaxed">
                Estás operando con el rol de <strong class="text-slate-800">${roleName}</strong>. Aquí puedes monitorear rendimientos, administrar inventarios, gestionar operarios y realizar auditorías completas en obra.
              </p>
              <div class="pt-2 flex flex-wrap gap-3 justify-center md:justify-start">
                <button onclick="setActiveTab('dashboard')" class="bg-primary hover:bg-primary-dark text-white font-bold text-xs px-4 py-2.5 rounded-xl transition-all shadow-sm flex items-center gap-2">
                  <i data-lucide="bar-chart-3" class="w-4 h-4 text-accent"></i>
                  Ver Rendimientos
                </button>
                <a href="#changelog" class="bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold text-xs px-4 py-2.5 rounded-xl transition-all border border-slate-200 flex items-center gap-2">
                  <i data-lucide="bell" class="w-4 h-4"></i>
                  Novedades
                </a>
              </div>
            </div>
            
            <!-- Large Obrax Logo Container -->
            <div class="relative z-10 bg-white p-4 rounded-3xl border border-slate-200 shadow-lg w-full max-w-[280px] shrink-0 flex items-center justify-center">
              <img src="logo_obrax.png" alt="Obrax Logo" class="h-28 object-contain">
            </div>
          </div>

          <!-- Main Layout: Updates on the Left, Help Manual on the Right -->
          <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
            
            <!-- Column 1 & 2: Updates and Changelog -->
            <div class="lg:col-span-2 space-y-6">
              <div class="bg-white border border-slate-200 p-6 rounded-3xl shadow-sm space-y-5">
                <h3 class="text-lg font-extrabold text-slate-900 flex items-center gap-2 pb-3 border-b border-slate-100" id="changelog">
                  <i data-lucide="sparkles" class="w-5 h-5 text-accent"></i>
                  Últimas Actualizaciones y Novedades del Software
                </h3>
                
                <div class="space-y-6">
                  <!-- Update 1 -->
                  <div class="border-l-4 border-primary pl-4 py-1 space-y-1.5">
                    <div class="flex items-center gap-2">
                      <span class="text-xs font-bold bg-primary/10 text-primary px-2.5 py-0.5 rounded-md">v2.4</span>
                      <span class="text-[10px] text-slate-500 font-bold">25 de Mayo, 2026</span>
                    </div>
                    <h4 class="font-extrabold text-sm text-slate-900">Operaciones para Administrador & Nueva Interfaz Obrax</h4>
                    <p class="text-xs text-slate-650 leading-relaxed">
                      Se habilita el acceso completo a la pantalla de <strong>Operaciones Bodega</strong> para el rol Administrador. Además, se finaliza el cambio de marca a <strong>Obrax</strong> con una estética industrial clara, bordes de alto contraste para visibilidad bajo luz solar directa, y un menú de navegación tipo <strong>Sidebar</strong> lateral responsivo (drawer en dispositivos móviles).
                    </p>
                  </div>

                  <!-- Update 2 -->
                  <div class="border-l-4 border-slate-300 pl-4 py-1 space-y-1.5">
                    <div class="flex items-center gap-2">
                      <span class="text-xs font-bold bg-slate-100 text-slate-600 px-2.5 py-0.5 rounded-md">v2.3</span>
                      <span class="text-[10px] text-slate-500 font-bold">22 de Mayo, 2026</span>
                    </div>
                    <h4 class="font-extrabold text-sm text-slate-900">Trazabilidad Total de Operarios y Reinicio Rápido</h4>
                    <p class="text-xs text-slate-650 leading-relaxed">
                      Se integra auditoría de usuarios a las salidas y entradas de inventario en el Log de Obra. Se implementa el botón de <strong>"Reiniciar App"</strong> en el encabezado global para forzar la actualización de caché, y se introduce la validación de formato de correo obligatorio en logins con simulador de notificaciones por email.
                    </p>
                  </div>

                  <!-- Update 3 -->
                  <div class="border-l-4 border-slate-300 pl-4 py-1 space-y-1.5">
                    <div class="flex items-center gap-2">
                      <span class="text-xs font-bold bg-slate-100 text-slate-600 px-2.5 py-0.5 rounded-md">v2.2</span>
                      <span class="text-[10px] text-slate-500 font-bold">18 de Mayo, 2026</span>
                    </div>
                    <h4 class="font-extrabold text-sm text-slate-900">Sincronización Offline (PWA)</h4>
                    <p class="text-xs text-slate-650 leading-relaxed">
                      Se añade soporte PWA completo con cola offline. El sistema detecta automáticamente la pérdida de red, almacena de forma local los reportes de consumo e ingresos, y los sincroniza de manera automática al recuperar la conexión.
                    </p>
                  </div>
                </div>
              </div>

              <!-- Software Info & Best Practices -->
              <div class="bg-white border border-slate-200 p-6 rounded-3xl shadow-sm space-y-4">
                <h3 class="text-lg font-extrabold text-slate-900 flex items-center gap-2 pb-2 border-b border-slate-100">
                  <i data-lucide="heart" class="w-5 h-5 text-red-500"></i>
                  Buenas Prácticas para el Uso de Obrax
                </h3>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div class="p-3.5 bg-slate-50 rounded-2xl border border-slate-150 space-y-1">
                    <div class="flex items-center gap-2 font-bold text-xs text-slate-800">
                      <i data-lucide="wifi-off" class="w-4 h-4 text-primary"></i>
                      Uso sin Internet
                    </div>
                    <p class="text-[11px] text-slate-500 leading-relaxed">
                      No te preocupes si pierdes la señal en la fosa o bodega. Obrax guardará tus transacciones en la cola local y las subirá automáticamente cuando salgas a la superficie.
                    </p>
                  </div>
                  <div class="p-3.5 bg-slate-50 rounded-2xl border border-slate-150 space-y-1">
                    <div class="flex items-center gap-2 font-bold text-xs text-slate-800">
                      <i data-lucide="scale" class="w-4 h-4 text-primary"></i>
                      Definir Recetas Claras
                    </div>
                    <p class="text-[11px] text-slate-500 leading-relaxed">
                      Antes de reportar avances, asegúrate de crear las "Recetas de Obra". Esto le permitirá al sistema comparar el gasto real con el teórico y alertar sobre pérdidas de cemento o acero.
                    </p>
                  </div>
                </div>
              </div>
            </div>

            <!-- Column 3: How to use Accordion & FAQ -->
            <div class="space-y-6">
              <div class="bg-white border border-slate-200 p-6 rounded-3xl shadow-sm space-y-5">
                <h3 class="text-lg font-extrabold text-slate-900 flex items-center gap-2 pb-3 border-b border-slate-100">
                  <i data-lucide="book-open" class="w-5 h-5 text-primary"></i>
                  Guía de Uso del Sistema
                </h3>
                
                <div class="space-y-3">
                  <!-- Collapsible Item 1 -->
                  <details class="group bg-slate-50 rounded-2xl border border-slate-200 open:ring-1 open:ring-primary/20">
                    <summary class="flex justify-between items-center p-4 cursor-pointer select-none text-xs font-bold text-slate-800">
                      <span>¿Cómo reporto consumos?</span>
                      <i data-lucide="chevron-down" class="w-4 h-4 text-slate-500 transition-transform duration-300 group-open:rotate-180"></i>
                    </summary>
                    <div class="px-4 pb-4 text-[11px] text-slate-650 leading-relaxed border-t border-slate-200/50 pt-2">
                      Dirígete a <strong>"Operaciones Bodega"</strong> en el Sidebar. Selecciona el insumo o activo fijo, el proyecto de destino, digita la cantidad exacta y añade una nota opcional. Presiona el botón de guardar para registrar la salida.
                    </div>
                  </details>

                  <!-- Collapsible Item 2 -->
                  <details class="group bg-slate-50 rounded-2xl border border-slate-200 open:ring-1 open:ring-primary/20">
                    <summary class="flex justify-between items-center p-4 cursor-pointer select-none text-xs font-bold text-slate-800">
                      <span>¿Cómo agrego un gerente?</span>
                      <i data-lucide="chevron-down" class="w-4 h-4 text-slate-500 transition-transform duration-300 group-open:rotate-180"></i>
                    </summary>
                    <div class="px-4 pb-4 text-[11px] text-slate-650 leading-relaxed border-t border-slate-200/50 pt-2">
                      Si eres Administrador, ve a <strong>"Gestión de Gerentes"</strong>, completa el formulario con el correo del gerente (obligatorio) y su contraseña de acceso. Al registrarlo, el sistema le asignará un espacio de operaciones seguro.
                    </div>
                  </details>

                  <!-- Collapsible Item 3 -->
                  <details class="group bg-slate-50 rounded-2xl border border-slate-200 open:ring-1 open:ring-primary/20">
                    <summary class="flex justify-between items-center p-4 cursor-pointer select-none text-xs font-bold text-slate-800">
                      <span>¿Qué es la alerta de desviación?</span>
                      <i data-lucide="chevron-down" class="w-4 h-4 text-slate-500 transition-transform duration-300 group-open:rotate-180"></i>
                    </summary>
                    <div class="px-4 pb-4 text-[11px] text-slate-650 leading-relaxed border-t border-slate-200/50 pt-2">
                      Es un indicador visual (semáforo) en el panel de <strong>"Rendimientos"</strong>. Si el consumo de material de un proyecto supera en más de un 10% lo estipulado en la tipología teórica, se pintará en amarillo; si supera el 20%, se pintará en rojo.
                    </div>
                  </details>

                  <!-- Collapsible Item 4 -->
                  <details class="group bg-slate-50 rounded-2xl border border-slate-200 open:ring-1 open:ring-primary/20">
                    <summary class="flex justify-between items-center p-4 cursor-pointer select-none text-xs font-bold text-slate-800">
                      <span>¿Cómo sincronizo la cola offline?</span>
                      <i data-lucide="chevron-down" class="w-4 h-4 text-slate-500 transition-transform duration-300 group-open:rotate-180"></i>
                    </summary>
                    <div class="px-4 pb-4 text-[11px] text-slate-650 leading-relaxed border-t border-slate-200/50 pt-2">
                      No es necesario hacerlo manualmente. El sistema monitorea la red en segundo plano. Cuando el indicador de red superior cambie a verde ("En Línea"), Obrax subirá automáticamente la cola acumulada.
                    </div>
                  </details>
                </div>
              </div>
            </div>

          </div>

        </div>
      `;
      lucide.createIcons();
    }

"""

old_render_app_section = """    // ==============================================================================
    // RENDERIZADO GENERAL Y VISTAS DE ROL
    // ==============================================================================

    function renderApp() {"""

new_render_app_section = home_view_definition + old_render_app_section

if old_render_app_section in content:
    content = content.replace(old_render_app_section, new_render_app_section)
    print("Injected renderHomeView definition before renderApp")
else:
    print("WARNING: Could not find renderApp section to inject home view")

# 8. Route to home in renderSuperAdmin
old_sa_route = """    function renderSuperAdmin(container) {
      const activeCount = AppState.empresas.filter(e => e.activo).length;"""

new_sa_route = """    function renderSuperAdmin(container) {
      if (AppState.activeTab === 'home') {
        renderHomeView(container);
        return;
      }
      const activeCount = AppState.empresas.filter(e => e.activo).length;"""

if old_sa_route in content:
    content = content.replace(old_sa_route, new_sa_route)
    print("Routed SuperAdmin to home view")
else:
    print("WARNING: Could not find renderSuperAdmin start")

# 9. Route to home in renderEmpresaAdmin
old_admin_route = """    function renderEmpresaAdmin(container) {
      const activeEmpresa = AppState.empresas.find(e => e.id === AppState.currentEmpresaId);
      if (!activeEmpresa) {
        container.innerHTML = `<p class="text-slate-600 text-center py-12">Por favor seleccione una empresa activa en la barra superior.</p>`;
        return;
      }

      container.innerHTML = `"""

new_admin_route = """    function renderEmpresaAdmin(container) {
      const activeEmpresa = AppState.empresas.find(e => e.id === AppState.currentEmpresaId);
      if (!activeEmpresa) {
        container.innerHTML = `<p class="text-slate-600 text-center py-12">Por favor seleccione una empresa activa en la barra superior.</p>`;
        return;
      }

      if (AppState.activeTab === 'home') {
        container.innerHTML = `
          <div class="mb-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-5">
            <div>
              <h2 class="text-2xl font-extrabold text-slate-900 tracking-tight" id="view-title">Inicio & Centro de Control</h2>
              <p class="text-xs text-slate-500 mt-1">Constructora: <span class="font-semibold text-slate-700">${activeEmpresa.nombre}</span></p>
            </div>
          </div>
          <div id="tab-content" class="space-y-6 animate-fade-in"></div>
        `;
        const tabContentContainer = document.getElementById('tab-content');
        renderHomeView(tabContentContainer);
        return;
      }

      container.innerHTML = `"""

if old_admin_route in content:
    content = content.replace(old_admin_route, new_admin_route)
    print("Routed EmpresaAdmin to home view")
else:
    print("WARNING: Could not find renderEmpresaAdmin start")

# 10. Route to home in renderGerenteProyecto
old_gerente_route = """    function renderGerenteProyecto(container) {
      const activeEmpresa = AppState.empresas.find(e => e.id === AppState.currentEmpresaId);
      if (!activeEmpresa) {
        container.innerHTML = `<p class="text-slate-655 text-center py-12">Seleccione una empresa en la barra superior.</p>`;
        return;
      }

      const activeGerente = AppState.usuarios.find(u => u.id === AppState.currentGerenteId && u.empresaId === AppState.currentEmpresaId);

      container.innerHTML = `"""

# Note: Check if the text matches 'text-slate-655' or 'text-slate-650' or something similar
# Let's inspect the code for renderGerenteProyecto in our local view_file output.
# Our view_file output showed:
# container.innerHTML = `<p class="text-slate-650 text-center py-12">Seleccione una empresa en la barra superior.</p>`;
# Let's try replacing with both possibilities.

content_temp = content.replace(
    '''    function renderGerenteProyecto(container) {
      const activeEmpresa = AppState.empresas.find(e => e.id === AppState.currentEmpresaId);
      if (!activeEmpresa) {
        container.innerHTML = `<p class="text-slate-650 text-center py-12">Seleccione una empresa en la barra superior.</p>`;
        return;
      }

      const activeGerente = AppState.usuarios.find(u => u.id === AppState.currentGerenteId && u.empresaId === AppState.currentEmpresaId);

      container.innerHTML = `''',
    '''    function renderGerenteProyecto(container) {
      const activeEmpresa = AppState.empresas.find(e => e.id === AppState.currentEmpresaId);
      if (!activeEmpresa) {
        container.innerHTML = `<p class="text-slate-650 text-center py-12">Seleccione una empresa en la barra superior.</p>`;
        return;
      }

      const activeGerente = AppState.usuarios.find(u => u.id === AppState.currentGerenteId && u.empresaId === AppState.currentEmpresaId);

      if (AppState.activeTab === 'home') {
        container.innerHTML = `
          <div class="mb-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-5">
            <div>
              <h2 class="text-2xl font-extrabold text-slate-900 tracking-tight" id="view-title">Inicio</h2>
              <p class="text-xs text-slate-500 mt-1">Gerente: <span class="font-semibold text-slate-700">${activeGerente ? activeGerente.nombre : 'Sin asignar'}</span> | Constructora: <span class="font-semibold text-slate-700">${activeEmpresa.nombre}</span></p>
            </div>
          </div>
          <div id="tab-content" class="space-y-6 animate-fade-in"></div>
        `;
        const tabContentContainer = document.getElementById('tab-content');
        renderHomeView(tabContentContainer);
        return;
      }

      container.innerHTML = `'''
)

if content_temp != content:
    content = content_temp
    print("Routed GerenteProyecto to home view (version 1)")
else:
    content_temp = content.replace(
        '''    function renderGerenteProyecto(container) {
      const activeEmpresa = AppState.empresas.find(e => e.id === AppState.currentEmpresaId);
      if (!activeEmpresa) {
        container.innerHTML = `<p class="text-slate-655 text-center py-12">Seleccione una empresa en la barra superior.</p>`;
        return;
      }

      const activeGerente = AppState.usuarios.find(u => u.id === AppState.currentGerenteId && u.empresaId === AppState.currentEmpresaId);

      container.innerHTML = `''',
        '''    function renderGerenteProyecto(container) {
      const activeEmpresa = AppState.empresas.find(e => e.id === AppState.currentEmpresaId);
      if (!activeEmpresa) {
        container.innerHTML = `<p class="text-slate-655 text-center py-12">Seleccione una empresa en la barra superior.</p>`;
        return;
      }

      const activeGerente = AppState.usuarios.find(u => u.id === AppState.currentGerenteId && u.empresaId === AppState.currentEmpresaId);

      if (AppState.activeTab === 'home') {
        container.innerHTML = `
          <div class="mb-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-5">
            <div>
              <h2 class="text-2xl font-extrabold text-slate-900 tracking-tight" id="view-title">Inicio</h2>
              <p class="text-xs text-slate-500 mt-1">Gerente: <span class="font-semibold text-slate-700">${activeGerente ? activeGerente.nombre : 'Sin asignar'}</span> | Constructora: <span class="font-semibold text-slate-700">${activeEmpresa.nombre}</span></p>
            </div>
          </div>
          <div id="tab-content" class="space-y-6 animate-fade-in"></div>
        `;
        const tabContentContainer = document.getElementById('tab-content');
        renderHomeView(tabContentContainer);
        return;
      }

      container.innerHTML = `'''
    )
    if content_temp != content:
        content = content_temp
        print("Routed GerenteProyecto to home view (version 2)")
    else:
        print("WARNING: Could not find renderGerenteProyecto start in any variant")

with open(html_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("HTML injection completed successfully.")

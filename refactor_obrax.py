import re

def replace_block(content, start_marker, end_marker, new_code):
    start_idx = content.find(start_marker)
    if start_idx == -1:
        print(f"WARNING: Start marker not found: {start_marker[:50]}...")
        return content
    
    end_idx = content.find(end_marker, start_idx)
    if end_idx == -1:
        print(f"WARNING: End marker not found: {end_marker[:50]}...")
        return content
    
    old_block = content[start_idx:end_idx]
    # Replace old block with new code and add a spacing
    return content.replace(old_block, new_code + "\n\n    ")

def main():
    with open('index.html', 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Fix malformed toast-container div
    content = content.replace(
        '<div id="toast-container" class="toast-container"></div>t-container"></div>',
        '<div id="toast-container" class="toast-container"></div>'
    )

    # 2. Add Sidebar & Navigation control functions under AppState declaration
    appstate_end = """      // Filtros de SuperAdmin
      searchEmpresas: '',
      filtroEstadoEmpresa: 'Todos' // Todos, Activas, Inactivas
    };"""
    
    new_sidebar_controls = appstate_end + """

    // --- CONTROLES DE SIDEBAR Y NAVEGACIÓN ---
    function toggleSidebar(open) {
      const sidebar = document.getElementById('global-sidebar');
      const overlay = document.getElementById('sidebar-overlay');
      if (!sidebar || !overlay) return;
      if (open) {
        sidebar.classList.remove('-translate-x-full');
        overlay.classList.remove('hidden');
      } else {
        sidebar.classList.add('-translate-x-full');
        overlay.classList.add('hidden');
      }
    }

    function renderSidebar() {
      const sidebar = document.getElementById('global-sidebar');
      if (!sidebar) return;
      
      if (!AppState.currentUser) {
        sidebar.innerHTML = '';
        return;
      }
      
      const role = AppState.currentRole;
      const user = AppState.currentUser;
      
      // Obtener el nombre de la empresa si no es SuperAdmin
      let companyName = '';
      if (role !== 'SUPERADMIN' && AppState.currentEmpresaId) {
        const emp = AppState.empresas.find(e => e.id === AppState.currentEmpresaId);
        if (emp) companyName = emp.nombre;
      }
      
      // Panel de Perfil del Usuario
      let headerHtml = `
        <div class="p-5 border-b border-slate-200">
          <div class="flex items-center space-x-3">
            <div class="w-10 h-10 rounded-xl bg-primary text-white flex items-center justify-center font-bold text-base shadow-sm shrink-0">
              \${user.nombre.charAt(0).toUpperCase()}
            </div>
            <div class="min-w-0 flex-1">
              <h4 class="font-extrabold text-sm text-slate-900 truncate">\${user.nombre}</h4>
              <p class="text-[10px] text-slate-500 font-bold uppercase tracking-wider mt-0.5">
                \${role === 'SUPERADMIN' ? 'SuperAdmin' : role === 'ADMIN' ? 'Administrador' : 'Gerente de Obra'}
              </p>
            </div>
          </div>
          \${companyName ? `
            <div class="mt-3.5 bg-cement border border-slate-200 rounded-xl px-3 py-2 flex items-center space-x-2">
              <i data-lucide="building-2" class="w-3.5 h-3.5 text-primary shrink-0"></i>
              <span class="text-[11px] font-bold text-slate-700 truncate">\${companyName}</span>
            </div>
          ` : ''}
        </div>
      `;
      
      // Opciones de menú
      let menuItems = [];
      if (role === 'SUPERADMIN') {
        menuItems.push({ id: 'dashboard', label: 'Directorio', icon: 'building-2' });
      } else if (role === 'ADMIN') {
        menuItems.push({ id: 'dashboard', label: 'Rendimientos', icon: 'bar-chart-3' });
        menuItems.push({ id: 'inventario', label: 'Inventario Físico', icon: 'package' });
        menuItems.push({ id: 'usuarios', label: 'Gestión de Gerentes', icon: 'users-round' });
        menuItems.push({ id: 'proyectos', label: 'Gestión de Proyectos', icon: 'folder-kanban' });
        menuItems.push({ id: 'tipologias', label: 'Recetas de Obra', icon: 'notepad-text' });
      } else if (role === 'GERENTE') {
        menuItems.push({ id: 'dashboard', label: 'Rendimientos', icon: 'bar-chart-3' });
        menuItems.push({ id: 'inventario', label: 'Inventario Físico', icon: 'package' });
        menuItems.push({ id: 'operaciones', label: 'Operaciones Bodega', icon: 'arrow-left-right' });
        menuItems.push({ id: 'proyectos', label: 'Gestión de Proyectos', icon: 'folder-kanban' });
        menuItems.push({ id: 'tipologias', label: 'Recetas de Obra', icon: 'notepad-text' });
      }
      
      let navLinksHtml = `
        <nav class="flex-1 p-4 space-y-1.5 overflow-y-auto custom-scroll">
          \${menuItems.map(item => {
            const isActive = AppState.activeTab === item.id;
            return `
              <button onclick="setActiveTab('\${item.id}')" class="w-full flex items-center space-x-3 px-4 py-3 rounded-xl text-xs font-bold uppercase tracking-wider transition-all \${
                isActive 
                  ? 'bg-primary text-white shadow-md shadow-primary/20' 
                  : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
              }">
                <i data-lucide="\${item.icon}" class="w-4 h-4 shrink-0"></i>
                <span>\${item.label}</span>
              </button>
            `;
          }).join('')}
        </nav>
      `;
      
      // Botón de cerrar sesión
      let footerHtml = `
        <div class="p-4 border-t border-slate-200 shrink-0">
          <button onclick="logoutHandler()" class="w-full flex items-center space-x-3 px-4 py-3 rounded-xl text-xs font-bold uppercase tracking-wider text-red-650 hover:text-red-750 hover:bg-red-50 transition-all">
            <i data-lucide="log-out" class="w-4 h-4 shrink-0"></i>
            <span>Cerrar Sesión</span>
          </button>
        </div>
      `;
      
      sidebar.className = "bg-white border-r border-slate-200 w-64 shrink-0 transition-transform duration-300 md:translate-x-0 md:static fixed inset-y-0 left-0 z-40 transform -translate-x-full md:flex md:flex-col shadow-lg md:shadow-none";
      sidebar.innerHTML = `
        <div class="flex flex-col h-full">
          \${headerHtml}
          \${navLinksHtml}
          \${footerHtml}
        </div>
      `;
      
      lucide.createIcons();
    }"""
    content = content.replace(appstate_end, new_sidebar_controls)

    # 3. Replace setActiveTab function
    old_setactive = """    function setActiveTab(tabId) {
      AppState.activeTab = tabId;
      renderApp();
    }"""
    new_setactive = """    function setActiveTab(tabId) {
      AppState.activeTab = tabId;
      toggleSidebar(false);
      renderApp();
    }"""
    content = content.replace(old_setactive, new_setactive)

    # 4. Replace showToast function
    new_showtoast = """    function showToast(message, type = 'success') {
      const container = document.getElementById('toast-container');
      const toast = document.createElement('div');
      
      let bg = 'bg-white border-emerald-500 text-emerald-600 shadow-emerald-500/10';
      let icon = 'check-circle-2';
      
      if (type === 'error') {
        bg = 'bg-white border-red-500 text-red-600 shadow-red-500/10';
        icon = 'alert-octagon';
      } else if (type === 'warning') {
        bg = 'bg-white border-accent text-accent-dark shadow-accent/10';
        icon = 'alert-triangle';
      } else if (type === 'info') {
        bg = 'bg-white border-primary text-primary shadow-primary/10';
        icon = 'info';
      }
      
      toast.className = `toast flex items-center space-x-3 p-4 rounded-xl border shadow-xl \${bg}`;
      toast.innerHTML = `
        <i data-lucide="\${icon}" class="w-5 h-5 shrink-0 animate-bounce"></i>
        <div class="text-xs font-bold flex-grow text-slate-800">\${message}</div>
        <button onclick="this.parentElement.remove()" class="text-slate-400 hover:text-slate-650 transition-colors">
          <i data-lucide="x" class="w-4 h-4"></i>
        </button>
      `;
      
      container.appendChild(toast);
      lucide.createIcons();
      
      setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease forwards';
        toast.addEventListener('animationend', () => toast.remove());
      }, 4000);
    }"""
    content = replace_block(content, "    function showToast(message, type = 'success') {", "    // --- MEJORAS: VALIDACIÓN DE CORREO, SIMULACIÓN Y REINICIO ---", new_showtoast)

    # 5. Replace reiniciarAplicacion function
    new_reiniciar = """    function reiniciarAplicacion() {
      showToast("Reiniciando y buscando actualizaciones...", "info");
      
      const overlay = document.createElement('div');
      overlay.className = "fixed inset-0 bg-slate-900/95 backdrop-blur-md z-[9999] flex flex-col items-center justify-center space-y-4 animate-fade-in";
      overlay.innerHTML = `
        <div class="relative w-16 h-16 flex items-center justify-center">
          <div class="absolute inset-0 rounded-full border-4 border-primary/20 animate-pulse"></div>
          <div class="absolute inset-0 rounded-full border-4 border-t-accent border-r-transparent border-b-transparent border-l-transparent animate-spin"></div>
          <i data-lucide="hard-hat" class="w-6 h-6 text-accent animate-bounce"></i>
        </div>
        <div class="text-center space-y-1">
          <h4 class="text-white font-extrabold text-base tracking-wide uppercase">Actualizando Sistema</h4>
          <p class="text-slate-450 text-xs font-medium">Buscando última versión y refrescando caché...</p>
        </div>
      `;
      document.body.appendChild(overlay);
      lucide.createIcons();

      setTimeout(() => {
        window.location.reload();
      }, 1200);
    }"""
    content = replace_block(content, "    function reiniciarAplicacion() {", "    function mostrarCorreoSimulado(user) {", new_reiniciar)

    # 6. Replace mostrarCorreoSimulado function
    new_mostrarcorreo = """    function mostrarCorreoSimulado(user) {
      const existing = document.getElementById('simulated-email-modal');
      if (existing) existing.remove();

      const emailDiv = document.createElement('div');
      emailDiv.className = "fixed bottom-6 left-6 z-[9999] max-w-sm w-full bg-white border border-slate-200 rounded-2xl shadow-2xl p-5 animate-slide-in-left transition-all duration-300";
      emailDiv.id = "simulated-email-modal";
      
      const fecha = new Date().toLocaleString('es-ES', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
      });
      
      emailDiv.innerHTML = `
        <div class="flex items-center justify-between border-b border-slate-200 pb-3 mb-3">
          <div class="flex items-center space-x-2">
            <div class="bg-primary/10 text-primary p-1.5 rounded-xl border border-primary/20">
              <i data-lucide="mail" class="w-4 h-4"></i>
            </div>
            <span class="text-[10px] font-extrabold text-primary uppercase tracking-wider">Simulador de Correo Saliente</span>
          </div>
          <button onclick="document.getElementById('simulated-email-modal').remove()" class="text-slate-400 hover:text-slate-650 transition-colors p-1 hover:bg-slate-100 rounded-lg">
            <i data-lucide="x" class="w-3.5 h-3.5"></i>
          </button>
        </div>
        <div class="space-y-2 text-xs">
          <div class="flex justify-between text-slate-500">
            <span>De:</span>
            <span class="text-slate-800 font-semibold font-mono">seguridad@obrax.com</span>
          </div>
          <div class="flex justify-between text-slate-500">
            <span>Para:</span>
            <span class="text-primary font-bold font-mono">\${user.username}</span>
          </div>
          <div class="flex justify-between text-slate-500 border-b border-slate-200 pb-2">
            <span>Asunto:</span>
            <span class="text-slate-850 font-extrabold">🔐 Notificación de Acceso Seguro a Obrax</span>
          </div>
          <div class="bg-slate-50 p-3.5 rounded-xl border border-slate-200 text-[11px] text-slate-600 leading-relaxed font-sans mt-2">
            <p class="font-bold text-slate-900 mb-1">Estimado/a, \${user.nombre}</p>
            <p>Le notificamos que se ha registrado un inicio de sesión exitoso en su cuenta de Obrax.</p>
            <div class="mt-2.5 pl-2.5 border-l border-primary/40 space-y-0.5 text-slate-500">
              <p>• <strong>Fecha/Hora:</strong> \${fecha}</p>
              <p>• <strong>Dispositivo:</strong> Navegador Web PWA</p>
              <p>• <strong>Estado de sesión:</strong> Activa y Verificada</p>
            </div>
            <p class="mt-2.5 text-[10px] text-slate-450 border-t border-slate-200 pt-2">Este es un mensaje de control obligatorio. Si no reconoce esta actividad, por favor alerte a soporte técnico.</p>
          </div>
        </div>
      `;
      
      document.body.appendChild(emailDiv);
      lucide.createIcons();
      
      setTimeout(() => {
        const el = document.getElementById('simulated-email-modal');
        if (el) {
          el.style.transform = 'translateX(-150%)';
          el.style.opacity = '0';
          setTimeout(() => el.remove(), 300);
        }
      }, 10000);
    }"""
    content = replace_block(content, "    function mostrarCorreoSimulado(user) {", "    // --- MANEJO DE SELECCIÓN DE ROL Y EMPRESA ---", new_mostrarcorreo)

    # 7. Replace renderLoginPage function
    new_loginpage = """    function renderLoginPage(container) {
      container.innerHTML = `
        <div class="min-h-[70vh] w-full flex items-center justify-center py-12 px-4 sm:px-6 lg:px-8 animate-fade-in">
          <div class="max-w-md w-full space-y-8 bg-white border border-slate-200 p-8 rounded-3xl shadow-2xl relative overflow-hidden">
            <!-- Decoración de fondo -->
            <div class="absolute -top-10 -right-10 w-40 h-40 bg-primary/10 rounded-full blur-3xl"></div>
            <div class="absolute -bottom-10 -left-10 w-40 h-40 bg-accent/15 rounded-full blur-3xl"></div>
            
            <div class="text-center relative z-10">
              <div class="mx-auto h-14 w-14 bg-primary text-white p-3 rounded-2xl shadow-lg flex items-center justify-center mb-4">
                <i data-lucide="hard-hat" class="w-8 h-8 text-accent"></i>
              </div>
              <h2 class="text-3xl font-extrabold text-slate-900 tracking-tight">Obrax</h2>
              <p class="mt-2 text-[10px] text-slate-500 font-bold tracking-wider uppercase">Control de Obra y Rendimientos</p>
            </div>

            <form class="mt-8 space-y-6 relative z-10" id="login-form" onsubmit="loginSubmitHandler(event)">
              <div class="space-y-4">
                <div>
                  <label for="login-username" class="block text-[10px] font-bold text-slate-600 mb-1.5 tracking-wider uppercase">Correo Electrónico (Usuario) *</label>
                  <div class="relative">
                    <i data-lucide="mail" class="w-4 h-4 absolute left-4 top-1/2 -translate-y-1/2 text-slate-400"></i>
                    <input id="login-username" name="username" type="email" required class="w-full bg-white border border-slate-350 rounded-xl pl-11 pr-4 py-3 text-slate-800 text-sm focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all" placeholder="ej: admin@empresa.com">
                  </div>
                </div>
                
                <div>
                  <label for="login-password" class="block text-[10px] font-bold text-slate-600 mb-1.5 tracking-wider uppercase">Contraseña</label>
                  <div class="relative">
                    <i data-lucide="lock" class="w-4 h-4 absolute left-4 top-1/2 -translate-y-1/2 text-slate-400"></i>
                    <input id="login-password" name="password" type="password" required class="w-full bg-white border border-slate-350 rounded-xl pl-11 pr-12 py-3 text-slate-800 text-sm focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all" placeholder="••••••••">
                    <button type="button" onclick="toggleLoginPasswordVisibility()" class="absolute right-4 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600">
                      <i data-lucide="eye" class="w-4 h-4" id="login-password-eye-icon"></i>
                    </button>
                  </div>
                </div>
              </div>

              <div>
                <button type="submit" class="w-full bg-accent hover:bg-accent-dark text-slate-900 font-extrabold py-3.5 px-4 rounded-xl transition-all shadow-md hover:shadow-lg active:scale-[0.98] flex justify-center items-center gap-2 text-xs tracking-wider uppercase">
                  <span>Iniciar Sesión</span>
                  <i data-lucide="log-in" class="w-4 h-4"></i>
                </button>
              </div>
            </form>
            
            <!-- Credenciales Demo Box -->
            <div class="bg-slate-50 border border-slate-200 p-4 rounded-2xl space-y-2 relative z-10">
              <div class="text-[10px] font-extrabold text-primary flex items-center gap-1.5 uppercase tracking-wider">
                <i data-lucide="terminal" class="w-3.5 h-3.5 text-accent"></i>
                <span>Credenciales de Simulación</span>
              </div>
              <div class="grid grid-cols-1 sm:grid-cols-2 gap-2 text-[10px] text-slate-600">
                <div>
                  <p class="font-bold text-slate-700">SuperAdmin (Propietario):</p>
                  <code class="text-primary font-mono select-all bg-white px-1.5 py-0.5 rounded border border-slate-200">superadmin@obrax.com / superadmin123</code>
                </div>
                <div>
                  <p class="font-bold text-slate-700">Admin (Constructora Sol):</p>
                  <code class="text-primary font-mono select-all bg-white px-1.5 py-0.5 rounded border border-slate-200">contacto@elsol.com / admin123</code>
                </div>
                <div>
                  <p class="font-bold text-slate-700">Gerente (Constructora Sol):</p>
                  <code class="text-primary font-mono select-all bg-white px-1.5 py-0.5 rounded border border-slate-200">carlos.m@elsol.com / gerente123</code>
                </div>
                <div>
                  <p class="font-bold text-slate-700">Admin (Vanguardia):</p>
                  <code class="text-primary font-mono select-all bg-white px-1.5 py-0.5 rounded border border-slate-200">admin@vanguardia.co / admin123</code>
                </div>
              </div>
              <div class="pt-2 border-t border-slate-200 flex justify-between items-center text-[10px]">
                <span class="text-slate-500">¿Problemas con el login?</span>
                <button type="button" onclick="restablecerBaseDatosDemo()" class="text-primary hover:text-primary-dark font-extrabold flex items-center gap-1">
                  <i data-lucide="refresh-cw" class="w-3 h-3 text-accent"></i> Restablecer Demo
                </button>
              </div>
            </div>
          </div>
        </div>
      `;
      lucide.createIcons();
    }"""
    content = replace_block(content, "    function renderLoginPage(container) {", "    function toggleLoginPasswordVisibility() {", new_loginpage)

    # 8. Replace renderApp function
    new_renderapp = """    function renderApp() {
      const loginContainer = document.getElementById('login-container');
      const appLayout = document.getElementById('app-layout');
      const navbar = document.getElementById('global-navbar');
      const container = document.getElementById('app-container');
      
      if (!AppState.currentUser) {
        loginContainer.classList.remove('hidden');
        appLayout.classList.add('hidden');
        navbar.classList.add('hidden');
        renderLoginPage(loginContainer);
        return;
      }
      
      loginContainer.classList.add('hidden');
      appLayout.classList.remove('hidden');
      navbar.classList.remove('hidden');
      
      updateOfflineBadge();
      renderSidebar();
      syncSimulatorDropdowns();
      
      // Si la empresa actual seleccionada está inactiva y no somos SuperAdmin, bloquear interacción general
      const isCompanyInactive = AppState.currentRole !== 'SUPERADMIN' && AppState.currentEmpresaId && 
        AppState.empresas.find(e => e.id === AppState.currentEmpresaId)?.activo === false;
        
      if (isCompanyInactive) {
        container.innerHTML = `
          <div class="flex flex-col items-center justify-center py-20 text-center">
            <div class="bg-white p-8 rounded-full border border-red-200 text-red-650 mb-6 shadow-sm">
              <i data-lucide="lock" class="w-16 h-16"></i>
            </div>
            <h3 class="text-2xl font-extrabold text-slate-900 mb-2">Panel Suspendido</h3>
            <p class="text-slate-650 max-w-md">La constructora asociada a esta cuenta se encuentra temporalmente inactivada. Contacte al propietario de la plataforma para más detalles.</p>
          </div>
        `;
        lucide.createIcons();
        return;
      }

      if (AppState.currentRole === 'SUPERADMIN') {
        renderSuperAdmin(container);
      } else if (AppState.currentRole === 'ADMIN') {
        renderEmpresaAdmin(container);
      } else if (AppState.currentRole === 'GERENTE') {
        renderGerenteProyecto(container);
      }
      
      lucide.createIcons();
    }"""
    content = replace_block(content, "    function renderApp() {", "    // ------------------------------------------------------------------------------\n    // FASE 1: RENDER PROPIETARIO SAAS", new_renderapp)

    # 9. Replace renderSuperAdmin function
    new_superadmin = """    function renderSuperAdmin(container) {
      const activeCount = AppState.empresas.filter(e => e.activo).length;
      const inactiveCount = AppState.empresas.filter(e => !e.activo).length;
      const companyToEdit = AppState.editingEmpresaId ? AppState.empresas.find(e => e.id === AppState.editingEmpresaId) : null;

      const empresasFiltradas = AppState.empresas.filter(emp => {
        const matchesSearch = emp.nombre.toLowerCase().includes(AppState.searchEmpresas.toLowerCase()) ||
                              emp.nit.includes(AppState.searchEmpresas) ||
                              emp.responsable.toLowerCase().includes(AppState.searchEmpresas.toLowerCase());
                              
        if (AppState.filtroEstadoEmpresa === 'Activas') return matchesSearch && emp.activo;
        if (AppState.filtroEstadoEmpresa === 'Inactivas') return matchesSearch && !emp.activo;
        return matchesSearch;
      });

      container.innerHTML = `
        <div class="space-y-6 animate-fade-in">
          <!-- Banner Superior / Info -->
          <div class="flex flex-col md:flex-row md:items-center justify-between bg-white p-6 rounded-3xl border border-slate-200 shadow-sm relative overflow-hidden">
            <div class="absolute top-0 right-0 w-64 h-64 bg-primary/5 rounded-full blur-3xl -mr-10 -mt-10"></div>
            <div class="relative z-10">
              <h2 class="text-2xl font-extrabold text-slate-900 flex items-center gap-3">
                <span class="p-2 bg-primary/10 text-primary rounded-xl"><i data-lucide="shield-check" class="w-6 h-6"></i></span>
                Obrax Central SaaS
              </h2>
              <p class="text-slate-500 mt-1.5 text-xs font-medium">Panel de administración global de constructoras aliadas y estados de facturación</p>
            </div>
            <div class="mt-4 md:mt-0 flex gap-3 relative z-10">
              <span class="px-4 py-2 bg-emerald-50 text-emerald-700 rounded-2xl text-xs font-extrabold border border-emerald-250 flex items-center gap-1.5 shadow-sm">
                <span class="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-ping"></span>
                Activas: \${activeCount}
              </span>
              <span class="px-4 py-2 bg-red-50 text-red-700 rounded-2xl text-xs font-extrabold border border-red-250 flex items-center gap-1.5 shadow-sm">
                Inactivas: \${inactiveCount}
              </span>
            </div>
          </div>

          <div class="grid grid-cols-1 xl:grid-cols-3 gap-6">
            
            <!-- Columna 1: Registro/Edición de Empresa -->
            <div class="bg-white border border-slate-200 p-6 rounded-3xl shadow-sm relative overflow-hidden flex flex-col h-fit">
              <h3 class="text-base font-extrabold text-slate-900 mb-5 flex items-center gap-2 border-b border-slate-100 pb-4">
                <span class="p-2 bg-primary/10 text-primary rounded-xl"><i data-lucide="\${companyToEdit ? 'pencil' : 'plus-circle'}" class="w-4 h-4"></i></span>
                \${companyToEdit ? 'Editar Empresa' : 'Registrar Nueva Empresa'}
              </h3>
              
              <form id="form-crear-empresa" onsubmit="crearEmpresaHandler(event)" class="space-y-4">
                <div>
                  <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Nombre de la Constructora *</label>
                  <input type="text" id="org-nombre" required value="\${companyToEdit ? companyToEdit.nombre : ''}" class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-800 text-sm focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all" placeholder="Ej: Desarrollos del Norte S.A.S.">
                </div>
                <div>
                  <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">NIT de la Empresa *</label>
                  <input type="text" id="org-nit" required value="\${companyToEdit ? companyToEdit.nit : ''}" class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-800 text-sm focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all" placeholder="Ej: 901.445.882-3">
                </div>
                <div>
                  <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Persona Responsable (Administrador) *</label>
                  <input type="text" id="org-responsable" required value="\${companyToEdit ? companyToEdit.responsable : ''}" class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-800 text-sm focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all" placeholder="Ej: Diana Valencia">
                </div>
                <div class="grid grid-cols-2 gap-4">
                  <div>
                    <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Correo Electrónico *</label>
                    <input type="email" id="org-correo" required value="\${companyToEdit ? companyToEdit.correo : ''}" class="w-full bg-white border border-slate-350 rounded-xl px-3 py-3 text-slate-800 text-sm focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all" placeholder="gerente@empresa.com">
                  </div>
                  <div>
                    <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Celular *</label>
                    <input type="tel" id="org-celular" required value="\${companyToEdit ? companyToEdit.celular : ''}" class="w-full bg-white border border-slate-350 rounded-xl px-3 py-3 text-slate-800 text-sm focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all" placeholder="Ej: 3204567890">
                  </div>
                </div>
                <div>
                  <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Contraseña del Administrador \${companyToEdit ? '(Opcional)' : '*'}</label>
                  <input type="password" id="org-password" \${companyToEdit ? '' : 'required'} class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-800 text-sm focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all" placeholder="\${companyToEdit ? 'Dejar en blanco para conservar actual' : 'Establezca la contraseña inicial'}">
                </div>
                <div>
                  <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Dirección Física *</label>
                  <input type="text" id="org-direccion" required value="\${companyToEdit ? companyToEdit.direccion : ''}" class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-800 text-sm focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all" placeholder="Ej: Calle 93 #12-40, Of. 302">
                </div>
                <div>
                  <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Fecha de Suscripción *</label>
                  <input type="date" id="org-fecha" required value="\${companyToEdit ? companyToEdit.suscripcionInicio : ''}" class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-800 text-sm focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all">
                </div>
                <div class="flex gap-3">
                  \${companyToEdit ? `
                    <button type="button" onclick="cancelarEdicionHandler()" class="flex-1 bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold py-3.5 px-4 rounded-xl transition-all active:scale-[0.98] flex justify-center items-center gap-2 mt-4 text-xs tracking-wider uppercase">
                      <span>Cancelar</span>
                      <i data-lucide="x" class="w-4 h-4"></i>
                    </button>
                  ` : ''}
                  <button type="submit" class="flex-grow bg-accent hover:bg-accent-dark text-slate-900 font-extrabold py-3.5 px-4 rounded-xl transition-all shadow-md active:scale-[0.98] flex justify-center items-center gap-2 mt-4 text-xs tracking-wider uppercase">
                    <span>\${companyToEdit ? 'Guardar' : 'Registrar'}</span>
                    <i data-lucide="\${companyToEdit ? 'save' : 'plus'}" class="w-4 h-4"></i>
                  </button>
                </div>
              </form>
            </div>

            <!-- Columna 2 y 3: Directorio de Empresas -->
            <div class="xl:col-span-2 bg-white border border-slate-200 p-6 rounded-3xl shadow-sm flex flex-col min-h-[480px]">
              
              <!-- Buscador y Filtros -->
              <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
                <h3 class="text-base font-extrabold text-slate-900 flex items-center gap-2">
                  <span class="p-2 bg-primary/10 text-primary rounded-xl"><i data-lucide="building-2" class="w-4 h-4"></i></span>
                  Directorio de Empresas
                </h3>
                
                <div class="flex flex-wrap items-center gap-3">
                  <!-- Buscador -->
                  <div class="relative min-w-[220px] w-full sm:w-auto">
                    <i data-lucide="search" class="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400"></i>
                    <input type="text" oninput="onSearchEmpresas(this.value)" value="\${AppState.searchEmpresas}" class="bg-white border border-slate-350 rounded-xl pl-10 pr-4 py-2 text-xs text-slate-800 focus:outline-none focus:border-primary w-full" placeholder="Buscar por Nombre, NIT o Dueño...">
                  </div>
                  
                  <!-- Filtro de Estado -->
                  <div class="flex bg-slate-100 p-1 rounded-xl border border-slate-200 text-[10px] font-bold">
                    \${['Todos', 'Activas', 'Inactivas'].map(est => `
                      <button onclick="onFiltroEstadoEmpresaChange('\${est}')" class="px-3 py-1.5 rounded-lg transition-colors \${AppState.filtroEstadoEmpresa === est ? 'bg-white text-slate-950 border border-slate-200 shadow-sm' : 'text-slate-500 hover:text-slate-800'}">
                        \${est}
                      </button>
                    `).join('')}
                  </div>
                </div>
              </div>

              <!-- Tabla de Empresas -->
              <div class="flex-1 overflow-x-auto rounded-2xl border border-slate-200 custom-scroll">
                <table class="w-full text-xs text-left">
                  <thead class="text-[10px] font-bold text-slate-500 uppercase bg-slate-50 border-b border-slate-200 tracking-wider">
                    <tr>
                      <th class="px-5 py-4">Empresa & NIT</th>
                      <th class="px-5 py-4">Responsable & Contacto</th>
                      <th class="px-5 py-4">Dirección</th>
                      <th class="px-5 py-4">Fecha Suscripción</th>
                      <th class="px-5 py-4 text-center">Acciones / Estado</th>
                    </tr>
                  </thead>
                  <tbody class="divide-y divide-slate-250 bg-white">
                    \${empresasFiltradas.length === 0 ? `
                      <tr>
                        <td colspan="5" class="px-5 py-12 text-center text-slate-400">
                          <i data-lucide="info" class="w-10 h-10 mx-auto mb-3 opacity-30"></i>
                          No se encontraron constructoras que coincidan con la búsqueda.
                        </td>
                      </tr>
                    ` : empresasFiltradas.map(emp => `
                      <tr class="hover:bg-slate-50/80 transition-colors \${!emp.activo ? 'opacity-60 bg-red-50/20' : ''}">
                        <td class="px-5 py-4">
                          <div class="font-extrabold text-sm text-slate-900">\${emp.nombre}</div>
                          <div class="text-[10px] text-slate-500 mt-0.5">NIT: \${emp.nit}</div>
                        </td>
                        <td class="px-5 py-4">
                          <div class="font-semibold text-slate-800 flex items-center gap-2">
                            <span class="w-6 h-6 rounded-lg bg-primary/10 text-primary flex items-center justify-center text-[10px] font-extrabold">
                              \${emp.responsable.charAt(0).toUpperCase()}
                            </span>
                            \${emp.responsable}
                          </div>
                          <div class="text-[10px] text-slate-500 mt-1">\${emp.correo} | Cel: \${emp.celular}</div>
                        </td>
                        <td class="px-5 py-4 text-slate-600">\${emp.direccion}</td>
                        <td class="px-5 py-4 text-slate-650 font-medium">
                          \${new Date(emp.suscripcionInicio).toLocaleDateString('es-ES', { year: 'numeric', month: 'long', day: 'numeric' })}
                        </td>
                        <td class="px-5 py-4 text-center">
                          <div class="flex items-center justify-center gap-3">
                            <span class="px-2.5 py-1 rounded-full text-[10px] font-bold border \${emp.activo ? 'bg-emerald-50 text-emerald-700 border-emerald-250' : 'bg-red-50 text-red-700 border-red-250'}">
                              \${emp.activo ? 'Activa' : 'Inactiva'}
                            </span>
                            <button onclick="iniciarEdicionEmpresa('\${emp.id}')" class="p-2 bg-primary/10 hover:bg-primary/20 text-primary border border-primary/20 rounded-xl transition-all shadow-sm" title="Editar Empresa">
                              <i data-lucide="pencil" class="w-4 h-4"></i>
                            </button>
                            <button onclick="toggleEmpresaEstado('\${emp.id}')" class="p-2 rounded-xl transition-all shadow-sm \${emp.activo ? 'bg-red-50 text-red-600 hover:bg-red-100 border border-red-250' : 'bg-emerald-50 text-emerald-600 hover:bg-emerald-100 border border-emerald-250'}" title="\${emp.activo ? 'Inactivar Empresa' : 'Activar Empresa'}">
                              <i data-lucide="\${emp.activo ? 'power-off' : 'power'}" class="w-4 h-4"></i>
                            </button>
                          </div>
                        </td>
                      </tr>
                    `).join('')}
                  </tbody>
                </table>
              </div>

            </div>

          </div>
        </div>
      `;
    }"""
    content = replace_block(content, "    function renderSuperAdmin(container) {", "    // Handlers SuperAdmin", new_superadmin)

    # 10. Replace renderEmpresaAdmin + renderTabButton functions
    new_empresaadmin = """    function renderEmpresaAdmin(container) {
      const activeEmpresa = AppState.empresas.find(e => e.id === AppState.currentEmpresaId);
      if (!activeEmpresa) {
        container.innerHTML = `<p class="text-slate-600 text-center py-12">Por favor seleccione una empresa activa en la barra superior.</p>`;
        return;
      }

      container.innerHTML = `
        <div class="mb-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-5">
          <div>
            <h2 class="text-2xl font-extrabold text-slate-900 tracking-tight" id="view-title">
              \${AppState.activeTab === 'dashboard' ? 'Rendimientos y Desviaciones' : 
                AppState.activeTab === 'inventario' ? 'Inventario Físico de Bodega' :
                AppState.activeTab === 'usuarios' ? 'Gestión de Gerentes de Proyecto' :
                AppState.activeTab === 'proyectos' ? 'Gestión de Proyectos de Obra' :
                AppState.activeTab === 'tipologias' ? 'Recetas y Tipologías de Obra' : ''}
            </h2>
            <p class="text-xs text-slate-500 mt-1">Constructora: <span class="font-semibold text-slate-700">\${activeEmpresa.nombre}</span></p>
          </div>
        </div>
        <div id="tab-content" class="space-y-6 animate-fade-in"></div>
      `;
      
      const tabContentContainer = document.getElementById('tab-content');
      
      if (AppState.activeTab === 'dashboard') {
        renderEmpresaDashboard(tabContentContainer, activeEmpresa.id);
      } else if (AppState.activeTab === 'inventario') {
        renderInventarioView(tabContentContainer, activeEmpresa.id, false);
      } else if (AppState.activeTab === 'usuarios') {
        renderUsuariosView(tabContentContainer, activeEmpresa.id);
      } else if (AppState.activeTab === 'proyectos') {
        renderProyectosView(tabContentContainer, activeEmpresa.id, false);
      } else if (AppState.activeTab === 'tipologias') {
        renderTipologiasView(tabContentContainer, activeEmpresa.id, false);
      }
    }"""
    content = replace_block(content, "    function renderEmpresaAdmin(container) {", "    function setActiveTab(tabId) {", new_empresaadmin)

    # 11. Replace renderEmpresaDashboard function
    new_dashboard = """    function renderEmpresaDashboard(container, empresaId) {
      const proyectosCompany = AppState.proyectos.filter(p => p.empresaId === empresaId);
      const totalProyectos = proyectosCompany.length;
      
      const alertsCount = AppState.inventarios.filter(inv => 
        inv.empresaId === empresaId && 
        inv.tipo === 'Insumo Consumible' && 
        inv.cantidadActual < (inv.cantidadMaxima * 0.2)
      ).length;

      const totalMovimientos = AppState.timeline.filter(t => t.empresaId === empresaId).length;

      container.innerHTML = `
        <!-- Tarjetas de Resumen General -->
        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div class="bg-white border border-slate-200 p-6 rounded-3xl flex items-center justify-between shadow-sm relative overflow-hidden">
            <div class="absolute top-0 left-0 w-1.5 h-full bg-primary"></div>
            <div>
              <p class="text-slate-500 text-xs font-bold uppercase tracking-wider">Proyectos de Obra</p>
              <h4 class="text-3xl font-extrabold text-slate-900 mt-1.5">\${totalProyectos}</h4>
              <p class="text-[10px] text-slate-400 mt-1 font-semibold">Proyectos activos e históricos</p>
            </div>
            <div class="p-4 bg-primary/10 text-primary rounded-2xl">
              <i data-lucide="folder-kanban" class="w-8 h-8"></i>
            </div>
          </div>

          <div class="bg-white border border-slate-200 p-6 rounded-3xl flex items-center justify-between shadow-sm relative overflow-hidden">
            <div class="absolute top-0 left-0 w-1.5 h-full bg-accent"></div>
            <div>
              <p class="text-slate-500 text-xs font-bold uppercase tracking-wider">Alertas de Inventario</p>
              <h4 class="text-3xl font-extrabold \${alertsCount > 0 ? 'text-accent-dark' : 'text-slate-900'} mt-1.5">\${alertsCount}</h4>
              <p class="text-[10px] text-slate-400 mt-1 font-semibold">Insumos con stock crítico (< 20%)</p>
            </div>
            <div class="p-4 \${alertsCount > 0 ? 'bg-accent/15 text-accent-dark' : 'bg-slate-100 text-slate-400'} rounded-2xl">
              <i data-lucide="alert-triangle" class="w-8 h-8"></i>
            </div>
          </div>

          <div class="bg-white border border-slate-200 p-6 rounded-3xl flex items-center justify-between shadow-sm relative overflow-hidden">
            <div class="absolute top-0 left-0 w-1.5 h-full bg-emerald-500"></div>
            <div>
              <p class="text-slate-500 text-xs font-bold uppercase tracking-wider">Transacciones de Bodega</p>
              <h4 class="text-3xl font-extrabold text-slate-900 mt-1.5">\${totalMovimientos}</h4>
              <p class="text-[10px] text-slate-400 mt-1 font-semibold">Movimientos y salidas reportadas</p>
            </div>
            <div class="p-4 bg-emerald-50 text-emerald-600 rounded-2xl">
              <i data-lucide="arrow-left-right" class="w-8 h-8"></i>
            </div>
          </div>
        </div>

        <!-- Panel de Rendimientos por Proyecto -->
        <div class="bg-white border border-slate-200 p-6 rounded-3xl shadow-sm space-y-6">
          <div>
            <h3 class="text-lg font-bold text-slate-900 flex items-center gap-2">
              <span class="p-2 bg-primary/10 text-primary rounded-xl"><i data-lucide="bar-chart-3" class="w-5 h-5"></i></span>
              Rendimientos de Obra y Análisis de Desviación
            </h3>
            <p class="text-xs text-slate-500 mt-1">Comparativa en tiempo real de consumo real despachado frente al cálculo teórico estimado por tipología.</p>
          </div>

          <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
            \${proyectosCompany.length === 0 ? `
              <div class="col-span-2 text-center py-12 text-slate-450 bg-slate-50 rounded-2xl border border-slate-200">
                <i data-lucide="folder-kanban" class="w-10 h-10 mx-auto mb-3 opacity-30"></i>
                No hay proyectos registrados para esta constructora.
              </div>
            ` : proyectosCompany.map(proyecto => {
              const tipologia = AppState.tipologias.find(t => t.id === proyecto.tipologiaId);
              const rendimientos = calcularDesviacionProyecto(proyecto);
              const tieneAlertas = rendimientos.some(r => r.tieneSobreconsumo);
              const gerente = AppState.usuarios.find(u => u.id === proyecto.gerenteId);

              return `
                <div class="bg-slate-50 rounded-2xl border \${tieneAlertas ? 'border-accent/40 bg-amber-50/50' : 'border-slate-200'} p-5 flex flex-col justify-between hover:border-slate-300 transition-all">
                  
                  <!-- Cabecera de Proyecto -->
                  <div class="flex justify-between items-start gap-4 pb-4 border-b border-slate-200">
                    <div>
                      <h4 class="font-extrabold text-base text-slate-900">\${proyecto.nombre}</h4>
                      <p class="text-[10px] text-slate-500 mt-1 font-bold">
                        Gerente: <span class="text-slate-800 font-extrabold">\${gerente ? gerente.nombre : 'Sin asignar'}</span> | Zona: <span class="text-slate-800 font-extrabold">\${proyecto.localidad}</span>
                      </p>
                    </div>
                    <div class="text-right">
                      <span class="inline-block px-2.5 py-1 rounded-lg bg-white border border-slate-200 text-[10px] font-bold text-slate-700 shadow-sm">
                        \${tipologia ? tipologia.nombre : 'Sin tipología'}
                      </span>
                      <div class="text-[10px] text-slate-500 mt-1.5 font-bold">
                        Meta: <span class="text-slate-900">\${proyecto.metrajeObjetivo} \${tipologia ? tipologia.unidadMedida : ''}</span>
                      </div>
                    </div>
                  </div>

                  <!-- Cuerpo de Rendimientos -->
                  <div class="py-4 space-y-4 flex-grow">
                    \${rendimientos.length === 0 ? `
                      <p class="text-slate-500 text-xs text-center py-4">No hay insumos definidos en la receta de esta tipología.</p>
                    ` : rendimientos.map(rend => `
                      <div class="space-y-1.5">
                        <div class="flex justify-between text-xs font-bold">
                          <span class="text-slate-755">\${rend.nombre}</span>
                          <span class="text-slate-500 text-[11px]">
                            Real: <strong class="\${rend.tieneSobreconsumo ? 'text-accent-dark' : 'text-slate-800'}">\${rend.real}</strong> / Teórico: \${rend.teorico} \${rend.unidad}
                          </span>
                        </div>
                        
                        <!-- Barra de Progreso -->
                        <div class="w-full bg-slate-200 border border-slate-300 rounded-full h-2.5 overflow-hidden">
                          <div class="h-full rounded-full transition-all duration-500 \${rend.tieneSobreconsumo ? 'bg-accent animate-pulse' : 'bg-primary'}" style="width: \${Math.min(100, rend.porcentaje)}%"></div>
                        </div>

                        <!-- Indicadores de estado -->
                        <div class="flex justify-between items-center text-[10px] text-slate-500 font-bold">
                          <span>\${rend.porcentaje.toFixed(0)}% del estimado</span>
                          \${rend.tieneSobreconsumo ? `
                            <span class="text-accent-dark font-extrabold flex items-center gap-1 bg-accent/15 px-2 py-0.5 rounded-lg border border-accent/20">
                              <i data-lucide="alert-triangle" class="w-3.5 h-3.5 inline"></i> SOBRECONSUMO
                            </span>
                          ` : `
                            <span class="text-emerald-600 flex items-center gap-0.5"><i data-lucide="check" class="w-3.5 h-3.5 inline"></i> Óptimo</span>
                          `}
                        </div>
                      </div>
                    `).join('')}
                  </div>

                </div>
              `;
            }).join('')}
          </div>
        </div>
      `;
    }"""
    content = replace_block(content, "    function renderEmpresaDashboard(container, empresaId) {", "    // --- TAB: GESTIÓN DE USUARIOS / GERENTES DE PROYECTO (SOLO ADMIN DE EMPRESA) ---", new_dashboard)

    # 12. Replace renderUsuariosView function
    new_usuarios = """    function renderUsuariosView(container, empresaId) {
      const gerentesCompany = AppState.usuarios.filter(u => u.empresaId === empresaId && u.role === 'GERENTE');

      container.innerHTML = `
        <div class="grid grid-cols-1 xl:grid-cols-3 gap-6">
          
          <!-- Crear Gerente -->
          <div class="bg-white border border-slate-200 p-6 rounded-3xl shadow-sm flex flex-col h-fit">
            <h3 class="text-base font-extrabold text-slate-900 mb-5 flex items-center gap-2 border-b border-slate-100 pb-4">
              <span class="p-2 bg-primary/10 text-primary rounded-xl"><i data-lucide="user-plus" class="w-4 h-4"></i></span>
              Registrar Gerente
            </h3>
            
            <form id="form-crear-gerente" onsubmit="crearGerenteHandler(event, '\${empresaId}')" class="space-y-4">
              <div>
                <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Nombre Completo *</label>
                <input type="text" id="gerente-nombre" required class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-800 text-sm focus:border-primary outline-none transition-all" placeholder="Ej: Carlos Alberto Gómez">
              </div>
              <div>
                <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Correo de Acceso (Usuario) *</label>
                <input type="email" id="gerente-username" required class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-800 text-sm focus:border-primary outline-none transition-all" placeholder="Ej: gerente.carlos@elsol.com">
              </div>
              <div>
                <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Clave de Acceso Temporal *</label>
                <input type="text" id="gerente-password" required class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-800 text-sm focus:border-primary outline-none transition-all" placeholder="Ej: clave123">
              </div>
              <button type="submit" class="w-full bg-primary hover:bg-primary-dark text-white font-bold py-3.5 px-4 rounded-xl transition-all shadow-md active:scale-[0.98] flex justify-center items-center gap-2 mt-4 text-xs tracking-wider uppercase">
                <span>Registrar Gerente</span>
                <i data-lucide="plus" class="w-4 h-4"></i>
              </button>
            </form>
          </div>

          <!-- Listado de Gerentes -->
          <div class="xl:col-span-2 bg-white border border-slate-200 p-6 rounded-3xl shadow-sm flex flex-col">
            <h3 class="text-base font-extrabold text-slate-900 mb-5 flex items-center gap-2 border-b border-slate-100 pb-4">
              <span class="p-2 bg-emerald-50 text-emerald-600 rounded-xl border border-emerald-100"><i data-lucide="users-round" class="w-4 h-4"></i></span>
              Gerentes Registrados
            </h3>
            
            <div class="overflow-x-auto rounded-2xl border border-slate-200 custom-scroll flex-grow">
              <table class="w-full text-xs text-left">
                <thead class="text-[10px] font-bold text-slate-500 uppercase bg-slate-50 border-b border-slate-200 tracking-wider">
                  <tr>
                    <th class="px-5 py-4">Gerente de Proyecto</th>
                    <th class="px-5 py-4">Usuario de Simulación</th>
                    <th class="px-5 py-4">Proyectos a Cargo</th>
                    <th class="px-5 py-4 text-center">Acciones</th>
                  </tr>
                </thead>
                <tbody class="divide-y divide-slate-200 bg-white">
                  \${gerentesCompany.length === 0 ? `
                    <tr>
                      <td colspan="4" class="px-5 py-12 text-center text-slate-400">
                        No hay gerentes de proyecto registrados para esta empresa.
                      </td>
                    </tr>
                  ` : gerentesCompany.map(ger => {
                    const proyectosAsignados = AppState.proyectos.filter(p => p.gerenteId === ger.id).map(p => p.nombre);
                    return `
                      <tr class="hover:bg-slate-50/80 transition-colors">
                        <td class="px-5 py-4 font-bold text-slate-900 text-sm">\${ger.nombre}</td>
                        <td class="px-5 py-4 text-slate-550 font-bold">\${ger.username}</td>
                        <td class="px-5 py-4">
                          \${proyectosAsignados.length === 0 
                            ? '<span class="text-slate-400 italic font-medium">Ninguno</span>' 
                            : `<div class="flex flex-wrap gap-1.5">\${proyectosAsignados.map(name => `<span class="bg-slate-100 border border-slate-200 px-2 py-0.5 rounded-lg text-[10px] font-bold text-slate-700 truncate max-w-[150px]" title="\${name}">\${name}</span>`).join('')}</div>`}
                        </td>
                        <td class="px-5 py-4 text-center">
                          <button onclick="eliminarGerenteHandler('\${ger.id}')" class="p-2 bg-red-50 hover:bg-red-100 text-red-600 border border-red-200 rounded-xl transition-all shadow-sm" title="Eliminar Gerente">
                            <i data-lucide="trash-2" class="w-4 h-4"></i>
                          </button>
                        </td>
                      </tr>
                    `;
                  }).join('')}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      `;
    }"""
    content = replace_block(content, "    function renderUsuariosView(container, empresaId) {", "    function crearGerenteHandler(e, empresaId) {", new_usuarios)

    # 13. Replace renderProyectosView function
    new_proyectos = """    function renderProyectosView(container, empresaId, esGerente) {
      const proyectosCompany = AppState.proyectos.filter(p => p.empresaId === empresaId);
      const tipologiasCompany = AppState.tipologias.filter(t => t.empresaId === empresaId);
      const gerentesCompany = AppState.usuarios.filter(u => u.empresaId === empresaId && u.role === 'GERENTE');

      container.innerHTML = `
        <div class="grid grid-cols-1 xl:grid-cols-3 gap-6">
          
          <!-- Crear Proyecto -->
          <div class="bg-white border border-slate-200 p-6 rounded-3xl shadow-sm flex flex-col h-fit">
            <h3 class="text-base font-extrabold text-slate-900 mb-5 flex items-center gap-2 border-b border-slate-100 pb-4">
              <span class="p-2 bg-primary/10 text-primary rounded-xl"><i data-lucide="folder-plus" class="w-4 h-4"></i></span>
              Crear Nuevo Proyecto
            </h3>
            
            <form id="form-crear-proyecto" onsubmit="crearProyectoHandler(event, '\${empresaId}')" class="space-y-4">
              <div>
                <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Nombre del Proyecto *</label>
                <input type="text" id="proj-nombre" required class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-800 text-sm focus:border-primary outline-none transition-all" placeholder="Ej: Obra Edificio Terrana">
              </div>
              <div class="grid grid-cols-2 gap-4">
                <div>
                  <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Localidad / Zona *</label>
                  <input type="text" id="proj-localidad" required class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-800 text-sm focus:border-primary outline-none transition-all" placeholder="Ej: Sur">
                </div>
                <div>
                  <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Metraje Objetivo *</label>
                  <input type="number" id="proj-metraje" min="1" step="any" required class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-800 text-sm focus:border-primary outline-none" placeholder="Ej: 150">
                </div>
              </div>
              <div>
                <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Tipología / Receta Base *</label>
                <select id="proj-tipologia" required class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-700 text-sm focus:border-primary outline-none">
                  <option value="">Seleccione Receta...</option>
                  \${tipologiasCompany.map(t => `<option value="\${t.id}">\${t.nombre} (\${t.unidadMedida})</option>`).join('')}
                </select>
              </div>
              <div>
                <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Gerente Responsable *</label>
                <select id="proj-gerente" required class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-700 text-sm focus:border-primary outline-none">
                  <option value="">Seleccione Responsable...</option>
                  \${gerentesCompany.map(g => `<option value="\${g.id}">\${g.nombre}</option>`).join('')}
                </select>
              </div>
              <button type="submit" class="w-full bg-primary hover:bg-primary-dark text-white font-bold py-3.5 px-4 rounded-xl transition-all shadow-md active:scale-[0.98] flex justify-center items-center gap-2 mt-4 text-xs tracking-wider uppercase">
                <span>Registrar Proyecto</span>
                <i data-lucide="plus" class="w-4 h-4"></i>
              </button>
            </form>
          </div>

          <!-- Listado de Proyectos -->
          <div class="xl:col-span-2 bg-white border border-slate-200 p-6 rounded-3xl shadow-sm flex flex-col">
            <h3 class="text-base font-extrabold text-slate-900 mb-5 flex items-center gap-2 border-b border-slate-100 pb-4">
              <span class="p-2 bg-primary/10 text-primary rounded-xl"><i data-lucide="folder-kanban" class="w-4 h-4"></i></span>
              Proyectos Registrados
            </h3>
            
            <div class="overflow-x-auto rounded-2xl border border-slate-200 custom-scroll flex-grow">
              <table class="w-full text-xs text-left">
                <thead class="text-[10px] font-bold text-slate-500 uppercase bg-slate-50 border-b border-slate-200 tracking-wider">
                  <tr>
                    <th class="px-5 py-4">Proyecto</th>
                    <th class="px-5 py-4">Tipología</th>
                    <th class="px-5 py-4">Objetivo</th>
                    <th class="px-5 py-4">Gerente Responsable</th>
                    <th class="px-5 py-4 text-center">Acciones</th>
                  </tr>
                </thead>
                <tbody class="divide-y divide-slate-200 bg-white">
                  \${proyectosCompany.length === 0 ? `
                    <tr>
                      <td colspan="5" class="px-5 py-12 text-center text-slate-400">
                        No hay proyectos creados aún.
                      </td>
                    </tr>
                  ` : proyectosCompany.map(p => {
                    const tip = AppState.tipologias.find(t => t.id === p.tipologiaId);
                    const ger = AppState.usuarios.find(u => u.id === p.gerenteId);
                    return `
                      <tr class="hover:bg-slate-50/80 transition-colors">
                        <td class="px-5 py-4">
                          <div class="font-bold text-slate-900 text-sm">\${p.nombre}</div>
                          <div class="text-[10px] text-slate-500 mt-0.5 font-semibold">Zona: \${p.localidad}</div>
                        </td>
                        <td class="px-5 py-4 text-slate-700 font-semibold">\${tip ? tip.nombre : 'N/A'}</td>
                        <td class="px-5 py-4 text-slate-900 font-bold">\${p.metrajeObjetivo} \${tip ? tip.unidadMedida : ''}</td>
                        <td class="px-5 py-4 text-slate-550 font-bold">\${ger ? ger.nombre : 'Sin Gerente'}</td>
                        <td class="px-5 py-4 text-center">
                          <button onclick="eliminarProyectoHandler('\${p.id}')" class="p-2 bg-red-50 hover:bg-red-100 text-red-650 border border-red-200 rounded-xl transition-all shadow-sm" title="Eliminar Proyecto">
                            <i data-lucide="trash-2" class="w-4 h-4"></i>
                          </button>
                        </td>
                      </tr>
                    `;
                  }).join('')}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      `;
    }"""
    content = replace_block(content, "    function renderProyectosView(container, empresaId, esGerente) {", "    function crearProyectoHandler(e, empresaId) {", new_proyectos)

    # 14. Replace renderTipologiasView function
    new_tipologias = """    function renderTipologiasView(container, empresaId, esGerente) {
      const tipologiasCompany = AppState.tipologias.filter(t => t.empresaId === empresaId);
      const insumosDisponibles = AppState.inventarios.filter(inv => inv.empresaId === empresaId && inv.tipo === 'Insumo Consumible');

      container.innerHTML = `
        <div class="grid grid-cols-1 xl:grid-cols-3 gap-6">
          
          <!-- Form Crear Receta -->
          <div class="xl:col-span-1 bg-white border border-slate-200 p-6 rounded-3xl shadow-sm flex flex-col h-fit">
            <h3 class="text-base font-extrabold text-slate-900 mb-5 flex items-center gap-2 border-b border-slate-100 pb-4">
              <span class="p-2 bg-primary/10 text-primary rounded-xl"><i data-lucide="notepad-text" class="w-4 h-4"></i></span>
              Crear Nueva Receta
            </h3>
            
            <div class="space-y-4">
              <div>
                <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Nombre de la Tipología *</label>
                <input type="text" id="recipe-nombre" required class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-800 text-sm focus:border-primary outline-none transition-all" placeholder="Ej: Placa de Concreto C25">
              </div>
              
              <div>
                <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Unidad de Medida Principal *</label>
                <select id="recipe-unidad" class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-700 text-sm focus:border-primary outline-none transition-all">
                  <option value="m2">Metro Cuadrado (m2)</option>
                  <option value="ml">Metro Lineal (ml)</option>
                  <option value="m3">Metro Cúbico (m3)</option>
                  <option value="unidad">Unidad / Pieza</option>
                </select>
              </div>

              <!-- Subformulario Agregar Insumo -->
              <div class="bg-slate-50 p-4 rounded-2xl border border-slate-200 space-y-3">
                <p class="text-xs font-bold text-slate-800">Añadir Insumo Requerido</p>
                <div>
                  <select id="recipe-insumo-select" class="w-full bg-white border border-slate-350 rounded-xl px-3 py-2 text-slate-700 text-xs focus:border-primary outline-none">
                    <option value="">Seleccione Insumo de Bodega...</option>
                    \${insumosDisponibles.map(inv => `<option value="\${inv.nombreTecnico}" data-unidad="\${inv.unidad}">\${inv.nombreTecnico} (\${inv.unidad})</option>`).join('')}
                  </select>
                </div>
                <div class="flex space-x-2">
                  <input type="number" id="recipe-insumo-qty" min="0.01" step="any" class="flex-grow bg-white border border-slate-350 rounded-xl px-3 py-2 text-slate-800 text-xs focus:border-primary outline-none" placeholder="Cant. Requerida">
                  <button type="button" onclick="agregarInsumoRecetaTemporal()" class="bg-slate-100 hover:bg-slate-200 text-slate-700 border border-slate-200 font-bold px-4 py-2 rounded-xl transition-all shadow-sm active:scale-95">
                    <i data-lucide="plus" class="w-4 h-4"></i>
                  </button>
                </div>
              </div>

              <!-- Lista Temporal de Insumos -->
              <div class="bg-slate-50 p-3 rounded-2xl border border-slate-200">
                <p class="text-[10px] font-bold text-slate-500 mb-2 uppercase tracking-wide">Resumen de Insumos Cargados</p>
                <ul id="recipe-temp-list" class="space-y-1.5 max-h-32 overflow-y-auto custom-scroll">
                  <!-- Inyectado dinámicamente -->
                </ul>
              </div>

              <button type="button" onclick="guardarTipologiaHandler('\${empresaId}')" class="w-full bg-accent hover:bg-accent-dark text-slate-900 font-extrabold py-3.5 px-4 rounded-xl transition-all shadow-sm active:scale-[0.98] flex justify-center items-center gap-2 text-xs tracking-wider uppercase">
                <span>Guardar Receta</span>
                <i data-lucide="save" class="w-4 h-4"></i>
              </button>
            </div>
          </div>

          <!-- Listado de Recetas -->
          <div class="xl:col-span-2 bg-white border border-slate-200 p-6 rounded-3xl shadow-sm flex flex-col">
            <h3 class="text-base font-extrabold text-slate-900 mb-5 flex items-center gap-2 border-b border-slate-100 pb-4">
              <span class="p-2 bg-primary/10 text-primary rounded-xl"><i data-lucide="notepad-text" class="w-4 h-4"></i></span>
              Recetas y Tipologías de Obra
            </h3>
            
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4 flex-grow">
              \${tipologiasCompany.length === 0 ? `
                <div class="col-span-2 text-center py-12 text-slate-450 bg-slate-50 rounded-2xl border border-slate-200">No hay tipologías registradas.</div>
              ` : tipologiasCompany.map(t => `
                <div class="bg-slate-50 p-5 rounded-2xl border border-slate-200 hover:border-slate-350 transition-all flex flex-col justify-between shadow-sm">
                  <div>
                    <div class="flex justify-between items-start gap-4">
                      <h4 class="font-extrabold text-sm text-slate-900">\${t.nombre}</h4>
                      <span class="bg-white border border-slate-200 text-[10px] font-bold px-2 py-0.5 rounded text-slate-650 shadow-sm">Por \${t.unidadMedida}</span>
                    </div>
                    <ul class="mt-4 space-y-1.5">
                      \${t.insumosBase.map(ins => `
                        <li class="flex justify-between text-xs border-b border-slate-200 pb-1 text-slate-600">
                          <span>\${ins.nombreTecnico}</span>
                          <span class="font-extrabold text-primary">\${ins.cantidadPorUnidad} \${ins.unidad}</span>
                        </li>
                      `).join('')}
                    </ul>
                  </div>
                  <div class="mt-4 pt-3 border-t border-slate-200 flex justify-end">
                    <button onclick="eliminarTipologiaHandler('\${t.id}')" class="text-xs font-bold text-red-650 hover:text-red-750 flex items-center gap-1">
                      <i data-lucide="trash-2" class="w-3.5 h-3.5"></i> Eliminar receta
                    </button>
                  </div>
                </div>
              `).join('')}
            </div>
          </div>
        </div>
      `;
      renderRecipeTempList();
    }"""
    content = replace_block(content, "    function renderTipologiasView(container, empresaId, esGerente) {", "    function renderRecipeTempList() {", new_tipologias)

    # 15. Replace renderRecipeTempList function
    new_temp_list = """    function renderRecipeTempList() {
      const el = document.getElementById('recipe-temp-list');
      if (!el) return;
      el.innerHTML = '';
      
      if (tempInsumosReceta.length === 0) {
        el.innerHTML = `<li class="text-[10px] text-slate-400 text-center py-3">Agrega insumos a la receta</li>`;
        return;
      }
      
      tempInsumosReceta.forEach((item, idx) => {
        const li = document.createElement('li');
        li.className = "flex justify-between items-center text-xs bg-white p-2.5 rounded-xl border border-slate-200";
        li.innerHTML = `
          <span class="text-slate-800 truncate mr-2 font-bold">\${item.nombreTecnico}</span>
          <div class="flex items-center space-x-3 shrink-0">
            <span class="font-extrabold text-primary">\${item.cantidadPorUnidad} \${item.unidad}</span>
            <button onclick="removerInsumoRecetaTemporal(\${idx})" class="text-red-600 hover:text-red-750 p-1 hover:bg-red-50 rounded-lg">
              <i data-lucide="x" class="w-3.5 h-3.5"></i>
            </button>
          </div>
        `;
        el.appendChild(li);
      });
      lucide.createIcons();
    }"""
    content = replace_block(content, "    function renderRecipeTempList() {", "    function agregarInsumoRecetaTemporal() {", new_temp_list)

    # 16. Replace renderInventarioView function
    new_inventario = """    function renderInventarioView(container, empresaId, esGerente) {
      const inventarioCompany = AppState.inventarios.filter(inv => inv.empresaId === empresaId);
      
      const filteredInv = inventarioCompany.filter(item => {
        const matchesFrente = AppState.filtroFrente === 'Todos' || item.frenteDeObra === AppState.filtroFrente;
        const matchesSearch = item.nombreTecnico.toLowerCase().includes(AppState.searchInventario.toLowerCase()) || 
                              item.id.toLowerCase().includes(AppState.searchInventario.toLowerCase()) ||
                              item.ubicacion.toLowerCase().includes(AppState.searchInventario.toLowerCase());
        return matchesFrente && matchesSearch;
      });

      container.innerHTML = `
        <!-- Filtros superiores -->
        <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-white p-4 rounded-2xl border border-slate-200 shadow-sm">
          
          <!-- Frente de Obra Filtros -->
          <div class="flex items-center space-x-2 overflow-x-auto custom-scroll py-1">
            <span class="text-xs font-bold text-slate-500 uppercase tracking-wider whitespace-nowrap">Frente de Obra:</span>
            <div class="flex space-x-1.5">
              \${['Todos', 'Norte', 'Sur', 'Centro'].map(f => `
                <button onclick="setFiltroFrente('\${f}')" class="px-3.5 py-1.5 rounded-xl text-xs font-bold transition-all \${
                  AppState.filtroFrente === f 
                    ? 'bg-primary text-white shadow-sm' 
                    : 'text-slate-500 hover:text-slate-900 hover:bg-slate-100'
                }">
                  \${f}
                </button>
              `).join('')}
            </div>
          </div>

          <!-- Buscador -->
          <div class="relative min-w-[280px] w-full md:w-auto">
            <i data-lucide="search" class="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400"></i>
            <input type="text" oninput="onSearchInventario(this.value)" value="\${AppState.searchInventario}" class="bg-white border border-slate-350 rounded-xl pl-10 pr-4 py-2.5 text-xs text-slate-800 focus:outline-none focus:border-primary w-full" placeholder="Buscar por Nombre, ID, Ubicación...">
          </div>
        </div>

        <!-- Grid de Items -->
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          \${filteredInv.length === 0 ? `
            <div class="col-span-full text-center py-12 text-slate-450 bg-white border border-slate-200 rounded-3xl">
              No se encontraron elementos de inventario.
            </div>
          ` : filteredInv.map(activo => {
            const esInsumo = activo.tipo === "Insumo Consumible";
            let porcentajeStock = 0;
            let requiereReabastecimiento = false;
            
            if (esInsumo && activo.cantidadMaxima) {
              porcentajeStock = (activo.cantidadActual / activo.cantidadMaxima) * 100;
              requiereReabastecimiento = porcentajeStock < 20;
            }

            return `
              <div class="bg-white rounded-2xl overflow-hidden border border-slate-200 hover:border-slate-350 transition-all flex flex-col group relative shadow-sm">
                
                <!-- Imagen e Insignia -->
                <div class="h-44 w-full relative bg-slate-50 shrink-0 border-b border-slate-100">
                  <img src="\${activo.imagen}" alt="\${activo.nombreTecnico}" class="w-full h-full object-cover opacity-80 group-hover:opacity-95 transition-opacity" onerror="this.src='https://images.unsplash.com/photo-1587293852726-70cdb56c2866?auto=format&fit=crop&w=300&q=80'">
                  <div class="absolute top-3 right-3">
                    <span class="px-2.5 py-1 rounded-full text-[9px] font-extrabold uppercase tracking-wider shadow shadow-slate-900/10 border bg-white/95 text-slate-700 border-slate-200">
                      \${esInsumo ? 'Insumo' : activo.estado}
                    </span>
                  </div>
                </div>

                <!-- Info Detalle -->
                <div class="p-5 flex flex-col flex-grow justify-between">
                  <div class="space-y-2">
                    <h4 class="font-extrabold text-base text-slate-900 truncate">\${activo.nombreTecnico}</h4>
                    <div class="flex items-center text-slate-500 text-xs gap-1.5 font-bold">
                      <i data-lucide="map-pin" class="w-4 h-4 text-slate-400"></i>
                      <span class="truncate">\${activo.ubicacion}</span>
                    </div>
                  </div>

                  \${esInsumo ? `
                    <div class="mt-4 bg-slate-50 p-3 rounded-xl border border-slate-200 space-y-1.5">
                      <div class="flex justify-between text-[10px] font-bold">
                        <span class="\${requiereReabastecimiento ? 'text-accent-dark' : 'text-slate-500'} uppercase">Stock Disponible</span>
                        <span class="text-slate-900">\${activo.cantidadActual} / \${activo.cantidadMaxima} \${activo.unidad}</span>
                      </div>
                      <div class="w-full bg-slate-200 rounded-full h-2 overflow-hidden border border-slate-300">
                        <div class="h-2 rounded-full transition-all duration-500 \${requiereReabastecimiento ? 'bg-accent animate-pulse' : 'bg-primary'}" style="width: \${Math.max(0, Math.min(100, porcentajeStock))}%"></div>
                      </div>
                      \${requiereReabastecimiento ? `
                        <p class="text-[9px] text-accent-dark font-extrabold flex items-center gap-1">
                          <i data-lucide="alert-triangle" class="w-3.5 h-3.5"></i> Stock Crítico (Reabastecer)
                        </p>
                      ` : ''}
                    </div>
                  ` : ''}

                  <!-- Detalle de ID y Frente -->
                  <div class="mt-5 pt-3 border-t border-slate-100 flex justify-between text-[10px] text-slate-400 font-bold uppercase tracking-wider">
                    <span>ID: \${activo.id}</span>
                    <span>Frente: \${activo.frenteDeObra}</span>
                  </div>
                </div>

              </div>
            `;
          }).join('')}
        </div>
      `;
    }"""
    content = replace_block(content, "    function renderInventarioView(container, empresaId, esGerente) {", "    function setFiltroFrente(frente) {", new_inventario)

    # 17. Replace renderGerenteProyecto function
    new_gerenteproyecto = """    function renderGerenteProyecto(container) {
      const activeEmpresa = AppState.empresas.find(e => e.id === AppState.currentEmpresaId);
      if (!activeEmpresa) {
        container.innerHTML = `<p class="text-slate-650 text-center py-12">Seleccione una empresa en la barra superior.</p>`;
        return;
      }

      const activeGerente = AppState.usuarios.find(u => u.id === AppState.currentGerenteId && u.empresaId === AppState.currentEmpresaId);

      container.innerHTML = `
        <div class="mb-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-5">
          <div>
            <h2 class="text-2xl font-extrabold text-slate-900 tracking-tight" id="view-title">
              \${AppState.activeTab === 'dashboard' ? 'Rendimientos de Obra' : 
                AppState.activeTab === 'inventario' ? 'Inventario de Obra' :
                AppState.activeTab === 'operaciones' ? 'Reportar Movimiento / Bodega' :
                AppState.activeTab === 'proyectos' ? 'Gestión de Proyectos' :
                AppState.activeTab === 'tipologias' ? 'Recetas de Obra' : ''}
            </h2>
            <p class="text-xs text-slate-500 mt-1">Gerente: <span class="font-semibold text-slate-700">\${activeGerente ? activeGerente.nombre : 'Sin asignar'}</span> | Constructora: <span class="font-semibold text-slate-700">\${activeEmpresa.nombre}</span></p>
          </div>
        </div>
        <div id="tab-content" class="space-y-6 animate-fade-in"></div>
      `;
      
      const tabContentContainer = document.getElementById('tab-content');

      if (!activeGerente) {
        tabContentContainer.innerHTML = `
          <div class="bg-amber-50 border border-amber-200 rounded-2xl p-6 text-center text-amber-800">
            <i data-lucide="alert-circle" class="w-12 h-12 mx-auto mb-4 text-amber-600"></i>
            <h4 class="font-extrabold text-lg mb-1">Sin Cuenta de Gerente</h4>
            <p class="text-xs text-amber-700">No hay gerentes de proyecto registrados en la empresa actual. Registre una cuenta desde el rol "Empresa Admin" para poder simular las operaciones.</p>
          </div>
        `;
        lucide.createIcons();
        return;
      }
      
      if (AppState.activeTab === 'dashboard') {
        renderEmpresaDashboard(tabContentContainer, activeEmpresa.id);
      } else if (AppState.activeTab === 'inventario') {
        renderInventarioView(tabContentContainer, activeEmpresa.id, true);
      } else if (AppState.activeTab === 'operaciones') {
        renderOperacionesView(tabContentContainer, activeEmpresa.id, activeGerente);
      } else if (AppState.activeTab === 'proyectos') {
        renderProyectosView(tabContentContainer, activeEmpresa.id, true);
      } else if (AppState.activeTab === 'tipologias') {
        renderTipologiasView(tabContentContainer, activeEmpresa.id, true);
      }
    }"""
    content = replace_block(content, "    function renderGerenteProyecto(container) {", "    // --- TAB: OPERACIONES DE BODEGA / MOVIMIENTOS (EXCLUSIVO GERENTE/OPERACIONES) ---", new_gerenteproyecto)

    # 18. Replace renderOperacionesView function
    new_operaciones = """    function renderOperacionesView(container, empresaId, gerenteObj) {
      const inventarios = AppState.inventarios.filter(inv => inv.empresaId === empresaId);
      const proyectos = AppState.proyectos.filter(p => p.empresaId === empresaId);
      const timelineLocal = AppState.timeline.filter(t => t.empresaId === empresaId);
      
      const activosBodega = inventarios.filter(i => i.tipo === 'Activo Fijo' && i.estado === 'Bodega');
      const insumosDisponibles = inventarios.filter(i => i.tipo === 'Insumo Consumible' && i.cantidadActual > 0);

      container.innerHTML = `
        <div class="grid grid-cols-1 xl:grid-cols-3 gap-6">
          
          <!-- Lado Izquierdo: Formularios Salida y Abastecimiento -->
          <div class="space-y-6 xl:col-span-1 flex flex-col">
            
            <!-- Selector de Operación (Salida vs Entrada) -->
            <div class="flex bg-slate-100 border border-slate-200 p-1 rounded-2xl shadow-sm shrink-0">
              <button onclick="setSubTabOperacion('salida')" id="btn-subtab-salida" class="flex-1 py-3 text-xs font-bold uppercase tracking-wider rounded-xl transition-all flex items-center justify-center gap-2 bg-primary text-white shadow-sm">
                <i data-lucide="package-search" class="w-4 h-4"></i>
                Salida / Consumo
              </button>
              <button onclick="setSubTabOperacion('entrada')" id="btn-subtab-entrada" class="flex-1 py-3 text-xs font-bold uppercase tracking-wider rounded-xl transition-all flex items-center justify-center gap-2 text-slate-500 hover:text-slate-800">
                <i data-lucide="box" class="w-4 h-4"></i>
                Abastecimiento
              </button>
            </div>

            <!-- Form 1: Reportar Salida / Despacho -->
            <div id="form-salida-container" class="bg-white border border-slate-200 p-6 rounded-3xl shadow-sm space-y-4 flex-grow">
              <h3 class="text-base font-extrabold text-slate-900 flex items-center gap-2 pb-3 border-b border-slate-100">
                <span class="text-primary"><i data-lucide="package-search" class="w-5 h-5"></i></span>
                Reportar Salida
              </h3>
              
              <form onsubmit="registrarSalidaHandler(event, '\${empresaId}', '\${gerenteObj.nombre}')" class="space-y-4">
                <div>
                  <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Seleccionar Recurso *</label>
                  <select id="salida-recurso" required onchange="onSalidaRecursoChange(this.value, '\${empresaId}')" class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-850 text-sm focus:border-primary outline-none">
                    <option value="">Seleccione Activo o Insumo...</option>
                    <optgroup label="Equipos en Bodega">
                      \${activosBodega.map(a => `<option value="\${a.id}" data-tipo="activo">\${a.id} - \${a.nombreTecnico}</option>`).join('')}
                    </optgroup>
                    <optgroup label="Insumos Disponibles">
                      \${insumosDisponibles.map(i => `<option value="\${i.id}" data-tipo="insumo">\${i.nombreTecnico} (Disp: \${i.cantidadActual} \${i.unidad})</option>`).join('')}
                    </optgroup>
                  </select>
                </div>

                <!-- Campo Cantidad -->
                <div id="salida-qty-container" class="hidden">
                  <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase" id="salida-qty-label">Cantidad a Retirar *</label>
                  <input type="number" id="salida-qty" min="0.01" step="any" class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-800 text-sm focus:border-primary outline-none" placeholder="Digite cantidad...">
                </div>

                <div>
                  <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Proyecto Destino *</label>
                  <select id="salida-proyecto" required class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-700 text-sm focus:border-primary outline-none">
                    <option value="">Seleccione Proyecto...</option>
                    \${proyectos.map(p => `<option value="\${p.nombre}">\${p.nombre} (\${p.localidad})</option>`).join('')}
                  </select>
                </div>

                <div>
                  <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Nota / Desafío Técnico *</label>
                  <textarea id="salida-nota" required class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-800 text-sm focus:border-primary outline-none h-20 resize-none" placeholder="Describa el motivo, ej: Vaciado de losa, etc."></textarea>
                </div>

                <button type="submit" class="w-full bg-primary hover:bg-primary-dark text-white font-bold py-3.5 px-4 rounded-xl transition-all shadow-sm active:scale-[0.98] flex justify-center items-center gap-2 mt-4 text-xs tracking-wider uppercase">
                  <span id="btn-salida-text">Reportar Despacho</span>
                  <i data-lucide="send" class="w-4 h-4"></i>
                </button>
              </form>
            </div>

            <!-- Form 2: Registrar Entrada / Abastecimiento (Oculto por defecto) -->
            <div id="form-entrada-container" class="bg-white border border-slate-200 p-6 rounded-3xl shadow-sm space-y-4 flex-grow hidden">
              <h3 class="text-base font-extrabold text-slate-900 flex items-center gap-2 pb-3 border-b border-slate-100">
                <span class="text-emerald-600"><i data-lucide="box" class="w-5 h-5"></i></span>
                Abastecimiento de Insumo
              </h3>
              
              <form onsubmit="registrarEntradaHandler(event, '\${empresaId}', '\${gerenteObj.nombre}')" class="space-y-4">
                <div>
                  <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Nombre del Insumo *</label>
                  <input type="text" id="entrada-nombre" list="list-insumos-empresa" required class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-800 text-sm focus:border-primary outline-none transition-all" placeholder="Ej: Cemento Portland Tipo 1, Clavos...">
                  <datalist id="list-insumos-empresa">
                    \${inventarios.filter(i=>i.tipo==='Insumo Consumible').map(i=>`<option value="\${i.nombreTecnico}">`).join('')}
                  </datalist>
                </div>

                <div class="flex space-x-4">
                  <div class="flex-grow">
                    <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Cantidad a Ingresar *</label>
                    <input type="number" id="entrada-qty" min="0.1" step="any" required class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-800 text-sm focus:border-primary outline-none" placeholder="Ej: 50">
                  </div>
                  <div class="w-1/3">
                    <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Unidad *</label>
                    <select id="entrada-unidad" class="w-full bg-white border border-slate-350 rounded-xl px-3 py-3.5 text-slate-700 text-xs focus:border-primary outline-none">
                      <option value="sacos">Sacos</option>
                      <option value="unidades">Unidades</option>
                      <option value="kg">Kg</option>
                      <option value="m3">m³</option>
                      <option value="litros">Litros</option>
                    </select>
                  </div>
                </div>

                <div>
                  <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Nota / Proveedor</label>
                  <input type="text" id="entrada-proveedor" class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-800 text-sm focus:border-primary outline-none" placeholder="Ej: Argos S.A. - Remisión #2502">
                </div>

                <button type="submit" class="w-full bg-emerald-600 hover:bg-emerald-700 text-white font-bold py-3.5 px-4 rounded-xl transition-all shadow-sm active:scale-[0.98] flex justify-center items-center gap-2 mt-4 text-xs tracking-wider uppercase">
                  <span>Registrar Entrada</span>
                  <i data-lucide="plus-circle" class="w-4 h-4"></i>
                </button>
              </form>
            </div>

          </div>

          <!-- Lado Derecho: Timeline / Historial de Movimientos -->
          <div class="xl:col-span-2 bg-white border border-slate-200 p-6 rounded-3xl shadow-sm flex flex-col">
            <h3 class="text-base font-extrabold text-slate-900 mb-5 flex items-center gap-2 border-b border-slate-100 pb-4">
              <span class="p-2 bg-primary/10 text-primary rounded-xl"><i data-lucide="clock" class="w-4 h-4"></i></span>
              Log de Obra (Historial de Movimientos)
            </h3>
            
            <div class="flex-grow space-y-6 relative overflow-y-auto max-h-[600px] custom-scroll pr-2 pl-4 py-2 border-l border-slate-200">
              
              <!-- Si hay eventos en cola offline, listarlos al inicio como pendientes -->
              \${AppState.offlineQueue.filter(t => t.empresaId === empresaId).map(evt => `
                <div class="relative bg-accent/5 border border-accent/25 p-4 rounded-2xl animate-pulse">
                  <div class="absolute -left-[23px] top-[18px] w-2.5 h-2.5 rounded-full bg-accent border-4 border-white"></div>
                  <div class="flex justify-between items-start gap-4">
                    <div>
                      <span class="text-[9px] font-bold uppercase tracking-wider text-accent-dark bg-accent/15 px-2 py-0.5 rounded border border-accent/20">Offline Pendiente</span>
                      <h4 class="font-extrabold text-sm text-slate-900 mt-1">\${evt.tipoEvento === 'Consumo' ? 'Despacho' : 'Ingreso'}: \${evt.activoNombre}</h4>
                      <p class="text-xs text-slate-600 mt-1">Cant: <strong class="text-slate-900 font-bold">\${evt.cantidad} \${evt.unidad}</strong> \${evt.proyectoDestino ? `para \${evt.proyectoDestino}` : ''}</p>
                      <p class="text-[10px] text-slate-500 mt-1.5 italic font-medium">"\${evt.desafioTecnico}"</p>
                    </div>
                    <span class="text-[10px] text-slate-450 font-bold">\${new Date(evt.fecha).toLocaleTimeString()}</span>
                  </div>
                </div>
              `).join('')}

              \${timelineLocal.length === 0 && AppState.offlineQueue.filter(t=>t.empresaId===empresaId).length === 0 ? `
                <p class="text-slate-400 text-xs text-center py-12">No hay movimientos reportados para esta empresa.</p>
              ` : timelineLocal.map(evt => {
                const isConsumo = evt.tipoEvento === 'Consumo';
                const isIngreso = evt.tipoEvento === 'Ingreso';
                let iconColor = 'bg-primary';
                let icon = 'arrow-right-left';
                let borderColor = 'border-slate-200';

                if (isConsumo) {
                  iconColor = 'bg-accent';
                  icon = 'package-search';
                  borderColor = 'border-slate-200';
                } else if (isIngreso) {
                  iconColor = 'bg-emerald-500';
                  icon = 'box';
                  borderColor = 'border-slate-200';
                }

                return `
                  <div class="relative bg-slate-50 border \${borderColor} p-4 rounded-2xl hover:border-slate-350 transition-all shadow-sm">
                    <!-- Icono en el eje vertical -->
                    <div class="absolute -left-[23px] top-[22px] w-2.5 h-2.5 rounded-full \${isConsumo ? 'bg-accent' : isIngreso ? 'bg-emerald-500' : 'bg-primary'} border-4 border-white shadow-sm"></div>
                    
                    <div class="flex justify-between items-start gap-4">
                      <div>
                        <div class="flex items-center gap-2">
                          <span class="text-[9px] font-bold uppercase tracking-wider \${isConsumo ? 'bg-accent/15 text-accent-dark' : 'bg-emerald-50 text-emerald-700'} px-2 py-0.5 rounded">
                            \${evt.tipoEvento}
                          </span>
                          <span class="text-[10px] text-slate-500 font-bold">Operado por: \${evt.usuarioOperador}</span>
                        </div>
                        <h4 class="font-extrabold text-sm text-slate-900 mt-1.5">\${evt.activoNombre}</h4>
                        
                        \${isConsumo ? `
                          <p class="text-xs text-slate-650 mt-1">Despachado: <strong class="text-slate-900">\${evt.cantidad} \${evt.unidad}</strong> para el proyecto <strong class="text-slate-800">\${evt.proyectoDestino}</strong></p>
                        ` : `
                          <p class="text-xs text-slate-650 mt-1">Abastecido: <strong class="text-slate-900">\${evt.cantidad} \${evt.unidad}</strong></p>
                        `}
                        
                        \${evt.desafioTecnico ? `
                          <div class="mt-2 bg-white p-2.5 rounded-xl border border-slate-200 text-[11px] text-slate-600 italic border-l-2 \${isConsumo ? 'border-l-accent' : 'border-l-emerald-500'}">
                            "\${evt.desafioTecnico}"
                          </div>
                        ` : ''}
                      </div>
                      <span class="text-[10px] text-slate-450 font-bold shrink-0">
                        \${new Date(evt.fecha).toLocaleDateString('es-ES', {month: 'short', day: 'numeric'})} \${new Date(evt.fecha).toLocaleTimeString('es-ES', {hour: '2-digit', minute:'2-digit'})}
                      </span>
                    </div>
                  </div>
                `;
              }).join('')}
            </div>
          </div>
        </div>
      `;
    }"""
    content = replace_block(content, "    function renderOperacionesView(container, empresaId, gerenteObj) {", "    function setSubTabOperacion(opt) {", new_operaciones)

    # 19. Rename ConTech -> Obrax strings globally in non-critical parts
    content = content.replace("contacto@elsol.com', password: 'admin123', role: 'ADMIN', empresaId: 'CON-01'", "contacto@elsol.com', password: 'admin123', role: 'ADMIN', empresaId: 'CON-01'") # keeps
    content = content.replace("superadmin@contech.com", "superadmin@obrax.com")
    content = content.replace("seguridad@contech-saas.com", "seguridad@obrax.com")
    content = content.replace("Notificación de Acceso Seguro a ConTech ERP", "Notificación de Acceso Seguro a Obrax")
    content = content.replace("sesión exitoso en su cuenta de ConTech ERP.", "sesión exitoso en su cuenta de Obrax.")
    content = content.replace("ConTech Central SaaS (SuperAdmin)", "Obrax Central SaaS (SuperAdmin)")
    content = content.replace("ConTech ERP", "Obrax")

    with open('index.html', 'w', encoding='utf-8') as f:
        f.write(content)

    print("SUCCESS: Refactoring completed.")

if __name__ == '__main__':
    main()

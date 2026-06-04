html_path = 'index.html'
with open(html_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add Sandra to MOCK_DATA
old_mock_users = """      usuarios: [
        { id: 'USR-SA', nombre: 'Super Admin', username: 'superadmin@obrax.com', password: 'superadmin123', role: 'SUPERADMIN', empresaId: '' },"""

new_mock_users = """      usuarios: [
        { id: 'USR-SA-OWNER', nombre: 'Sandra Martínez', username: 'smartinezruiz644@gmaill.com', password: 'MOLLY1318', role: 'SUPERADMIN', empresaId: '', verified: true },
        { id: 'USR-SA', nombre: 'Super Admin', username: 'superadmin@obrax.com', password: 'superadmin123', role: 'SUPERADMIN', empresaId: '', verified: true },"""

if old_mock_users in content:
    content = content.replace(old_mock_users, new_mock_users)
    print("Added Sandra to MOCK_DATA")
else:
    print("WARNING: Could not find MOCK_DATA.usuarios start")

# Update other mock users to have verified: true
content = content.replace("empresaId: 'CON-01' }", "empresaId: 'CON-01', verified: true }")
content = content.replace("empresaId: 'CON-02' }", "empresaId: 'CON-02', verified: true }")

# 2. Add loadState migration for Sandra
old_loadstate_start = """          // Migración automática para añadir contraseñas y superadmin si la base de datos es antigua
          let migrado = false;"""

new_loadstate_start = """          // Migración automática para añadir contraseñas y superadmin si la base de datos es antigua
          let migrado = false;
          
          // Migrar Sandra Martínez
          const hasOwner = AppState.usuarios.some(u => u.username.toLowerCase() === 'smartinezruiz644@gmaill.com');
          if (!hasOwner) {
            AppState.usuarios.push({
              id: 'USR-SA-OWNER',
              nombre: 'Sandra Martínez',
              username: 'smartinezruiz644@gmaill.com',
              password: 'MOLLY1318',
              role: 'SUPERADMIN',
              empresaId: '',
              verified: true
            });
            migrado = true;
          }"""

if old_loadstate_start in content:
    content = content.replace(old_loadstate_start, new_loadstate_start)
    print("Added Sandra migration to loadState")
else:
    print("WARNING: Could not find loadState migration start")

# 3. Update initializeWithMockData
old_init_mock = """    function initializeWithMockData() {
      AppState.empresas = JSON.parse(JSON.stringify(MOCK_DATA.empresas));
      AppState.usuarios = JSON.parse(JSON.stringify(MOCK_DATA.usuarios));"""

new_init_mock = """    function initializeWithMockData() {
      AppState.empresas = JSON.parse(JSON.stringify(MOCK_DATA.empresas));
      AppState.usuarios = JSON.parse(JSON.stringify(MOCK_DATA.usuarios));
      AppState.usuarios.forEach(u => u.verified = true);"""

if old_init_mock in content:
    content = content.replace(old_init_mock, new_init_mock)
    print("Updated initializeWithMockData to mark all initial users as verified")
else:
    print("WARNING: Could not find initializeWithMockData start")

# 4. Update loginSubmitHandler to block unverified
old_login_handler = """      const user = AppState.usuarios.find(u => 
        (u.username.toLowerCase() === usernameInput.toLowerCase()) && 
        u.password === passwordInput
      );
      
      if (user) {
        AppState.currentUser = user;"""

new_login_handler = """      const user = AppState.usuarios.find(u => 
        (u.username.toLowerCase() === usernameInput.toLowerCase()) && 
        u.password === passwordInput
      );
      
      if (user) {
        if (user.verified === false) {
          showToast("Acceso denegado: Esta cuenta está pendiente de verificación. Revisa el correo enviado para activarla.", "error");
          return;
        }
        AppState.currentUser = user;"""

if old_login_handler in content:
    content = content.replace(old_login_handler, new_login_handler)
    print("Updated loginSubmitHandler with verification block")
else:
    print("WARNING: Could not find loginSubmitHandler match block")

# 5. Update crearEmpresaHandler to set verified: false and call verification email
old_crear_empresa_user = """      // Auto-crear el usuario Administrador de esta empresa para poder simularlo
      const userAdmin = {
        id: `USR-${Date.now()}`,
        nombre: responsable,
        username: correo,
        password: password,
        role: 'ADMIN',
        empresaId: id
      };
      AppState.usuarios.push(userAdmin);

      // Auto-crear un Gerente por defecto para que la empresa no empiece vacía
      const userGerente = {
        id: `USR-G-${Date.now()}`,
        nombre: `Gerente de ${nombre.split(' ')[0]}`,
        username: `gerente.${correo.split('@')[0]}@${correo.split('@')[1] || 'empresa.com'}`,
        role: 'GERENTE',
        empresaId: id
      };
      AppState.usuarios.push(userGerente);"""

new_crear_empresa_user = """      // Auto-crear el usuario Administrador de esta empresa para poder simularlo
      const userAdmin = {
        id: `USR-${Date.now()}`,
        nombre: responsable,
        username: correo,
        password: password,
        role: 'ADMIN',
        empresaId: id,
        verified: false
      };
      AppState.usuarios.push(userAdmin);

      // Auto-crear un Gerente por defecto para que la empresa no empiece vacía
      const userGerente = {
        id: `USR-G-${Date.now()}`,
        nombre: `Gerente de ${nombre.split(' ')[0]}`,
        username: `gerente.${correo.split('@')[0]}@${correo.split('@')[1] || 'empresa.com'}`,
        role: 'GERENTE',
        empresaId: id,
        verified: false
      };
      AppState.usuarios.push(userGerente);"""

if old_crear_empresa_user in content:
    content = content.replace(old_crear_empresa_user, new_crear_empresa_user)
    print("Updated crearEmpresaHandler admin/gerente verification initial state")
else:
    print("WARNING: Could not find user creation block in crearEmpresaHandler")

old_crear_empresa_end = """      renderApp();
      showToast(`¡Empresa "${nombre}" y su Administrador registrados con éxito!`, "success");
    }"""

new_crear_empresa_end = """      renderApp();
      showToast(`¡Empresa "${nombre}" y su Administrador registrados con éxito!`, "success");
      mostrarCorreoVerificacion(userAdmin);
    }"""

if old_crear_empresa_end in content:
    content = content.replace(old_crear_empresa_end, new_crear_empresa_end)
    print("Triggered verification email in crearEmpresaHandler")
else:
    print("WARNING: Could not find end of crearEmpresaHandler")

# 6. Update crearGerenteHandler to set verified: false and call verification email
old_crear_gerente = """      const nuevoGerente = {
        id: `USR-G-${Date.now()}`,
        nombre,
        username,
        password,
        role: 'GERENTE',
        empresaId
      };

      AppState.usuarios.push(nuevoGerente);
      saveState();
      
      document.getElementById('form-crear-gerente').reset();
      populateGerenteSelector();
      renderApp();
      showToast(`Gerente de proyecto "${nombre}" registrado con éxito.`, "success");
    }"""

new_crear_gerente = """      const nuevoGerente = {
        id: `USR-G-${Date.now()}`,
        nombre,
        username,
        password,
        role: 'GERENTE',
        empresaId,
        verified: false
      };

      AppState.usuarios.push(nuevoGerente);
      saveState();
      
      document.getElementById('form-crear-gerente').reset();
      populateGerenteSelector();
      renderApp();
      showToast(`Gerente de proyecto "${nombre}" registrado con éxito.`, "success");
      mostrarCorreoVerificacion(nuevoGerente);
    }"""

if old_crear_gerente in content:
    content = content.replace(old_crear_gerente, new_crear_gerente)
    print("Updated crearGerenteHandler and triggered verification email")
else:
    print("WARNING: Could not find crearGerenteHandler block")

# 7. Inject functions: mostrarCorreoVerificacion and verificarCuentaSimulada
old_timeout_block = """      setTimeout(() => {
        const el = document.getElementById('simulated-email-modal');
        if (el) {
          el.style.transform = 'translateX(-150%)';
          el.style.opacity = '0';
          setTimeout(() => el.remove(), 300);
        }
      }, 10000);
    }"""

new_timeout_block = """      setTimeout(() => {
        const el = document.getElementById('simulated-email-modal');
        if (el) {
          el.style.transform = 'translateX(-150%)';
          el.style.opacity = '0';
          setTimeout(() => el.remove(), 300);
        }
      }, 10000);
    }

    function mostrarCorreoVerificacion(user) {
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
        minute: '2-digit'
      });
      
      emailDiv.innerHTML = `
        <div class="flex items-center justify-between border-b border-slate-200 pb-3 mb-3">
          <div class="flex items-center space-x-2">
            <div class="bg-amber-500/10 text-amber-600 p-1.5 rounded-xl border border-amber-500/20">
              <i data-lucide="mail-warning" class="w-4 h-4"></i>
            </div>
            <span class="text-[10px] font-extrabold text-amber-600 uppercase tracking-wider">Simulador de Correo Saliente</span>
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
            <span class="text-primary font-bold font-mono">${user.username}</span>
          </div>
          <div class="flex justify-between text-slate-500 border-b border-slate-200 pb-2">
            <span>Asunto:</span>
            <span class="text-slate-850 font-extrabold">✉️ Acción Requerida: Verifica tu cuenta de Obrax</span>
          </div>
          <div class="bg-slate-50 p-3.5 rounded-xl border border-slate-200 text-[11px] text-slate-650 leading-relaxed font-sans mt-2">
            <p class="font-bold text-slate-900 mb-1">¡Hola, ${user.nombre}!</p>
            <p>Se ha creado una nueva cuenta para ti en Obrax ERP. Para poder acceder al sistema, debes confirmar que este correo es válido y activar tu cuenta.</p>
            
            <div class="my-4 text-center">
              <button onclick="verificarCuentaSimulada('${user.id}')" class="bg-accent hover:bg-accent-dark text-slate-900 font-extrabold py-2.5 px-4 rounded-xl shadow-sm text-[11px] uppercase tracking-wider transition-all active:scale-95 inline-flex items-center gap-2">
                <i data-lucide="shield-check" class="w-4 h-4"></i>
                Verificar y Activar Cuenta
              </button>
            </div>
            
            <div class="pl-2.5 border-l border-amber-500/40 space-y-0.5 text-slate-500 text-[10px]">
              <p>• <strong>Rol asignado:</strong> ${user.role === 'ADMIN' ? 'Administrador' : 'Gerente de Obra'}</p>
              <p>• <strong>Fecha de registro:</strong> ${fecha}</p>
            </div>
          </div>
        </div>
      `;
      
      document.body.appendChild(emailDiv);
      lucide.createIcons();
    }

    function verificarCuentaSimulada(userId) {
      const user = AppState.usuarios.find(u => u.id === userId);
      if (user) {
        user.verified = true;
        saveState();
        showToast("¡Cuenta de " + user.nombre + " activada y verificada con éxito! Ya puede iniciar sesión.", "success");
        
        const el = document.getElementById('simulated-email-modal');
        if (el) el.remove();
        
        renderApp();
      }
    }"""

if old_timeout_block in content:
    content = content.replace(old_timeout_block, new_timeout_block)
    print("Injected verification email simulator functions")
else:
    print("WARNING: Could not find timeout block in email function")

with open(html_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Verification flow injection completed successfully.")

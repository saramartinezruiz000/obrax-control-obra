import os

html_path = 'index.html'
with open(html_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Correct email for Sandra Martínez
content = content.replace('smartinezruiz644@gmaill.com', 'smartinezruiz644@gmail.com')
print("Corrected email addresses")

# 2. Add functions under toggleSidebar
old_toggle_sidebar = """    function toggleSidebar(open) {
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
    }"""

new_toggle_sidebar = """    function toggleSidebar(open) {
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

    function onModalidadChange(value) {
      const tarifaInput = document.getElementById('org-tarifa');
      if (tarifaInput && !AppState.editingEmpresaId) {
        if (value === 'plataforma') {
          tarifaInput.value = 450000;
        } else if (value === 'administrado') {
          tarifaInput.value = 1200000;
        }
      }
    }

    function abrirCobroWompi(empresaId) {
      const emp = AppState.empresas.find(e => e.id === empresaId);
      if (!emp) return;

      const existing = document.getElementById('wompi-billing-modal');
      if (existing) existing.remove();

      const modalDiv = document.createElement('div');
      modalDiv.id = 'wompi-billing-modal';
      modalDiv.className = "fixed inset-0 bg-slate-900/60 backdrop-blur-sm z-[9999] flex items-center justify-center p-4 animate-fade-in";
      
      const tarifa = emp.tarifa || 450000;
      const amountInCents = tarifa * 100;
      const reference = `OBRAX-\${emp.id}-\${Date.now()}`;
      const defaultPubKey = "pub_test_Q5YwhGx9zo5VDGbDR1vrrW8clpaW9FfG";

      modalDiv.innerHTML = `
        <div class="bg-white border border-slate-200 rounded-3xl shadow-2xl max-w-lg w-full overflow-hidden relative animate-scale-up">
          <div class="bg-primary p-6 text-white relative">
            <div class="absolute top-0 right-0 w-32 h-32 bg-white/5 rounded-full blur-2xl -mr-8 -mt-8"></div>
            <div class="flex justify-between items-center relative z-10">
              <div class="flex items-center space-x-3">
                <div class="bg-white/10 p-2 rounded-xl border border-white/20">
                  <i data-lucide="credit-card" class="w-5 h-5 text-accent"></i>
                </div>
                <div>
                  <h3 class="font-extrabold text-base tracking-wide uppercase">Generador de Cobro Wompi</h3>
                  <p class="text-[10px] text-slate-300 font-semibold uppercase tracking-widest mt-0.5">Suscripción Semestral - Obrax ERP</p>
                </div>
              </div>
              <button onclick="document.getElementById('wompi-billing-modal').remove()" class="text-white/70 hover:text-white transition-colors p-1.5 hover:bg-white/10 rounded-xl">
                <i data-lucide="x" class="w-4 h-4"></i>
              </button>
            </div>
          </div>

          <div class="p-6 space-y-5">
            <div class="bg-slate-50 border border-slate-200 p-4 rounded-2xl space-y-3">
              <div class="flex justify-between text-xs border-b border-slate-200 pb-2">
                <span class="text-slate-500 font-medium">Constructora / Empresa:</span>
                <span class="text-slate-900 font-extrabold">\${emp.nombre}</span>
              </div>
              <div class="flex justify-between text-xs border-b border-slate-200 pb-2">
                <span class="text-slate-500 font-medium">NIT:</span>
                <span class="text-slate-800 font-semibold font-mono">\${emp.nit}</span>
              </div>
              <div class="flex justify-between text-xs border-b border-slate-200 pb-2">
                <span class="text-slate-500 font-medium">Servicio Contratado:</span>
                <span class="text-primary font-bold">\${emp.modalidad === 'administrado' ? 'Servicio Administrado' : 'Solo Plataforma'}</span>
              </div>
              <div class="flex justify-between text-xs border-b border-slate-200 pb-2">
                <span class="text-slate-500 font-medium">Periodo de Cobertura:</span>
                <span class="text-slate-800 font-semibold">6 Meses (Semestral)</span>
              </div>
              <div class="flex justify-between text-sm pt-1">
                <span class="text-slate-900 font-extrabold uppercase tracking-wide text-xs">Total a Cobrar:</span>
                <span class="text-primary font-black text-base">$\${tarifa.toLocaleString('es-CO')} COP</span>
              </div>
            </div>

            <div>
              <label class="block text-[10px] font-bold text-slate-600 mb-1.5 tracking-wider uppercase">Llave Pública de Comercio Wompi (Public Key)</label>
              <div class="relative">
                <i data-lucide="key" class="w-4 h-4 absolute left-4 top-1/2 -translate-y-1/2 text-slate-400"></i>
                <input id="wompi-pub-key" type="text" value="\${defaultPubKey}" class="w-full bg-slate-50 border border-slate-350 rounded-xl pl-10 pr-4 py-2.5 text-xs text-slate-850 focus:border-primary focus:ring-1 focus:ring-primary focus:bg-white outline-none transition-all font-mono" placeholder="Ej: pub_prod_xxxx / pub_test_xxxx">
              </div>
              <p class="text-[9px] text-slate-400 mt-1 font-medium">Por defecto está cargada la clave de pruebas (Sandbox) de Wompi.</p>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-2">
              <button onclick="copiarEnlacePagoWompi('\${emp.id}', \${amountInCents}, '\${reference}')" class="w-full bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold py-3 px-4 rounded-xl transition-all active:scale-[0.98] flex justify-center items-center gap-2 text-xs tracking-wider uppercase border border-slate-300 shadow-sm">
                <i data-lucide="copy" class="w-4 h-4 text-slate-500"></i>
                <span>Copiar Enlace</span>
              </button>
              
              <button onclick="iniciarPagoWompi('\${emp.id}', \${amountInCents}, '\${reference}', '\${emp.correo}', '\${emp.nombre}')" class="w-full bg-accent hover:bg-accent-dark text-slate-900 font-extrabold py-3 px-4 rounded-xl transition-all shadow-md active:scale-[0.98] flex justify-center items-center gap-2 text-xs tracking-wider uppercase">
                <i data-lucide="credit-card" class="w-4 h-4"></i>
                <span>Pagar Ahora</span>
              </button>
            </div>
            
            <div id="wompi-checkout-container" class="hidden pt-4 border-t border-slate-200 flex justify-center">
            </div>
          </div>
        </div>
      `;
      
      document.body.appendChild(modalDiv);
      lucide.createIcons();
    }

    function copiarEnlacePagoWompi(empresaId, amountInCents, reference) {
      const pubKey = document.getElementById('wompi-pub-key').value.trim();
      if (!pubKey) {
        showToast("Por favor ingrese su llave pública de Wompi", "error");
        return;
      }
      
      const link = `https://checkout.wompi.co/p/?public-key=\${pubKey}&amount-in-cents=\${amountInCents}&reference=\${reference}&currency=COP`;
      
      navigator.clipboard.writeText(link).then(() => {
        showToast("¡Enlace de cobro copiado al portapapeles!", "success");
      }).catch(err => {
        console.error("Error copiando enlace: ", err);
        showToast("No se pudo copiar automáticamente. Por favor revisa la consola.", "warning");
        console.log("Enlace de cobro Wompi:", link);
      });
    }

    function iniciarPagoWompi(empresaId, amountInCents, reference, customerEmail, companyName) {
      const pubKey = document.getElementById('wompi-pub-key').value.trim();
      if (!pubKey) {
        showToast("Por favor ingrese su llave pública de Wompi", "error");
        return;
      }

      const container = document.getElementById('wompi-checkout-container');
      container.classList.remove('hidden');
      container.innerHTML = `
        <div class="text-center space-y-2 w-full flex flex-col items-center">
          <p class="text-[10px] text-slate-500 font-bold uppercase tracking-wider mb-2">Preparando pasarela de pagos...</p>
          <div id="wompi-widget-holder" class="w-full flex justify-center"></div>
        </div>
      `;

      const script = document.createElement('script');
      script.src = "https://checkout.wompi.co/widget.js";
      script.setAttribute('data-render', 'button');
      script.setAttribute('data-public-key', pubKey);
      script.setAttribute('data-amount-in-cents', amountInCents);
      script.setAttribute('data-reference', reference);
      script.setAttribute('data-currency', 'COP');
      script.setAttribute('data-customer-data:email', customerEmail);
      script.setAttribute('data-customer-data:full-name', companyName);
      
      const holder = document.getElementById('wompi-widget-holder');
      holder.appendChild(script);
      
      showToast("Cargando botón de pago seguro de Wompi...", "info");
    }"""

if old_toggle_sidebar in content:
    content = content.replace(old_toggle_sidebar, new_toggle_sidebar)
    print("Injected JS functions")
else:
    print("WARNING: Could not find toggleSidebar block")

# 3. Replace MOCK_DATA.empresas
old_mock_empresas = """      empresas: [
        {
          id: 'CON-01',
          nombre: 'Constructora El Sol S.A.',
          nit: '900.123.456-7',
          correo: 'contacto@elsol.com',
          responsable: 'Juan Pérez',
          celular: '3001234567',
          direccion: 'Av. Calle 100 #15-30, Bogotá',
          suscripcionInicio: '2026-01-10',
          activo: true
        },
        {
          id: 'CON-02',
          nombre: 'Vanguardia Urbana',
          nit: '800.987.654-3',
          correo: 'admin@vanguardia.co',
          responsable: 'María Gómez',
          celular: '3157654321',
          direccion: 'Calle 72 #9-45, Medellín',
          suscripcionInicio: '2026-03-15',
          activo: true
        },
        {
          id: 'CON-03',
          nombre: 'Obras Civiles del Caribe',
          nit: '890.333.222-1',
          correo: 'gerencia@caribeobras.com',
          responsable: 'Carlos Mendoza',
          celular: '3209876543',
          direccion: 'Carrera 50 #70-20, Barranquilla',
          suscripcionInicio: '2025-11-20',
          activo: false
        }
      ],"""

new_mock_empresas = """      empresas: [
        {
          id: 'CON-01',
          nombre: 'Constructora El Sol S.A.',
          nit: '900.123.456-7',
          correo: 'contacto@elsol.com',
          responsable: 'Juan Pérez',
          celular: '3001234567',
          direccion: 'Av. Calle 100 #15-30, Bogotá',
          suscripcionInicio: '2026-01-10',
          activo: true,
          modalidad: 'plataforma',
          tarifa: 450000,
          proximoPago: '2026-07-10'
        },
        {
          id: 'CON-02',
          nombre: 'Vanguardia Urbana',
          nit: '800.987.654-3',
          correo: 'admin@vanguardia.co',
          responsable: 'María Gómez',
          celular: '3157654321',
          direccion: 'Calle 72 #9-45, Medellín',
          suscripcionInicio: '2026-03-15',
          activo: true,
          modalidad: 'administrado',
          tarifa: 1200000,
          proximoPago: '2026-09-15'
        },
        {
          id: 'CON-03',
          nombre: 'Obras Civiles del Caribe',
          nit: '890.333.222-1',
          correo: 'gerencia@caribeobras.com',
          responsable: 'Carlos Mendoza',
          celular: '3209876543',
          direccion: 'Carrera 50 #70-20, Barranquilla',
          suscripcionInicio: '2025-11-20',
          activo: false,
          modalidad: 'plataforma',
          tarifa: 450000,
          proximoPago: '2026-05-20'
        }
      ],"""

if old_mock_empresas in content:
    content = content.replace(old_mock_empresas, new_mock_empresas)
    print("Updated mock companies")
else:
    print("WARNING: Could not find mock empresas block")

# 4. Form Fields in SuperAdmin Register Form
old_form_fields = """                <div>
                  <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Fecha de Suscripción *</label>
                  <input type="date" id="org-fecha" required value="${companyToEdit ? companyToEdit.suscripcionInicio : ''}" class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-800 text-sm focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all">
                </div>"""

new_form_fields = """                <div>
                  <label class="block text-[10px] font-bold text-slate-600 mb-1 tracking-wider uppercase">Fecha de Suscripción *</label>
                  <input type="date" id="org-fecha" required value="${companyToEdit ? companyToEdit.suscripcionInicio : ''}" class="w-full bg-white border border-slate-350 rounded-xl px-4 py-3 text-slate-800 text-sm focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all">
                </div>
                <div class="grid grid-cols-2 gap-4">
                  <div>
                    <label class="block text-[10px] font-bold text-slate-600 mb-1.5 tracking-wider uppercase">Modalidad de Servicio *</label>
                    <select id="org-modalidad" required onchange="onModalidadChange(this.value)" class="w-full bg-white border border-slate-350 rounded-xl px-3 py-3 text-slate-800 text-sm focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all">
                      <option value="plataforma" \${companyToEdit && companyToEdit.modalidad === 'plataforma' ? 'selected' : ''}>Solo Plataforma</option>
                      <option value="administrado" \${companyToEdit && companyToEdit.modalidad === 'administrado' ? 'selected' : ''}>Servicio Administrado</option>
                    </select>
                  </div>
                  <div>
                    <label class="block text-[10px] font-bold text-slate-600 mb-1.5 tracking-wider uppercase">Tarifa Semestral (COP) *</label>
                    <input type="number" id="org-tarifa" required value="\${companyToEdit ? (companyToEdit.tarifa || 450000) : 450000}" class="w-full bg-white border border-slate-350 rounded-xl px-3 py-3 text-slate-800 text-sm focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all">
                  </div>
                </div>"""

if old_form_fields in content:
    content = content.replace(old_form_fields, new_form_fields)
    print("Injected form fields")
else:
    print("WARNING: Could not find old form fields markup")

# 5. Table Header Columns
old_table_headers = """                      <th class="px-5 py-4">Dirección</th>
                      <th class="px-5 py-4">Fecha Suscripción</th>"""

new_table_headers = """                      <th class="px-5 py-4">Servicio / Tarifa Semestral</th>
                      <th class="px-5 py-4">Próximo Vencimiento</th>"""

if old_table_headers in content:
    content = content.replace(old_table_headers, new_table_headers)
    print("Updated table headers")
else:
    print("WARNING: Could not find table headers")

# 6. Table Body Columns
old_table_body = """                        <td class="px-5 py-4 text-slate-600">${emp.direccion}</td>
                        <td class="px-5 py-4 text-slate-650 font-medium">
                          ${new Date(emp.suscripcionInicio).toLocaleDateString('es-ES', { year: 'numeric', month: 'long', day: 'numeric' })}
                        </td>"""

new_table_body = """                        <td class="px-5 py-4">
                          <span class="inline-block px-2 py-0.5 rounded text-[10px] font-bold \${emp.modalidad === 'administrado' ? 'bg-indigo-50 text-indigo-700 border border-indigo-200' : 'bg-blue-50 text-blue-700 border border-blue-200'}">
                            \${emp.modalidad === 'administrado' ? 'Servicio Administrado' : 'Solo Plataforma'}
                          </span>
                          <div class="font-extrabold text-slate-900 mt-1">$\${(emp.tarifa || 450000).toLocaleString('es-CO')} COP</div>
                        </td>
                        <td class="px-5 py-4">
                          <div class="font-semibold \${new Date(emp.proximoPago || emp.suscripcionInicio) < new Date() ? 'text-red-650 font-bold' : 'text-slate-700'}">
                            \${new Date(emp.proximoPago || emp.suscripcionInicio || new Date()).toLocaleDateString('es-ES', { year: 'numeric', month: 'long', day: 'numeric' })}
                          </div>
                          <div class="text-[9px] text-slate-400 mt-0.5">Cobro Semestral</div>
                        </td>"""

if old_table_body in content:
    content = content.replace(old_table_body, new_table_body)
    print("Updated table body columns")
else:
    print("WARNING: Could not find table body cells")

# 7. Action Button
old_actions = """                            <button onclick="iniciarEdicionEmpresa('${emp.id}')" class="p-2 bg-primary/10 hover:bg-primary/20 text-primary border border-primary/20 rounded-xl transition-all shadow-sm" title="Editar Empresa">
                              <i data-lucide="pencil" class="w-4 h-4"></i>
                            </button>"""

new_actions = """                            <button onclick="abrirCobroWompi('\${emp.id}')" class="p-2 bg-amber-50 hover:bg-amber-100 text-amber-600 border border-amber-250 rounded-xl transition-all shadow-sm" title="Generar Cobro Wompi">
                              <i data-lucide="credit-card" class="w-4 h-4"></i>
                            </button>
                            <button onclick="iniciarEdicionEmpresa('\${emp.id}')" class="p-2 bg-primary/10 hover:bg-primary/20 text-primary border border-primary/20 rounded-xl transition-all shadow-sm" title="Editar Empresa">
                              <i data-lucide="pencil" class="w-4 h-4"></i>
                            </button>"""

if old_actions in content:
    content = content.replace(old_actions, new_actions)
    print("Added credit-card button to actions")
else:
    print("WARNING: Could not find actions buttons markup")

# 8. crearEmpresaHandler inputs
old_handler_inputs = """      const direccion = document.getElementById('org-direccion').value.trim();
      const fecha = document.getElementById('org-fecha').value;

      if (!nombre || !nit || !responsable || !correo || !celular || !direccion || !fecha) {"""

new_handler_inputs = """      const direccion = document.getElementById('org-direccion').value.trim();
      const fecha = document.getElementById('org-fecha').value;
      const modalidad = document.getElementById('org-modalidad').value;
      const tarifa = parseInt(document.getElementById('org-tarifa').value) || 450000;

      if (!nombre || !nit || !responsable || !correo || !celular || !direccion || !fecha) {"""

if old_handler_inputs in content:
    content = content.replace(old_handler_inputs, new_handler_inputs)
    print("Updated crearEmpresaHandler inputs")
else:
    print("WARNING: Could not find crearEmpresaHandler inputs")

# 9. crearEmpresaHandler Edit update
old_edit_update = """          emp.direccion = direccion;
          emp.suscripcionInicio = fecha;

          // Buscar y actualizar el usuario administrador asociado a esta empresa"""

new_edit_update = """          emp.direccion = direccion;
          emp.suscripcionInicio = fecha;
          emp.modalidad = modalidad;
          emp.tarifa = tarifa;
          
          // Recalcular proximoPago (+6 meses)
          const parts = fecha.split('-');
          const subscriptionDate = new Date(parts[0], parts[1] - 1, parts[2]);
          subscriptionDate.setMonth(subscriptionDate.getMonth() + 6);
          emp.proximoPago = subscriptionDate.toISOString().split('T')[0];

          // Buscar y actualizar el usuario administrador asociado a esta empresa"""

if old_edit_update in content:
    content = content.replace(old_edit_update, new_edit_update)
    print("Updated crearEmpresaHandler edit code")
else:
    print("WARNING: Could not find crearEmpresaHandler edit block")

# 10. crearEmpresaHandler Create insert
old_create_update = """      const id = `CON-${Date.now()}`;
      const nuevaEmpresa = { id, nombre, nit, responsable, correo, celular, direccion, suscripcionInicio: fecha, activo: true };

      // Registrar la empresa"""

new_create_update = """      // Calcular proximoPago (+6 meses)
      const parts = fecha.split('-');
      const subscriptionDate = new Date(parts[0], parts[1] - 1, parts[2]);
      subscriptionDate.setMonth(subscriptionDate.getMonth() + 6);
      const proximoPago = subscriptionDate.toISOString().split('T')[0];

      const id = `CON-${Date.now()}`;
      const nuevaEmpresa = { 
        id, 
        nombre, 
        nit, 
        responsable, 
        correo, 
        celular, 
        direccion, 
        suscripcionInicio: fecha, 
        activo: true,
        modalidad,
        tarifa,
        proximoPago
      };

      // Registrar la empresa"""

if old_create_update in content:
    content = content.replace(old_create_update, new_create_update)
    print("Updated crearEmpresaHandler create code")
else:
    print("WARNING: Could not find crearEmpresaHandler create block")

with open(html_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("HTML script edits finished.")

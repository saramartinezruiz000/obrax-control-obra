const fs = require('fs');
const { createClient } = require('@supabase/supabase-js');

async function createSuperAdmin() {
  const envContent = fs.readFileSync('.env.local', 'utf-8');
  let supabaseUrl = '';
  let supabaseServiceKey = '';
  
  envContent.split('\n').forEach(line => {
    if (line.startsWith('NEXT_PUBLIC_SUPABASE_URL=')) supabaseUrl = line.split('=')[1].trim();
    if (line.startsWith('SUPABASE_SERVICE_ROLE_KEY=')) supabaseServiceKey = line.split('=')[1].trim();
  });

  if (!supabaseUrl || !supabaseServiceKey) {
    console.error("No se encontraron las llaves de Supabase en .env.local");
    return;
  }

  const supabase = createClient(supabaseUrl, supabaseServiceKey);

  console.log("1. Buscando Organización Inicial...");
  let orgId;
  const { data: orgData } = await supabase.from('organizaciones').select('id').eq('nombre', 'Constructora Inicial').single();
  
  if (orgData) {
    orgId = orgData.id;
  } else {
    console.log("No se encontró la organización, creándola...");
    const { data: newOrg } = await supabase.from('organizaciones').insert([{ nombre: 'Constructora Inicial' }]).select('id').single();
    if (newOrg) orgId = newOrg.id;
  }

  if (!orgId) {
    console.error("Fallo al obtener o crear la Organización.");
    return;
  }

  console.log("2. Creando usuario en Autenticación...");
  const email = "superadmin@contech.com";
  const password = "Constructora2026*";
  
  const { data: authData, error: authError } = await supabase.auth.admin.createUser({
    email: email,
    password: password,
    email_confirm: true,
    user_metadata: { nombre: 'Manuela (Dueña)' }
  });

  if (authError) {
    console.log("Nota:", authError.message);
    if (authError.message.includes("already registered")) {
        console.log("El usuario superadmin ya existe en Auth.");
    } else {
        return;
    }
  }

  const userId = authData?.user?.id;

  if (userId) {
      console.log("3. Asignando perfil de SUPERADMIN...");
      const { error: profileError } = await supabase.from('perfiles').insert([{
        id: userId,
        nombre: 'Manuela (Dueña)',
        rol: 'SUPERADMIN',
        organizacion_id: orgId
      }]);

      if (profileError) {
        console.error("Error al crear perfil:", profileError.message);
      } else {
        console.log("¡SUPERADMIN CREADO CON ÉXITO!");
        console.log("-----------------------------------------");
        console.log("Usuario: " + email);
        console.log("Contraseña: " + password);
        console.log("-----------------------------------------");
      }
  }
}

createSuperAdmin();

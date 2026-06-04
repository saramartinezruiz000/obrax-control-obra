import { NextResponse } from 'next/server';
import { createClient } from '@supabase/supabase-js';

export async function POST(request: Request) {
  try {
    const { email, password, nombre, rol, isNewOrg, orgName, organizacion_id, nit, celular, suscripcion_inicio } = await request.json();

    if (!email || !password || !nombre) {
      return NextResponse.json(
        { error: 'Faltan campos obligatorios' },
        { status: 400 }
      );
    }

    if (isNewOrg && !orgName) {
      return NextResponse.json(
        { error: 'Debe especificar el nombre de la organización' },
        { status: 400 }
      );
    }

    if (!isNewOrg && !organizacion_id) {
      return NextResponse.json(
        { error: 'Debe proporcionar un ID de organización' },
        { status: 400 }
      );
    }

    // Initialize Supabase Admin client
    const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL;
    const supabaseServiceKey = process.env.SUPABASE_SERVICE_ROLE_KEY;

    if (!supabaseUrl || !supabaseServiceKey) {
      console.error("Missing SUPABASE_SERVICE_ROLE_KEY");
      return NextResponse.json(
        { error: 'Configuración de servidor incompleta' },
        { status: 500 }
      );
    }

    const supabaseAdmin = createClient(supabaseUrl, supabaseServiceKey, {
      auth: {
        autoRefreshToken: false,
        persistSession: false
      }
    });

    let finalOrgId = organizacion_id;

    // Si es nueva organización, la creamos primero
    if (isNewOrg) {
      const { data: orgData, error: orgError } = await supabaseAdmin
        .from('organizaciones')
        .insert([{ 
          nombre: orgName,
          nit: nit || null,
          dueno: nombre,
          correo_contacto: email,
          celular: celular || null,
          suscripcion_inicio: suscripcion_inicio || new Date().toISOString()
        }])
        .select('id')
        .single();

      if (orgError) {
        return NextResponse.json(
          { error: 'Error creando la organización: ' + orgError.message },
          { status: 500 }
        );
      }
      finalOrgId = orgData.id;
    }

    // 1. Create the user in Auth
    const { data: authData, error: authError } = await supabaseAdmin.auth.admin.createUser({
      email,
      password,
      email_confirm: true,
      user_metadata: { nombre }
    });

    if (authError) {
      console.error("Auth error:", authError);
      return NextResponse.json(
        { error: 'Error creando usuario de acceso: ' + authError.message },
        { status: 400 }
      );
    }

    if (!authData.user) {
      return NextResponse.json(
        { error: 'No se pudo crear el usuario' },
        { status: 500 }
      );
    }

    // 2. Insert into perfiles table
    const { error: profileError } = await supabaseAdmin
      .from('perfiles')
      .insert([
        {
          id: authData.user.id,
          nombre: nombre,
          rol: rol || 'SUPERVISOR',
          organizacion_id: finalOrgId,
          updated_at: new Date().toISOString()
        }
      ]);

    if (profileError) {
      console.error("Profile error:", profileError);
      return NextResponse.json(
        { error: 'Usuario creado en acceso pero falló el perfil: ' + profileError.message },
        { status: 500 }
      );
    }

    return NextResponse.json(
      { message: 'Usuario y perfil creados exitosamente', user: authData.user, organizacion_id: finalOrgId },
      { status: 201 }
    );

  } catch (error: any) {
    console.error("Catch error:", error);
    return NextResponse.json(
      { error: 'Error interno del servidor' },
      { status: 500 }
    );
  }
}

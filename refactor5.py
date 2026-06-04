with open('src/app/page.tsx', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace handleCrearUsuario
start = content.find('const handleCrearUsuario = (e: FormEvent) => {')
end = content.find('setFormUserPassword("");', start) + len('setFormUserPassword("");\n  };')
if start != -1 and end > start:
    old_func = content[start:end]
    new_func = """const handleCrearUsuario = async (e: FormEvent) => {
    e.preventDefault();
    if (!formUserNombre || !formUserUsername || !formUserPassword) return;
    
    if (usuarios.find(u => u.username === formUserUsername)) {
      alert("El nombre de usuario ya existe en esta vista local");
    }

    try {
      const email = formUserUsername.includes('@') ? formUserUsername : `${formUserUsername}@contech.com`;
      const response = await fetch('/api/admin/create-user', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          nombre: formUserNombre,
          email: email,
          password: formUserPassword,
          rol: "SUPERVISOR"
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
        role: "SUPERVISOR"
      };

      setUsuarios(prev => [...prev, newUser]);
      setFormUserNombre("");
      setFormUserUsername("");
      setFormUserPassword("");
    } catch (err) {
      console.error(err);
      alert("Ocurrió un error al contactar al servidor.");
    }
  };"""
    content = content.replace(old_func, new_func)

with open('src/app/page.tsx', 'w', encoding='utf-8') as f:
    f.write(content)

print("Function replaced.")

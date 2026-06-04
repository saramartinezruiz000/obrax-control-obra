with open('src/app/page.tsx', 'r', encoding='utf-8') as f:
    content = f.read()

bad_mock = """const usuariosMock: Usuario[] = [
  { id: "U-ADMIN", nombre: "Administrador Principal", username: "admin", password: "123", role: "ADMIN" },
  { id: "U-001", nombre: "Carlos Martinez", username: "cmartinez", password: "123", role: isSuperAdmin ? "ADMIN" : "SUPERVISOR",
        organizacionId: data.organizacion_id || currentUser?.organizacionId }
];"""

good_mock = """const usuariosMock: Usuario[] = [
  { id: "U-ADMIN", nombre: "Administrador Principal", username: "admin", password: "123", role: "ADMIN" },
  { id: "U-001", nombre: "Carlos Martinez", username: "cmartinez", password: "123", role: "SUPERVISOR" }
];"""

content = content.replace(bad_mock, good_mock)

with open('src/app/page.tsx', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed mock")

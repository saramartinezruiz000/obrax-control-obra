with open('src/app/page.tsx', 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace('type Role = "ADMIN" | "SUPERVISOR";', 'type Role = "ADMIN" | "SUPERVISOR" | "SUPERADMIN";')

with open('src/app/page.tsx', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed Role type")

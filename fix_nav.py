with open('src/app/page.tsx', 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace(
    '{currentUser.role === "ADMIN" && (',
    '{(currentUser.role === "ADMIN" || currentUser.role === "SUPERADMIN") && ('
)

with open('src/app/page.tsx', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed nav bar")

with open('src/app/page.tsx', 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace(
    '{mainView === "Config" && currentUser.role === "ADMIN" && (',
    '{mainView === "Config" && (currentUser.role === "ADMIN" || currentUser.role === "SUPERADMIN") && ('
)

with open('src/app/page.tsx', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed config view")

with open('src/app/page.tsx', 'r', encoding='utf-8') as f:
    content = f.read()

start = content.find('const handleCrearUsuario = (e: FormEvent) => {')
end = content.find('setFormUserPassword("");', start) + len('setFormUserPassword("");\n  };')
print(content[start:end])

with open('src/app/page.tsx', 'r', encoding='utf-8') as f:
    content = f.read()

bad_string = '};alert("Supervisor creado correctamente.");\n  };'
if bad_string in content:
    content = content.replace(bad_string, '};')
    with open('src/app/page.tsx', 'w', encoding='utf-8') as f:
        f.write(content)
    print('Fixed1')

bad_string2 = '};alert("Supervisor creado correctamente.");\n    \n  };'
if bad_string2 in content:
    content = content.replace(bad_string2, '};')
    with open('src/app/page.tsx', 'w', encoding='utf-8') as f:
        f.write(content)
    print('Fixed2')
    
bad_string3 = '};alert("Supervisor creado correctamente.");\n\n  };'
if bad_string3 in content:
    content = content.replace(bad_string3, '};')
    with open('src/app/page.tsx', 'w', encoding='utf-8') as f:
        f.write(content)
    print('Fixed3')

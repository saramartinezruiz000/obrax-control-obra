with open('src/app/page.tsx', 'r', encoding='utf-8') as f:
    content = f.read()

old_func = """    const fetchInitialData = async () => {
      const savedUser = localStorage.getItem("contech_auth_v1");"""

new_func = """    const fetchInitialData = async () => {
      try {
      const savedUser = localStorage.getItem("contech_auth_v1");"""

content = content.replace(old_func, new_func)

old_end = """      setIsLoaded(true);
    };"""

new_end = """      } catch (err) {
        console.error('Error en fetchInitialData:', err);
      } finally {
        setIsLoaded(true);
      }
    };"""

content = content.replace(old_end, new_end)

with open('src/app/page.tsx', 'w', encoding='utf-8') as f:
    f.write(content)

print("Added try catch")

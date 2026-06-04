html_path = 'index.html'
with open(html_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the logo source with the transparent one
content = content.replace('logo_obrax.png', 'logo_obrax_transparent.png')

with open(html_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Applied transparent logo successfully.")

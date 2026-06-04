with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace escaped template variables and backticks
fixed_content = content.replace('\\${', '${').replace('\\`', '`')

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(fixed_content)

print("Escape fixing completed successfully.")

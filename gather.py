import os

# Имя файла, куда все сохранится
output_file = 'ВЕСЬ_КОД.txt'

# Папки, которые мы игнорируем (мусор)
ignore_folders = ['venv', '.git', '__pycache__', '.idea', '.vscode']

with open(output_file, 'w', encoding='utf-8') as outfile:
    # Гуляем по всем папкам
    for current_folder, dirs, files in os.walk('.'):
        # Убираем ненужные папки из списка
        dirs[:] = [d for d in dirs if d not in ignore_folders]
        
        for file in files:
            # Берем только файлы Python (.py) и не берем сам этот скрипт
            if file.endswith('.py') and file != 'gather.py':
                full_path = os.path.join(current_folder, file)
                outfile.write(f"\n\n--- НАЧАЛО ФАЙЛА: {full_path} ---\n")
                try:
                    with open(full_path, 'r', encoding='utf-8') as infile:
                        outfile.write(infile.read())
                except Exception as e:
                    outfile.write(f"Ошибка чтения: {e}")

print(f"Готово! Весь код собран в файле: {output_file}")
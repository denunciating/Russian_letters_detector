import os
import shutil
from pathlib import Path

def main():
    # Исходная папка с изображениями
    source_dir = Path("./archive/all_letters_image/all_letters_image")
    # Корневая папка для train/test
    target_root = Path("./letters_dataset")

    # Проверяем существование исходной папки
    if not source_dir.exists() or not source_dir.is_dir():
        print(f"Ошибка: исходная папка {source_dir} не найдена.")
        return

    # Создаём целевую структуру папок
    train_dir = target_root / "train"
    test_dir = target_root / "test"
    train_dir.mkdir(parents=True, exist_ok=True)
    test_dir.mkdir(parents=True, exist_ok=True)

    # Словарь для хранения файлов по классам
    # ключ: номер класса (int), значение: список файлов
    class_files = {}

    # Допустимые расширения изображений (можно дополнить)
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tif', '.tiff', '.gif'}

    # Проходим по всем файлам в исходной папке
    for file in source_dir.iterdir():
        if not file.is_file():
            continue  # пропускаем подпапки

        # Проверяем расширение (по желанию можно убрать фильтр)
        if file.suffix.lower() not in image_extensions:
            # Если хотите обрабатывать все файлы без фильтра, закомментируйте следующую строку
            continue

        # Извлекаем префикс (первые два символа имени файла без расширения)
        prefix = file.stem[:2]
        if not prefix.isdigit():
            # Если первые два символа не цифры, пропускаем файл (или можно вывести предупреждение)
            print(f"Предупреждение: файл {file.name} не содержит цифрового префикса, пропускаем.")
            continue

        # Определяем класс: префикс "01" -> класс 0, "02" -> 1 и т.д.
        class_id = int(prefix) - 1
        if class_id < 0:
            print(f"Предупреждение: префикс {prefix} слишком мал, файл {file.name} пропущен.")
            continue

        # Добавляем файл в список соответствующего класса
        class_files.setdefault(class_id, []).append(file)

    # Если не найдено ни одного файла, выходим
    if not class_files:
        print("Не найдено файлов с подходящими именами.")
        return

    # Обрабатываем каждый класс отдельно
    for class_id, files in class_files.items():
        # Сортируем файлы для воспроизводимого порядка (например, по имени)
        files.sort(key=lambda f: f.name)

        # Создаём подпапки для класса в train и test (если ещё не созданы)
        class_train_dir = train_dir / str(class_id)
        class_test_dir = test_dir / str(class_id)
        class_train_dir.mkdir(parents=True, exist_ok=True)
        class_test_dir.mkdir(parents=True, exist_ok=True)

        # Разделяем: каждое пятое изображение (индекс % 5 == 0) идёт в test, остальные в train
        for idx, file in enumerate(files):
            if idx % 5 == 0:
                dest = class_test_dir / file.name
            else:
                dest = class_train_dir / file.name

            # Копируем файл (если нужно перемещать, замените copy2 на move)
            try:
                shutil.copy2(file, dest)
                print(f"Скопирован: {file.name} -> {dest}")
            except Exception as e:
                print(f"Ошибка при копировании {file.name}: {e}")

    print("Готово!")

if __name__ == "__main__":
    main()
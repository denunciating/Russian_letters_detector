import os
import cv2
import numpy as np
import matplotlib.pyplot as plt

# Конфигурация
DATASET_PATH = './letters_dataset/train'   # путь к папке с train
OUTPUT_FILE = 'font_rom.v'                 # выходной файл с ROM
NUM_CLASSES = 34                           # 33 буквы + фон
TARGET_SIZE = 24                            # размер символа 24x24

def load_first_image(class_dir):
    """Возвращает первое PNG-изображение из папки или None."""
    for fname in sorted(os.listdir(class_dir), reverse=True):
        if fname.lower().endswith('.png'):
            path = os.path.join(class_dir, fname)
            img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
            if img is not None:
                return img
    return None

def process_image(img):
    """Уменьшает до TARGET_SIZExTARGET_SIZE, нормализует контраст и бинаризует методом Оцу."""
    resized = cv2.resize(img, (TARGET_SIZE, TARGET_SIZE), interpolation=cv2.INTER_AREA)
    norm = cv2.normalize(resized, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    _, binary = cv2.threshold(norm, 0, 1, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return binary.astype(np.uint8)

def image_to_bit_rows(img):
    """Преобразует бинарное изображение (0/1) в список строк по 24 бита."""
    rows = []
    for y in range(TARGET_SIZE):
        row_val = 0
        for x in range(TARGET_SIZE):
            if img[y, x] == 1:   # 1 – чёрная точка буквы
                row_val |= (1 << (TARGET_SIZE - 1 - x))
        rows.append(row_val)
    return rows

def show_image(img, title):
    """Отображает бинарное изображение."""
    plt.figure(figsize=(3,3))
    plt.imshow(img, cmap='gray', vmin=0, vmax=1)
    plt.title(title)
    plt.axis('off')
    plt.show()

def main():
    font_data = {i: None for i in range(NUM_CLASSES)}
    
    for class_id in range(NUM_CLASSES - 1):
        class_dir = os.path.join(DATASET_PATH, str(class_id))
        if not os.path.isdir(class_dir):
            print(f"Предупреждение: папка {class_dir} не найдена. Класс {class_id} пропущен.")
            continue
        
        img = load_first_image(class_dir)
        if img is None:
            print(f"Предупреждение: нет изображений в {class_dir}. Класс {class_id} будет пустым.")
            continue
        
        processed = process_image(img)
        font_data[class_id] = processed
        show_image(processed, f"Класс {class_id}")
    
    # Класс 33 – фон (пустое изображение)
    font_data[33] = np.zeros((TARGET_SIZE, TARGET_SIZE), dtype=np.uint8)
    show_image(font_data[33], "Класс 33 (фон)")
    
    # Генерация Verilog
    with open(OUTPUT_FILE, 'w') as f:
        f.write("// Автоматически сгенерированный знакогенератор для 34 классов\n")
        f.write(f"// Размер символа: {TARGET_SIZE}x{TARGET_SIZE}\n")
        f.write("reg [23:0] font [0:33][0:23];\n\n")
        f.write("initial begin\n")
        
        for class_id in range(NUM_CLASSES):
            if font_data[class_id] is None:
                rows = [0] * TARGET_SIZE
                print(f"Класс {class_id} отсутствует, генерируем пустой.")
            else:
                rows = image_to_bit_rows(font_data[class_id])
            
            f.write(f"    // Класс {class_id}\n")
            for y, row_val in enumerate(rows):
                bin_str = format(row_val, '024b')
                f.write(f"    font[{class_id}][{y}] = 24'b{bin_str};  // строка {y}\n")
            f.write("\n")
        
        f.write("end\n")
    
    print(f"Файл {OUTPUT_FILE} успешно создан.")

if __name__ == "__main__":
    main()
# Распознавание рукописных русских букв на ПЛИС

Данный проект является модификацией репозитория [Verilog-Generator-of-Neural-Net-Digit-Detector-for-FPGA](https://github.com/ZFTurbo/Verilog-Generator-of-Neural-Net-Digit-Detector-for-FPGA).  
Основная задача – адаптировать нейросеть для распознавания **33 букв русского алфавита + фона** (всего 34 класса) и реализовать её на плате DE0-Nano с камерой OV7670 и дисплеем ILI9341.

## Требования
- Python 3.10
- Зависимости указаны в `requirements.txt`
- Quartus Prime (для компиляции Verilog-проекта)
- Плата DE0-Nano, камера OV7670, дисплей ILI9341

## Как использовать:
* python r01_train_neural_net_and_prepare_initial_weights.py
* python r02_rescale_weights_to_use_fixed_point_representation.py
* python r03_find_optimal_bit_for_weights.py
* python r04_verilog_generator_grayscale_file.py
* python r05_verilog_generator_neural_net_structure.py
Откройте проект из папки ./Verilog/imp/ и выполните полную компиляцию. Полученный .sof-файл загрузите в плату.

## Архитектура нейронной сети

![Neural Net Structure](https://github.com/ZFTurbo/Verilog-Generator-of-Neural-Net-Digit-Detector-for-FPGA/blob/master/images/Neural-Net-Structure.png "Neural Net Structure")

### Подключение компонентов

![Connection scheme](https://github.com/ZFTurbo/Verilog-Generator-of-Neural-Net-Digit-Detector-for-FPGA/blob/master/images/Connection-scheme.png "Connection scheme")
* Соедините пины с одинаковыми именами друг с другом
* Пины, обозначенные 'x', подключать не нужно

![De0-Nano connection](https://github.com/ZFTurbo/Verilog-Generator-of-Neural-Net-Digit-Detector-for-FPGA/blob/master/images/Connect-Detailed.jpg "De0-Nano connection")

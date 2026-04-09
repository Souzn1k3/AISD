import os
import numpy as np


def generate_datasets(num_sets=70, min_size=100, max_size=10_000, data_dir="data"):

    #создаём папку
    os.makedirs(data_dir, exist_ok=True) #если будет false ничего не будет

    # Генерируем размеры по логарифмической шкале
    sizes = np.logspace(
        np.log10(min_size),
        np.log10(max_size),
        num=num_sets,
        dtype=int
    )

    #убираем дубликаты после округления и сортируем
    sizes = sorted(set(sizes))

    for i, size in enumerate(sizes, start=1):
        #рандомные числа от 1 до 1000
        data = np.random.randint(1, 1001, size=size)

        filename = f"data_{i}.txt"
        filepath = os.path.join(data_dir, filename)

        with open(filepath, "w", encoding="utf-8") as file:
            file.write("\n".join(map(str, data)) + "\n")

    return sizes


def read_dataset(filepath):
    numbers = []
    with open(filepath, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if line:  # на случай пустых строк
                numbers.append(int(line))
    return numbers #возвращаем целые числа из файлов


def get_dataset_files(data_dir="data"): #сортировка

    files = []
    for filename in os.listdir(data_dir):
        if filename.startswith("data_") and filename.endswith(".txt"):
            files.append(filename)

    #сортировка по числу в имени файла
    files.sort(key=lambda name: int(name.replace("data_", "").replace(".txt", "")))
    return [os.path.join(data_dir, filename) for filename in files]
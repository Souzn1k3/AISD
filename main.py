import csv
import math
import os
import time
from statistics import mean

import matplotlib.pyplot as plt

from data_utils import generate_datasets, get_dataset_files, read_dataset
from stooge_sort import stooge_sort, make_list_copy, make_array_copy



# НАСТРОЙКИ


DATA_DIR = "data"
RESULTS_CSV = "results.csv"

# Генерирация наборы данных
NUM_SETS = 70
MIN_SIZE = 100
MAX_SIZE = 10_000


# Stooge sort медленный.
# Поэтому для реального запуска ставим практический предел.
# Иначе программа может работать очень долго.
MAX_BENCHMARK_SIZE = 700

# количество замеров
REPEATS = 3



# ИЗМЕРЕНИЕ ВРЕМЕНИ

#обязательная функция для подсчета
def measure_time_and_operations(sort_func, data, container_maker, repeats=3):


    times = []
    total_ops_list = []
    recursive_calls_list = []
    comparisons_list = []
    swaps_list = []

    for _ in range(repeats):
        #важно: копию создаём заранее, чтобы не включать это во время алгоритма
        test_data = container_maker(data)

        start = time.perf_counter()
        counter = sort_func(test_data)
        end = time.perf_counter()

        times.append(end - start)
        total_ops_list.append(counter.total_operations())
        recursive_calls_list.append(counter.recursive_calls)
        comparisons_list.append(counter.comparisons)
        swaps_list.append(counter.swaps)

    return {
        "avg_time": mean(times),
        "avg_total_ops": mean(total_ops_list),
        "avg_recursive_calls": mean(recursive_calls_list),
        "avg_comparisons": mean(comparisons_list),
        "avg_swaps": mean(swaps_list),
    }




def stooge_theoretical_value(n): #функция формула
    exponent = math.log(3, 1.5)
    return n ** exponent


def normalize(values):
    if not values:
        return values

    max_value = max(values)
    if max_value == 0:
        return [0 for _ in values]

    return [value / max_value for value in values]



# СОХРАНЕНИЕ РЕЗУЛЬТАТОВ


def save_results_to_csv(results, filename=RESULTS_CSV):
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, delimiter=";")

        writer.writerow([
            "size",
            "container_type",
            "avg_time",
            "avg_total_ops",
            "avg_recursive_calls",
            "avg_comparisons",
            "avg_swaps"
        ])

        for row in results:
            writer.writerow([
                row["size"],
                row["container_type"],
                f"{row['avg_time']:.10f}",
                f"{row['avg_total_ops']:.2f}",
                f"{row['avg_recursive_calls']:.2f}",
                f"{row['avg_comparisons']:.2f}",
                f"{row['avg_swaps']:.2f}"
            ])



# ПОСТРОЕНИЕ ГРАФИКОВ


def plot_results(results): #для сравнения list  и array

    list_results = [row for row in results if row["container_type"] == "list"]
    array_results = [row for row in results if row["container_type"] == "array"]

    list_sizes = [row["size"] for row in list_results]
    array_sizes = [row["size"] for row in array_results]

    list_times = [row["avg_time"] for row in list_results]
    array_times = [row["avg_time"] for row in array_results]

    list_ops = [row["avg_total_ops"] for row in list_results]
    array_ops = [row["avg_total_ops"] for row in array_results]

    #График времени
    plt.figure(figsize=(10, 6))
    plt.plot(list_sizes, list_times, marker="o", label="list")
    plt.plot(array_sizes, array_times, marker="s", label="array.array")
    plt.title("Зависимость времени работы Stooge sort от размера входных данных")
    plt.xlabel("Размер входных данных")
    plt.ylabel("Среднее время (секунды)")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig("time_plot.png")
    plt.show()

    #График количества операций
    plt.figure(figsize=(10, 6))
    plt.plot(list_sizes, list_ops, marker="o", label="list")
    plt.plot(array_sizes, array_ops, marker="s", label="array.array")
    plt.title("Зависимость количества операций Stooge sort от размера входных данных")
    plt.xlabel("Размер входных данных")
    plt.ylabel("Среднее количество операций")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig("operations_plot.png")
    plt.show()

    # Сравнение практики и теории
    theoretical = [stooge_theoretical_value(n) for n in list_sizes]
    norm_times = normalize(list_times)
    norm_theory = normalize(theoretical)

    plt.figure(figsize=(10, 6))
    plt.plot(list_sizes, norm_times, marker="o", label="Практика (время, list)")
    plt.plot(list_sizes, norm_theory, marker="^", label="Теория O(n^2.7095)")
    plt.title("Сравнение практического графика и теоретической оценки Stooge sort")
    plt.xlabel("Размер входных данных")
    plt.ylabel("Нормализованное значение")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig("theory_vs_practice.png")
    plt.show()



# ОСНОВНАЯ ПРОГРАММА


def main():
    # генерация данных
    print("Генерация наборов данных")
    generate_datasets(
        num_sets=NUM_SETS,
        min_size=MIN_SIZE,
        max_size=MAX_SIZE,
        data_dir=DATA_DIR
    )

    #получение списка файлов
    files = get_dataset_files(DATA_DIR)

    if not files:
        print("Файлы с данными не найдены.")
        return

    results = []

    print("\nНачинаем тестирование\n")

    for filepath in files:
        data = read_dataset(filepath)
        size = len(data)

        # Из-за крайне высокой сложности Stooge sort
        # пропускаем слишком большие наборы
        if size > MAX_BENCHMARK_SIZE:
            print(f"Пропуск набора размером {size}: слишком большой для Stooge sort")
            continue

        print(f"Обработка набора размером {size}")

        #Тест для list
        list_metrics = measure_time_and_operations(
            sort_func=stooge_sort,
            data=data,
            container_maker=make_list_copy,
            repeats=REPEATS
        )

        results.append({
            "size": size,
            "container_type": "list",
            **list_metrics
        })

        #тест для array.array
        array_metrics = measure_time_and_operations(
            sort_func=stooge_sort,
            data=data,
            container_maker=make_array_copy,
            repeats=REPEATS
        )

        results.append({
            "size": size,
            "container_type": "array",
            **array_metrics
        })

    if not results:
        print("Нет результатов для построения графиков.")
        return

    #сохраняем таблицу результатов
    save_results_to_csv(results)
    print(f"\nРезультаты сохранены в файл: {RESULTS_CSV}")

    # 4. Строим графики
    plot_results(results)

    print("\nГотово.")
    print("Созданы файлы:")
    print("- results.csv")
    print("- time_plot.png")
    print("- operations_plot.png")
    print("- theory_vs_practice.png")


if __name__ == "__main__":
    main()
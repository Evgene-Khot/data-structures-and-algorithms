#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ЛР 3. Простые сортировки и QuickSort с рандомизацией — стартовая заготовка.

Заготовка — это каркас, а не решение: заполните все TODO самостоятельно
в соответствии с КИМ-03 и правилами использования генеративного ИИ
(docs/ai-verification.md).

Запуск: python lab03-simple-sorts-quicksort-starter.py --variant N
"""
from __future__ import annotations

import argparse
import random
import statistics
import time
import csv
from math import log
import matplotlib.pyplot as plt

# ---------------------------------------------------------------------------
# 1. Простые сортировки со счётчиками (сортируют КОПИЮ входа, вход не меняют)
#    Каждая функция возвращает кортеж: (отсортированный список,
#    число сравнений ключей, число обменов/перемещений элементов).
# ---------------------------------------------------------------------------


def bubble_sort(a: list) -> tuple[list, int, int]:
    """Сортировка пузырьком. Ожидаемая сложность: TODO (обосновать в отчёте).

    Подсказка: досрочный выход, если за проход не было ни одного обмена, —
    именно он даёт лучший случай на упорядоченном входе.
    """
    # TODO: реализовать; считать сравнения и обмены
    result = list(a)
    comparisons = swaps = 0
    for end in range(len(result) - 1, 0, -1):
        swapped = False
        for i in range(end):
            comparisons += 1
            if result[i + 1] < result[i]:
                result[i], result[i + 1] = result[i + 1], result[i]
                swaps += 1
                swapped = True
        if not swapped:
            break
    return result, comparisons, swaps


def insertion_sort(a: list) -> tuple[list, int, int]:
    """Сортировка вставками. Ожидаемая сложность: TODO (лучший/худший случаи)."""
    # TODO: реализовать; считать сравнения и перемещения (сдвиги)
    result = list(a)
    comparisons = shifts = 0
    for i in range(1, len(result)):
        value = result[i]
        j = i
        while j > 0:
            comparisons += 1
            if not value < result[j - 1]:
                break
            result[j] = result[j - 1]
            shifts += 1
            j -= 1
        result[j] = value
    return result, comparisons, shifts


def selection_sort(a: list) -> tuple[list, int, int]:
    """Сортировка выбором. Ожидаемая сложность: TODO (почему не зависит от входа?)."""
    # TODO: реализовать; считать сравнения и обмены
    result = list(a)
    comparisons = swaps = 0
    for i in range(len(result) - 1):
        min_index = i
        for j in range(i + 1, len(result)):
            comparisons += 1
            if result[j] < result[min_index]:
                min_index = j
        if min_index != i:
            result[i], result[min_index] = result[min_index], result[i]
            swaps += 1
    return result, comparisons, swaps


# ---------------------------------------------------------------------------
# 2. QuickSort с рандомизированным опорным элементом
# ---------------------------------------------------------------------------


def quick_sort(a: list, rng: random.Random | None = None) -> list:
    """QuickSort с выбором опорного через rng.randrange. Возвращает новый список.

    Ожидаемая сложность: в среднем TODO, в худшем случае TODO (обосновать
    в отчёте, объяснить роль рандомизации). rng передаётся снаружи, чтобы
    запуск был воспроизводим по seed варианта.
    """
    if rng is None:
        rng = random.Random()
    # TODO: реализовать (рекурсивно или циклом со стеком);
    # TODO: опорный элемент — a[rng.randrange(lo, hi)], не первый и не последний.
    result = list(a)
    pending = [(0, len(result))]
    while pending:
        lo, hi = pending.pop()
        size = hi - lo
        if size < 2:
            continue
        if size == 2:
            if result[lo + 1] < result[lo]:
                result[lo], result[lo + 1] = result[lo + 1], result[lo]
            continue

        pivot = result[rng.randrange(lo + 1, hi - 1)]
        less = i = lo
        greater = hi

        # [lo, less) < pivot, [less, i) == pivot, [greater, hi) > pivot.
        while i < greater:
            if result[i] < pivot:
                result[less], result[i] = result[i], result[less]
                less += 1
                i += 1
            elif pivot < result[i]:
                greater -= 1
                result[i], result[greater] = result[greater], result[i]
            else:
                i += 1

        # Меньший диапазон обрабатывается первым, чтобы стек занимал O(log n).
        left = (lo, less)
        right = (greater, hi)
        if less - lo < hi - greater:
            pending.extend((right, left))
        else:
            pending.extend((left, right))
    return result


# ---------------------------------------------------------------------------
# 3. Демонстрация стабильности на парах (ключ, метка)
# ---------------------------------------------------------------------------


def stability_demo() -> None:
    """Показать, какие из четырёх сортировок стабильны.

    План: взять массив пар (ключ, метка) с повторяющимися ключами, например
    [(2, "a"), (1, "b"), (2, "c"), (1, "d")], отсортировать каждой сортировкой
    по ключу (сравнение только по p[0]!) и напечатать порядок меток при равных
    ключах. Вывод о стабильности каждой сортировки включить в отчёт.
    """
    # TODO: подготовить пары, прогнать все четыре сортировки, напечатать итог
    class KeyedPair:
        def __init__(self, pair: tuple[int, str]):
            self.pair = pair

        def __lt__(self, other: KeyedPair) -> bool:
            return self.pair[0] < other.pair[0]

    pairs = [(2, "a"), (2, "b"), (1, "c")]
    items = [KeyedPair(pair) for pair in pairs]
    print(f"\nПроверка стабильности на {pairs}")
    for name, fn in ALGORITHMS.items():
        result = [item.pair for item in fn(items)]
        labels = [label for key, label in result if key == 2]
        print(f"  {name:<15} {result}  метки для ключа 2: {labels}")


# ---------------------------------------------------------------------------
# 4. Классы входов (данные по варианту, детерминированно по seed)
# ---------------------------------------------------------------------------


def make_inputs(n: int, seed: int) -> dict[str, list[int]]:
    """Три класса входов размера n: упорядоченный, случайный, обратный."""
    rng = random.Random(seed + n)  # свой поток для каждого размера
    data = [rng.randint(-1_000_000, 1_000_000) for _ in range(n)]
    return {
        "упорядоченный": sorted(data),
        "случайный": data,
        "обратный": sorted(data, reverse=True),
    }


# ---------------------------------------------------------------------------
# 5. Верификация (шаги 1–3 методики docs/ai-verification.md)
# ---------------------------------------------------------------------------

ALGORITHMS = {
    "bubble_sort": lambda a: bubble_sort(a)[0],
    "insertion_sort": lambda a: insertion_sort(a)[0],
    "selection_sort": lambda a: selection_sort(a)[0],
    "quick_sort": lambda a: quick_sort(a, random.Random(0)),
}


def is_sorted(a: list) -> bool:
    """Инвариант 1: неубывающий порядок элементов."""
    return all(a[i] <= a[i + 1] for i in range(len(a) - 1))


def self_check() -> None:
    """Граничные случаи, инварианты сортировки и сверка с эталоном sorted()."""
    boundary = [
        [],                    # пустой массив
        [7],                   # один элемент
        [5, 5, 5, 5],          # все элементы равны
        [1, 2, 3, 4, 5],       # уже отсортирован
        [5, 4, 3, 2, 1],       # обратный порядок
    ]
    for name, fn in ALGORITHMS.items():
        for a in boundary:
            res = fn(list(a))
            assert is_sorted(res), f"{name}: нарушен порядок на {a}"
            assert sorted(res) == sorted(a), f"{name}: не перестановка входа {a}"

    # Сверка с эталоном из стандартной библиотеки на сотнях случайных входов.
    rng = random.Random(0)
    for _ in range(300):
        a = [rng.randint(-100, 100) for _ in range(rng.randint(0, 80))]
        expected = sorted(a)
        for name, fn in ALGORITHMS.items():
            assert fn(list(a)) == expected, f"{name}: расходится с sorted() на {a}"

    # Счётчики: у сортировки выбором ровно n*(n-1)/2 сравнений на любом входе.
    _, comparisons, _ = selection_sort([3, 1, 2, 5, 4])
    assert comparisons == 10, "selection_sort: неверный счётчик сравнений"
    print("self_check: OK")


# ---------------------------------------------------------------------------
# 6. Бенчмарк (методика — docs/reproducibility.md)
# ---------------------------------------------------------------------------

SIZES_QUADRATIC = [500, 1_000, 2_000, 4_000, 8_000]     # для простых сортировок
SIZES_QUICK = [1_000, 3_000, 10_000, 30_000, 100_000]   # для QuickSort
REPEATS = 5


def bench(fn, data: list) -> float:
    """Медиана времени выполнения fn(копия data) по REPEATS запускам, с прогревом."""
    fn(list(data))  # прогрев — не учитывается
    times = []
    for _ in range(REPEATS):
        arg = list(data)  # свежая копия: сортировка не должна получать свой результат
        t0 = time.perf_counter()
        fn(arg)
        times.append(time.perf_counter() - t0)
    return statistics.median(times)


def run_benchmarks(seed: int) -> None:
    """Замеры всех алгоритмов на трёх классах входов; результат — таблица в stdout."""
    plans = [
        ("bubble_sort", ALGORITHMS["bubble_sort"], SIZES_QUADRATIC),
        ("insertion_sort", ALGORITHMS["insertion_sort"], SIZES_QUADRATIC),
        ("selection_sort", ALGORITHMS["selection_sort"], SIZES_QUADRATIC),
        ("quick_sort", lambda a: quick_sort(a, random.Random(seed)), SIZES_QUICK),
    ]
    for name, fn, sizes in plans:
        print(f"\n{name}:")
        for n in sizes:
            for cls, data in make_inputs(n, seed).items():
                print(f"  n={n:>7}  вход={cls:<13} t={bench(fn, data):.6f} c")
    # TODO: построить log-log графики (matplotlib) по классам входов;
    # TODO: сопоставить наклоны с O(n^2) и O(n log n), объяснить расхождения
    #       (в т. ч. лучший случай вставок и поведение пузырька на упорядоченном входе);
    # TODO: включить в отчёт таблицы счётчиков сравнений/обменов.

    counted = {
        "bubble_sort": ("обмены", bubble_sort),
        "insertion_sort": ("сдвиги", insertion_sort),
        "selection_sort": ("обмены", selection_sort),
    }
    classes = make_inputs(0, seed)
    fig, axes = plt.subplots(1, len(classes), figsize=(15, 4.5))
    print("\nНаклоны log-log по замерам для графика:")
    for ax, cls in zip(axes, classes):
        print(f"  {cls}:")
        for name, fn, sizes in plans:
            times = [bench(fn, make_inputs(n, seed)[cls]) for n in sizes]
            log_sizes = [log(n) for n in sizes]
            slope, _ = statistics.linear_regression(
                log_sizes, [log(elapsed) for elapsed in times]
            )
            if name == "quick_sort":
                expected, _ = statistics.linear_regression(
                    log_sizes, [log(n * log(n)) for n in sizes]
                )
            elif cls == "упорядоченный" and name in ("bubble_sort", "insertion_sort"):
                expected = 1.0
            else:
                expected = 2.0
            print(f"    {name:<15} замер {slope:.2f}, ориентир {expected:.2f}")
            ax.loglog(sizes, times, marker="o", label=name)

        ax.set(
            title=cls,
            xlabel="Размер входа n",
            ylabel="Медианное время, с",
        )
        ax.grid(True, which="both", alpha=0.25)
        ax.legend()

    fig.suptitle(f"ЛР 3. Сортировки (seed={seed})")
    fig.tight_layout()
    plot_path = f"lab03_timings_seed_{seed}.png"
    fig.savefig(plot_path, dpi=160)
    plt.close(fig)

    counts_path = f"lab03_counts_seed_{seed}.csv"
    print("\nСчётчики операций (для вставок считаются только сдвиги):")
    print(f"{'Алгоритм':<15} {'n':>6} {'Вход':<13} {'Сравнения':>12} {'Операции':>12}")
    with open(counts_path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(
            ["Алгоритм", "n", "Вход", "Сравнения", "Тип операции", "Операции"]
        )
        for n in SIZES_QUADRATIC:
            for cls, data in make_inputs(n, seed).items():
                for name, (operation, fn) in counted.items():
                    _, comparisons, operations = fn(data)
                    writer.writerow([name, n, cls, comparisons, operation, operations])
                    print(
                        f"{name:<15} {n:>6} {cls:<13} "
                        f"{comparisons:>12} {operations:>12}"
                    )
    print(f"Таблица сохранена в {counts_path}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--variant", type=int, required=True, help="номер варианта")
    args = ap.parse_args()
    seed = 30 + args.variant
    random.seed(seed)
    self_check()
    stability_demo()
    run_benchmarks(seed)


if __name__ == "__main__":
    main()

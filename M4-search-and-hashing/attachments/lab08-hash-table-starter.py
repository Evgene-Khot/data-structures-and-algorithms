#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ЛР 8. Хеш-таблица с отдельным цепочечным хешированием — стартовая заготовка.

Заготовка — это каркас, а не решение: заполните все TODO самостоятельно
в соответствии с КИМ-08 и правилами использования генеративного ИИ
(docs/ai-verification.md).

Запуск: python lab08-hash-table-starter.py --variant N
"""
from __future__ import annotations

import argparse
import random
import statistics
import string
import time

import matplotlib.pyplot as plt

# ---------------------------------------------------------------------------
# 1. Хеш-функции для строковых ключей
# ---------------------------------------------------------------------------

P = 31  # основание полинома (простое число, близкое к размеру алфавита)


def poly_hash(key: str, mod: int) -> int:
    """Полиномиальный хеш строки по модулю mod.

    h(s) = (s[0]·P^(k-1) + s[1]·P^(k-2) + … + s[k-1]) mod mod,
    где s[i] — код символа (ord). Ожидаемое свойство: равномерное
    распределение ключей по бакетам (обосновать в отчёте).
    """
    # TODO: реализовать по схеме Горнера, беря остаток на каждом шаге
    result = 0
    for char in key:
        result = (result * P + ord(char)) % mod
    return result


def bad_hash(key: str, mod: int) -> int:
    """Заведомо плохая хеш-функция: только первый символ ключа.

    Все ключи с общим первым символом попадают в один бакет — используется
    в эксперименте с гистограммой длин цепочек как контрпример.
    """
    return (ord(key[0]) if key else 0) % mod


# ---------------------------------------------------------------------------
# 2. Хеш-таблица с отдельными цепочками
# ---------------------------------------------------------------------------


class HashTable:
    """Хеш-таблица: бакеты — списки пар (ключ, значение) (отдельные цепочки).

    Инварианты (проверяются в check_invariants):
      1) каждая пара лежит в бакете с индексом hash_fn(ключ, число бакетов);
      2) сумма длин всех цепочек равна len(таблицы);
      3) ключи внутри таблицы не повторяются.
    """

    INITIAL_CAPACITY = 8

    def __init__(self, capacity: int = INITIAL_CAPACITY, hash_fn=poly_hash,
                 max_load_factor: float = 0.75) -> None:
        self._buckets: list[list[tuple[str, object]]] = [[] for _ in range(capacity)]
        self._size = 0
        self._hash_fn = hash_fn
        # max_load_factor=float("inf") отключает rehash — нужно в эксперименте,
        # где коэффициент загрузки задаётся вручную
        self._max_load_factor = max_load_factor

    def _bucket_index(self, key: str) -> int:
        """Индекс бакета для ключа при текущем числе бакетов."""
        return self._hash_fn(key, len(self._buckets))

    @property
    def load_factor(self) -> float:
        """Коэффициент загрузки α = размер / число бакетов."""
        return self._size / len(self._buckets)

    def put(self, key: str, value: object) -> None:
        """Вставить пару или обновить значение существующего ключа.

        После вставки нового ключа при load_factor > max_load_factor
        вызвать _rehash(). Средняя сложность: TODO (обосновать в отчёте).
        """
        # TODO: найти ключ в своей цепочке; обновить либо добавить пару,
        # TODO: увеличить _size и при необходимости выполнить _rehash()
        bucket = self._buckets[self._bucket_index(key)]
        for i, (stored_key, _) in enumerate(bucket):
            if stored_key == key:
                bucket[i] = (key, value)
                return
        bucket.append((key, value))
        self._size += 1
        if self.load_factor > self._max_load_factor:
            self._rehash()

    def get(self, key: str, default: object = None) -> object:
        """Вернуть значение по ключу или default, если ключа нет."""
        # TODO: просмотреть цепочку бакета ключа
        for stored_key, value in self._buckets[self._bucket_index(key)]:
            if stored_key == key:
                return value
        return default

    def delete(self, key: str) -> None:
        """Удалить ключ; если ключа нет — возбудить KeyError."""
        # TODO: удалить пару из цепочки, уменьшить _size
        bucket = self._buckets[self._bucket_index(key)]
        for i, (stored_key, _) in enumerate(bucket):
            if stored_key == key:
                del bucket[i]
                self._size -= 1
                return
        raise KeyError(key)

    def __len__(self) -> int:
        return self._size

    def _rehash(self) -> None:
        """Удвоить число бакетов и заново распределить все пары."""
        # TODO: создать новые бакеты и переложить пары по новым индексам
        old_buckets = self._buckets
        self._buckets = [[] for _ in range(2 * len(old_buckets))]
        for bucket in old_buckets:
            for key, value in bucket:
                self._buckets[self._bucket_index(key)].append((key, value))

    def chain_lengths(self) -> list[int]:
        """Длины всех цепочек — сырьё для гистограммы."""
        return [len(bucket) for bucket in self._buckets]


# ---------------------------------------------------------------------------
# 3. Верификация: инварианты, граничные случаи, сверка с dict
# ---------------------------------------------------------------------------


def check_invariants(table: HashTable) -> None:
    """Программная проверка инвариантов таблицы (см. docstring HashTable)."""
    n_buckets = len(table._buckets)
    seen: set[str] = set()
    for i, bucket in enumerate(table._buckets):
        for key, _value in bucket:
            assert table._hash_fn(key, n_buckets) == i, \
                f"ключ {key!r} лежит не в своём бакете"
            assert key not in seen, f"ключ {key!r} встречается дважды"
            seen.add(key)
    assert sum(table.chain_lengths()) == len(table), \
        "сумма длин цепочек не равна размеру таблицы"


def random_keys(rng: random.Random, n: int, length: int = 8) -> list[str]:
    """n различных случайных строковых ключей фиксированной длины."""
    keys: set[str] = set()
    while len(keys) < n:
        keys.add("".join(rng.choice(string.ascii_lowercase) for _ in range(length)))
    return list(keys)


def self_check() -> None:
    """Граничные и типовые случаи + сверка поведения с эталоном dict."""
    t = HashTable()
    assert len(t) == 0
    assert t.get("нет") is None  # отсутствующий ключ -> default
    t.put("a", 1)
    t.put("a", 2)  # обновление значения, а не дубликат
    assert len(t) == 1 and t.get("a") == 2
    t.delete("a")
    assert len(t) == 0
    try:
        t.delete("a")
        raise AssertionError("delete отсутствующего ключа обязан дать KeyError")
    except KeyError:
        pass

    # rehash: после массовой вставки α не превышает порога, ключи не теряются
    t = HashTable()
    rng = random.Random(0)
    for key in random_keys(rng, 100):
        t.put(key, 0)
    assert len(t) == 100 and t.load_factor <= t._max_load_factor
    check_invariants(t)

    # сверка с dict на последовательности случайных операций
    t, etalon = HashTable(), {}
    keys = random_keys(rng, 40)
    for _ in range(2000):
        key, op = rng.choice(keys), rng.random()
        if op < 0.5:
            value = rng.randint(0, 999)
            t.put(key, value)
            etalon[key] = value
        elif op < 0.8:
            assert t.get(key, -1) == etalon.get(key, -1)
        elif key in etalon:
            t.delete(key)
            del etalon[key]
        assert len(t) == len(etalon)
    check_invariants(t)
    print("self_check: OK")


# ---------------------------------------------------------------------------
# 4. Эксперимент: гистограмма длин цепочек для двух хеш-функций
# ---------------------------------------------------------------------------


def chain_length_experiment(seed: int, n_keys: int = 2000, capacity: int = 512) -> None:
    """Распределение длин цепочек: poly_hash против bad_hash на одном наборе ключей."""
    rng = random.Random(seed)
    keys = random_keys(rng, n_keys)
    for name, fn in [("poly_hash", poly_hash), ("bad_hash", bad_hash)]:
        # ёмкость фиксирована (rehash отключён), чтобы гистограммы были сравнимы
        table = HashTable(capacity=capacity, hash_fn=fn, max_load_factor=float("inf"))
        for key in keys:
            table.put(key, 0)
        check_invariants(table)
        lengths = table.chain_lengths()
        print(f"{name}: max цепочка = {max(lengths)}, "
              f"пустых бакетов = {lengths.count(0)} из {capacity}")
        # TODO: построить гистограмму длин цепочек (matplotlib) и включить в отчёт;
        # TODO: объяснить различие распределений качеством хеш-функций.
        if name == "bad_hash":
            plot_chain_lengths(seed, keys, capacity, lengths)

def plot_chain_lengths(seed: int, keys: list[str], capacity: int,
                       bad_lengths: list[int]) -> None:
    # Каркас не сохраняет полиномиальные цепочки. Для графика нужны только их длины.
    poly_lengths = [0] * capacity
    for key in keys:
        poly_lengths[poly_hash(key, capacity)] += 1
    distributions = {"poly_hash": poly_lengths, "bad_hash": bad_lengths}
    basename = f"lab08-chain-lengths-seed-{seed}"
    with open(f"{basename}.csv", "w", encoding="utf-8", newline="") as file:
        print("variant,seed,hash_function,bucket_index,chain_length", file=file)
        for name, lengths in distributions.items():
            for i, length in enumerate(lengths):
                print(seed - 30, seed, name, i, length, sep=",", file=file)

    colors = {"poly_hash": "C0", "bad_hash": "C1"}
    fig, axes = plt.subplots(1, 2, figsize=(12, 4), sharey=True, layout="constrained")
    for ax, (name, lengths) in zip(axes, distributions.items()):
        bins = [i - 0.5 for i in range(max(lengths) + 2)]
        ax.hist(lengths, bins=bins, color=colors[name])
        ax.set_title(f"{name} — пустых: {lengths.count(0)}, максимум: {max(lengths)}")
        ax.set_xlabel("Длина цепочки")
        ax.grid(axis="y", alpha=0.3)
    axes[0].set_yscale("symlog", linthresh=1)
    axes[0].set_ylabel("Число бакетов")
    fig.suptitle(f"Распределение длин цепочек: {len(keys)} ключей, {capacity} бакетов, seed={seed}")
    filename = f"{basename}.png"
    fig.savefig(filename, dpi=160)
    plt.close(fig)
    print(f"Гистограммы сохранены в {filename}")

# ---------------------------------------------------------------------------
# 5. Бенчмарк: среднее время операций от α (методика — docs/reproducibility.md)
# ---------------------------------------------------------------------------

ALPHAS = [0.1, 0.25, 0.5, 0.75, 1.0, 2.0]
CAPACITY = 4096  # фиксированная ёмкость: α регулируется числом ключей
N_PROBES = 1000  # число операций get в одном замере
REPEATS = 5


def bench(fn) -> float:
    """Медиана времени выполнения fn() по REPEATS запускам, с прогревом."""
    fn()  # прогрев — не учитывается
    times = []
    for _ in range(REPEATS):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t0)
    return statistics.median(times)


def run_benchmarks(seed: int) -> None:
    """Среднее время get при разных α + сравнение со встроенным dict."""
    rng = random.Random(seed)
    print("\nсреднее время get, мкс/операция:")
    for alpha in ALPHAS:
        n = int(CAPACITY * alpha)
        keys = random_keys(rng, n)
        table = HashTable(capacity=CAPACITY, max_load_factor=float("inf"))
        etalon = {}
        for key in keys:
            table.put(key, 0)
            etalon[key] = 0
        probes = [rng.choice(keys) for _ in range(N_PROBES)]

        def probe_table() -> None:
            for key in probes:
                table.get(key)

        def probe_dict() -> None:
            for key in probes:
                etalon.get(key)

        t_table = bench(probe_table) / N_PROBES * 1e6
        t_dict = bench(probe_dict) / N_PROBES * 1e6
        print(f"  α={alpha:>4}  HashTable={t_table:8.3f}  dict={t_dict:8.3f}")
    # TODO: аналогично замерить put; построить график «время от α»;
    # TODO: в отчёте объяснить рост времени с α и разрыв с dict
    #       (реализация на C, открытая адресация, кэширование хешей).
    _check_variant(seed)
    # Отдельный проход для графика: get и put на одинаковых ключах,
    # упорядоченных перед выбором проб независимо от PYTHONHASHSEED.
    _export_timings(seed)


def _check_variant(seed: int) -> None:
    """Сверить операции и инварианты после каждого шага на своём seed."""
    rng = random.Random(seed)
    keys = sorted(random_keys(rng, 40))
    table, etalon = HashTable(), {}
    missing = object()
    for _ in range(2000):
        key = rng.choice(keys)
        op = rng.randrange(3)
        if op == 0:
            value = rng.randint(0, 999)
            table.put(key, value)
            etalon[key] = value
        elif op == 1:
            assert table.get(key, missing) == etalon.get(key, missing)
        elif key in etalon:
            table.delete(key)
            del etalon[key]
        else:
            try:
                table.delete(key)
            except KeyError:
                pass
            else:
                raise AssertionError(f"delete({key!r}) не вызвал KeyError")
        assert len(table) == len(etalon)
        check_invariants(table)
        for candidate in keys:
            assert table.get(candidate, missing) == etalon.get(candidate, missing)
    print(f"variant_self_check: OK (seed={seed}, 2000 операций)")


def _export_timings(seed: int) -> None:
    """Измерить успешный get и обновление put при неизменном α таблицы."""
    rng = random.Random(seed)
    rows = []
    results = {}
    for alpha in ALPHAS:
        n = int(CAPACITY * alpha)
        keys = sorted(random_keys(rng, n))
        table = HashTable(capacity=CAPACITY, max_load_factor=float("inf"))
        etalon = dict.fromkeys(keys, 0)
        for key in keys:
            table.put(key, 0)
        probes = [rng.choice(keys) for _ in range(N_PROBES)]
        actual_alpha = table.load_factor

        def get_table() -> None:
            for key in probes:
                table.get(key)

        def get_dict() -> None:
            for key in probes:
                etalon.get(key)

        def put_table() -> None:
            for key in probes:
                table.put(key, 1)

        def put_dict() -> None:
            for key in probes:
                etalon[key] = 1

        cases = (
            ("get_hit", "HashTable", get_table),
            ("get_hit", "dict", get_dict),
            ("put_update", "HashTable", put_table),
            ("put_update", "dict", put_dict),
        )
        for operation, implementation, batch in cases:
            duration = bench(batch) * 1e6 / N_PROBES
            points = results.setdefault((operation, implementation), [])
            points.append((actual_alpha, duration))
            rows.append((
                seed - 30, seed, alpha, actual_alpha, CAPACITY, n,
                operation, implementation, N_PROBES, REPEATS, duration,
            ))
        assert len(table) == len(etalon) == n
        check_invariants(table)
        assert all(table.get(key) == value for key, value in etalon.items())

    basename = f"lab08-timings-seed-{seed}"
    with open(f"{basename}.csv", "w", encoding="utf-8", newline="") as file:
        print("variant,seed,alpha_target,alpha_actual,capacity,key_count,operation,"
              "implementation,operations_per_repeat,repeats,median_us_per_operation", file=file)
        for values in rows:
            print(*values, sep=",", file=file)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4), sharey=True, layout="constrained")
    panels = [("get_hit", "get: ключ найден"), ("put_update", "put: обновление ключа")]
    for ax, (operation, title) in zip(axes, panels):
        for name, style in [("HashTable", "o-"), ("dict", "s--")]:
            actual_alphas, times = zip(*results[operation, name])
            ax.loglog(actual_alphas, times, style, label=name)
        ax.set_xticks(actual_alphas, labels=[f"{alpha:g}" for alpha in ALPHAS])
        ax.set_title(title)
        ax.set_xlabel("α таблицы HashTable (приближённо)")
        ax.grid(True, which="both", alpha=0.3)
        ax.legend()
    axes[0].set_ylabel("Медианное время, мкс/операция")
    fig.suptitle(f"Время операций от загрузки: {CAPACITY} бакетов, seed={seed}")
    filename = f"{basename}.png"
    fig.savefig(filename, dpi=160)
    plt.close(fig)
    print(f"Графики сохранены в {filename}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--variant", type=int, required=True, help="номер варианта")
    args = ap.parse_args()
    seed = 30 + args.variant
    random.seed(seed)
    self_check()
    chain_length_experiment(seed)
    run_benchmarks(seed)


if __name__ == "__main__":
    main()

import time
import sys


def run(stream, hll, chunk_size=500):
    exact = set()
    total = len(stream)
    start = time.perf_counter()

    for i, item in enumerate(stream):
        hll.add(item)
        exact.add(item)

        if (i + 1) % chunk_size == 0 or (i + 1) == total:
            true_count = len(exact)
            estimated = hll.cardinality()
            error = abs(estimated - true_count) / true_count * 100 if true_count else 0
            elapsed = time.perf_counter() - start
            set_bytes = sys.getsizeof(exact) + sum(sys.getsizeof(e) for e in exact)

            yield {
                "processed": i + 1,
                "total": total,
                "true_count": true_count,
                "estimated": estimated,
                "error_pct": error,
                "hll_bytes": hll.memory_bytes(),
                "set_bytes": set_bytes,
                "elapsed": elapsed,
            }
            
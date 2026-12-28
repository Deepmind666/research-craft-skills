"""Synthetic full-block prefix reuse and illustrative timings. No vLLM installation required."""
import argparse
import csv
from pathlib import Path
from statistics import fmean

BLOCK = 16
FIXED_MS = 14
MS_PER_UNCACHED_TOKEN = 1 / 16
TPOT_MS = 8
RUNS = (1, 2, 4, 8, 16)
OUTPUTS = (16, 64, 256, 1024)


def common(left, right):
    for i, (a, b) in enumerate(zip(left, right)):
        if a != b:
            return i
    return min(len(left), len(right))


def reused(available, current):
    # The examples always have a new suffix. No identical full-prompt case.
    prefix = common(available, current)
    if prefix == len(current):
        raise ValueError("This example requires at least one new token")
    return BLOCK * (prefix // BLOCK)


def question(i, document_first):
    instructions = [11] * 96
    document = [22] * 1536
    q = [100 + i] * 64
    return instructions + (document + q if document_first else q + document)


def ttft(uncached):
    return FIXED_MS + MS_PER_UNCACHED_TOKEN * uncached


def evaluate():
    a, b = question(0, True), question(0, False)
    total = len(a)
    remain = [total, total - reused(b, question(1, False)), total - reused(a, question(1, True))]
    # One cached prompt, one purely appended turn, no cached output blocks.
    appended = a + [77] * 128
    updated = appended.copy()
    updated[19] = 31
    kept = [reused(a, appended), reused(a, updated)]
    turns = [len(appended) - x for x in kept]
    edge = []
    for p in (31, 32, 45, 48):
        source = [1] * 64
        dest = source.copy()
        dest[p] = 2
        hit = reused(source, dest)
        edge.append((p, hit, len(dest) - hit))
    # Every question after the first has a distinct first question token.
    # Runs do not share state. Within a run earlier complete blocks stay resident.
    times = []
    for count in RUNS:
        latencies = [[ttft(total)] * count]
        for doc_first in (False, True):
            prompts = [question(i, doc_first) for i in range(count)]
            latencies.append([ttft(total - max((reused(prev, cur) for prev in prompts[:i]), default=0))
                              for i, cur in enumerate(prompts)])
        times.append((count, *(fmean(x) for x in latencies)))
    end = []
    for length in OUTPUTS:
        cold, warm = (ttft(x) + (length - 1) * TPOT_MS for x in (total, remain[2]))
        end.append((length, cold, warm, (cold - warm) / cold))
    return dict(total=total, remaining=remain, boundaries=edge, retained=kept, turns=turns,
                times=times, duration=end)


def table(d):
    yield ("page", "comparison", "quantity", "value", "unit")
    for case, x in zip(("off", "question_first", "document_first"), d["remaining"]):
        yield (2, case, "uncached", x, "tokens")
        yield (2, case, "reused", d["total"] - x, "tokens")
    for p, hit, left in d["boundaries"]:
        yield (4, f"common_{p}", "reused", hit, "tokens")
        yield (4, f"common_{p}", "uncached", left, "tokens")
    for i, case in enumerate(("append", "edit_token_20")):
        yield (5, case, "reused", d["retained"][i], "tokens")
        yield (5, case, "uncached", d["turns"][i], "tokens")
    for batch, *values in d["times"]:
        for case, value in zip(("off", "question_first", "document_first"), values):
            yield (6, f"{batch}_questions_{case}", "mean_ttft", value, "ms")
    for length, cold, warm, saving in d["duration"]:
        yield (7, f"{length}_output_tokens", "off_e2e", cold, "ms")
        yield (7, f"{length}_output_tokens", "warm_document_first_e2e", warm, "ms")
        yield (7, f"{length}_output_tokens", "relative_reduction", round(saving * 100, 4), "%")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="write a TSV to a new file")
    args = parser.parse_args()
    rows = list(table(evaluate()))
    if args.out:
        with args.out.open("x", encoding="utf-8", newline="") as f:
            csv.writer(f, delimiter="\t", lineterminator="\n").writerows(rows)
    else:
        for row in rows:
            print("\t".join(map(str, row)))

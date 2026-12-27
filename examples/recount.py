"""Rebuild the fictional paired RAG example. Python 3.9+, offline, no model calls.

Each question has one required evidence passage. The arrays specify counts by
question type. Indices 0..5 correspond to k=3..8. This is an accounting example,
not a model of a retriever or a generator. Intermediate paths are deliberately
simple: a question changes pass/fail at most once. Only k=3 and k=8 include
extra labels for correct answers without a valid citation.
"""
from collections import Counter, namedtuple
from dataclasses import dataclass

# Total, hits at 3, passes at 3, then cumulative counts by depth:
# new hits / regressions / repairs among old hits / passes among new hits.
Case = namedtuple('Case', 'total hits passes new lost fixed converted')
CASES = {
    '版本差异': Case(200, 150, 126, [0,9,15,19,23,25], [0,5,13,23,35,46], [0,1,2,3,3,4], [0,4,6,8,9,10]),
    '型号差异': Case(200, 150, 124, [0,9,14,19,22,25], [0,5,11,18,27,34], [0,2,3,4,5,6], [0,4,6,8,9,10]),
    '条件限制': Case(200, 140, 114, [0,10,16,22,26,30], [0,4,8,13,19,24], [0,1,3,4,5,6], [0,5,8,11,12,14]),
    '操作步骤': Case(150, 105, 86, [0,9,14,19,22,25], [0,2,4,6,9,12], [0,2,3,4,5,6], [0,5,8,11,13,14]),
    '参数查询': Case(150, 110, 94, [0,7,11,15,18,20], [0,1,3,5,7,9], [0,1,2,3,4,5], [0,4,7,9,11,12]),
    '术语释义': Case(100, 65, 56, [0,6,9,11,13,15], [0,1,2,3,4,5], [0,1,1,2,2,3], [0,3,6,8,9,10]),
}

@dataclass(frozen=True)
class Question:
    kind: str
    rank: int  # 9 means absent from the first eight passages
    passed: tuple


def rows():
    for kind, c in CASES.items():
        for n in range(c.total):
            if n < c.passes:
                rank, flags = 1 + n % 3, [n >= count for count in c.lost]
            elif n < c.hits:
                rank, flags = 1 + n % 3, [n - c.passes < count for count in c.fixed]
            else:
                j = n - c.hits
                rank = next((i + 3 for i, count in enumerate(c.new) if j < count), 9)
                flags = [j < count for count in c.converted]
            assert all(not ok or rank <= k for k, ok in enumerate(flags, 3))
            yield Question(kind, rank, tuple(flags))


def metrics(items, k):
    count = Counter()
    for q in items:
        old, now = q.passed[0], q.passed[k - 3]
        count.update(total=1, hits=int(q.rank <= k), passed=int(now),
                     kept=int(old and now), lost=int(old and not now),
                     fixed=int(not old and now and q.rank <= 3),
                     converted=int(now and q.rank > 3), new=int(3 < q.rank <= k))
    count['gain'] = count['fixed'] + count['converted']
    count['net'] = count['gain'] - count['lost']
    assert count['passed'] == count['kept'] + count['gain']
    return dict(count)


def series():
    data = list(rows())
    by_type = {name: [q for q in data if q.kind == name] for name in CASES}
    return {name: [metrics(items, k) for k in range(3, 9)]
            for name, items in [('合计', data), *by_type.items()]}


def main():
    groups = series()
    print('构造样例，仅复算题数，不代表模型实测。')
    print('K    总题数   命中   合格   保留   转差   旧题转好   新命中合格')
    for k, v in enumerate(groups['合计'], 3):
        print(k, *(f'{v[key]:7d}' for key in ('total','hits','passed','kept','lost','fixed','converted')))
    print('题型         K=3 到 K=8 的合格题数        转好  转差  净增')
    for name, values in groups.items():
        last = values[-1]
        print(name, *(f'{v["passed"]:4d}' for v in values),
              *(f'{last[key]:5d}' for key in ('gain','lost','net')))
    # Independent aggregate inputs: correct answer, but missing/wrong citation.
    for k, uncited in [(3, 60), (8, 110)]:
        v = groups['合计'][k - 3]
        correct = v['passed'] + uncited
        assert correct <= v['total']
        print(f'K={k} 答对 {correct}，其中引用不合格 {uncited}，答错 {v["total"] - correct}')
    for a, b in [(3, 8), (4, 5)]:
        pairs = Counter((q.passed[a-3], q.passed[b-3]) for q in rows())
        lost, won = pairs[True, False], pairs[False, True]
        print(f'K={a} → {b}：保持合格 {pairs[True, True]}，转差 {lost}，'
              f'转好 {won}，均不合格 {pairs[False, False]}，共变化 {lost+won} 题')
        assert sum(pairs.values()) == 1000
        assert won - lost == groups['合计'][b-3]['passed'] - groups['合计'][a-3]['passed']
    first, last = groups['合计'][0], groups['合计'][-1]
    need = last['lost'] - last['fixed']
    assert first['passed'] - need + last['converted'] == last['passed']
    print(f'持平至少要在新增的 {last["new"]} 题中通过 {need} 题，约 {need/last["new"]:.1%}')


if __name__ == '__main__':
    main()

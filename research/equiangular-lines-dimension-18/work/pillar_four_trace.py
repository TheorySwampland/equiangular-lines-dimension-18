"""Exact count-only frame bounds for a four-vertex negative core.

Run with uv run python pillar_four_trace.py. No graph enumeration is done.
The sorted count lists are necessary count representatives, not geometric orbits.
"""

from collections import Counter, defaultdict
from itertools import combinations_with_replacement
import json
from pathlib import Path
from time import perf_counter


def main():
    started = perf_counter()
    directory = Path(__file__).resolve().parent
    by_total = defaultdict(list)
    for b in combinations_with_replacement(range(27), 3):
        if sum(b) <= 49:
            by_total[sum(b)].append((b, sum(x*x for x in b)))
    raw, quantized, restricted, final = [], [], [], []
    for a in combinations_with_replacement(range(14), 4):
        n = sum(a)
        aa = sum(x*x for x in a)
        for b, bb in by_total[55-n]:
            value = 112*aa + 56*bb + 110*n - 13*n*n
            if value > 36245:
                continue
            numerator = 8*aa + 4*bb + n*(110-n)
            residue = (15*(n+110)-numerator) % 6
            row = dict(a=a, b=b, N=n, A=aa, B=bb,
                       frame_gap=36245-value, min_9_C_squared=residue)
            raw.append(row)
            if value+28*residue <= 36245:
                quantized.append(row)
                # Independent four-single-pillar condition from parent route.
                if 2*n*n+7*aa <= 147*n:
                    restricted.append(row)
                    minimum = residue
                    if minimum == 0 and ((170+n) % 3 or numerator % 9):
                        minimum = 6
                    if value+28*minimum <= 36245:
                        final.append(dict(row, integral_min_9_C_squared=minimum))
    frame_integrality_count = len(final)
    n39_removed = sum(x['N'] == 39 for x in final)
    final = [x for x in final if x['N'] <= 38]
    n38_count = len(final)
    # The independently proved pair restrictions depend only on sorted a.
    final = [x for x in final
             if not (x['a'][3] == 13 and x['a'][2] > 10)
             and not (x['a'][2] == 12 and x['a'][1] > 6)]
    source = json.loads((directory/'spectral_general_enum.json').read_text())
    spectral = []
    for index, polynomial in enumerate(source['polynomial']):
        value = 0
        for coefficient in polynomial['coefficient']:
            value = 4*value+coefficient
        if value <= 0:
            spectral.append(dict(index=index, value_at_4=value,
                                 factor=polynomial['factor']))
    result = dict(
        assumptions=dict(one_count_max=13, two_count_max=26,
                         two_total_max=49, total_outside=55,
                         final_one_total_max=38,
                         final_pair_bounds='13 forces other <=10; two 12 force other <=6',
                         final_additional_bound_source='pillar_four_bound.md'),
        scope='Necessary sorted count lists; independent sorting is not an orbit classification',
        raw_count=len(raw), quantized_count=len(quantized),
        raw_by_N=dict(sorted(Counter(x['N'] for x in raw).items())),
        quantized_by_N=dict(sorted(Counter(x['N'] for x in quantized).items())),
        quantized_boundary=[x for x in quantized if x['N'] in (14,44)],
        raw_boundary=[x for x in raw if x['N'] in (14,44)],
        additional_single_trace_count=len(restricted),
        frame_integrality_count=frame_integrality_count,
        independent_N_39_removed=n39_removed,
        after_N_le_38_count=n38_count,
        pair_bound_removed=n38_count-len(final),
        final_count=len(final),
        final_by_N=dict(sorted(Counter(x['N'] for x in final).items())),
        final_N_14=[x for x in final if x['N']==14],
        final=final,
        spectral_F_at_4_nonpositive=spectral,
    )
    (directory/'pillar_four_trace.json').write_text(json.dumps(result, indent=2)+'\n')
    for key in ('raw_count','quantized_count','raw_by_N','quantized_by_N',
                'quantized_boundary','additional_single_trace_count',
                'frame_integrality_count', 'independent_N_39_removed',
                'after_N_le_38_count', 'pair_bound_removed',
                'final_count', 'final_by_N', 'final_N_14',
                'spectral_F_at_4_nonpositive'):
        print(key, result[key])
    print('elapsed_seconds', perf_counter()-started)


if __name__ == '__main__':
    main()

"""Size audit of the 1639 candidates in the committed a33a4a8 snapshot."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import time

from sage.all import QQ, PolynomialRing


SNAPSHOT = Path("/private/tmp/spectral_general_deletion_a33a4a8.json")


def main():
    started = time.monotonic()
    raw = SNAPSHOT.read_bytes()
    source = json.loads(raw)
    assert source["complete"] is False and source["polynomial_count"] == 1639
    assert len(source["polynomial"]) == 1639
    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    records = []
    for index, record in enumerate(source["polynomial"], 1):
        poly = ring(list(reversed(record["coefficient"])))
        assert poly.degree() == 17 and poly[17] == 2
        parent = (t + 8) ** 41 * t * poly / 2
        squarefree = parent.radical()
        forced = parent // squarefree
        assert all(value.denominator() == 1 for value in forced)
        degree = int(squarefree.degree())
        records.append({"id": index, "distinct_eigenvalue_count": degree,
                        "child_quotient_degree": degree - 1, "free_child_coefficient_count": degree - 3,
                        "eleven_multiplicity": record["zero_multiplicity"] + 1,
                        "residual_degree": len(record["residual_coefficient"]) - 1})
    output = {
        "source_commit": "a33a4a8",
        "source_git_path": "research/equiangular-lines-dimension-18/work/spectral_general_strong.partial.json",
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "source_complete": False, "candidate_count": len(records),
        "scope": "Only the 1639 stored candidates; not a complete list of possible spectra",
        "distinct_eigenvalue_histogram": dict(sorted(Counter(row["distinct_eigenvalue_count"] for row in records).items())),
        "child_quotient_degree_histogram": dict(sorted(Counter(row["child_quotient_degree"] for row in records).items())),
        "eleven_multiplicity_histogram": dict(sorted(Counter(row["eleven_multiplicity"] for row in records).items())),
        "residual_degree_histogram": dict(sorted(Counter(row["residual_degree"] for row in records).items())),
        "elapsed_seconds": time.monotonic() - started,
        "candidate": records,
    }
    Path(__file__).with_name("spectral_general_deletion_stats.json").write_text(
        json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items() if key != "candidate"}, indent=2))


if __name__ == "__main__":
    main()

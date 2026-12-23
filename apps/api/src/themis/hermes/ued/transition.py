"""Provider transition: shadow import comparison with aggregate counts only (design §14.2).

A new provider is ingested in shadow, outside the current precedence, and compared with the
provider it would replace. The result holds integers only: coverage, rejections by reason,
attribute disagreements and changes of the V18 and V20 groups. It never lists, names or
identifies an organisation (AC28-38, D28-11), and it changes no release.
"""

from __future__ import annotations

from collections import Counter
from typing import Any

from themis.hermes.ued.canonical import CanonicalRecord
from themis.hermes.ued.pipeline import (
    ATTRIBUTES,
    V18_GROUPS,
    SourceResult,
    claim_value,
    comparable,
)

COMPARISON_VERSION = "SYN-SHADOW-1"


def _admitted(result: SourceResult) -> dict[str, CanonicalRecord]:
    return {key: value for key, value in result.admitted.items() if key not in result.excluded}


def _v20(record: CanonicalRecord) -> str | None:
    return record.activity_code[0] if record.activity_code else None


def compare(current: SourceResult, shadow: SourceResult) -> dict[str, Any]:
    """Aggregate comparison of two providers; never a per-organisation output."""
    before = _admitted(current)
    after = _admitted(shadow)
    common = sorted(set(before) & set(after))
    disagreements: Counter[str] = Counter()
    v18 = v20 = 0
    for identifier in common:
        old, new = before[identifier], after[identifier]
        for attribute in ATTRIBUTES:
            left, right = claim_value(old, attribute), claim_value(new, attribute)
            if (left is None) != (right is None) or (
                left is not None and comparable(attribute, left) != comparable(attribute, right)
            ):
                disagreements[attribute] += 1
        v18 += V18_GROUPS[old.organization_class] != V18_GROUPS[new.organization_class]
        v20 += _v20(old) != _v20(new)
    return {
        "version": COMPARISON_VERSION,
        "current": current.descriptor.source_code,
        "shadow": shadow.descriptor.source_code,
        "coverage": {
            "both": len(common),
            "only_current": len(set(before) - set(after)),
            "only_shadow": len(set(after) - set(before)),
        },
        "rows_read": {"current": current.rows, "shadow": shadow.rows},
        "rejections": {
            "current": dict(sorted(current.rejections.items())),
            "shadow": dict(sorted(shadow.rejections.items())),
        },
        "disagreements": {attribute: disagreements[attribute] for attribute in ATTRIBUTES},
        "group_changes": {"v18": v18, "v20": v20},
    }

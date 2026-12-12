"""第8回 宿題：出典と取得ページを回ごとに照合する。"""

import pytest

from app.gate import check_answer


@pytest.mark.parametrize(
    "answer, retrieved, expected",
    [
        ("固定します（第2回・PDF p.52）", {(2, 52)}, True),
        ("固定します（第2回・PDF p.99）", {(2, 52)}, False),
        ("第2回・PDF p.51, p.52", {(2, 51), (2, 52)}, True),
        ("第2回・PDF p.51, p.52", {(2, 51)}, False),
        ("第2回・PDF p.51、p.52", {(2, 52)}, False),
        ("第2回 PDF p.52", {(1, 52)}, False),
        ("第2回・PDF p.52、第3回・PDF p.12", {(2, 52), (3, 12)}, True),
        ("第2回・PDF p.52、第3回・PDF p.12", {(2, 52), (2, 12)}, False),
        ("第 2 回・PDF p. 51，52, p.53", {(2, 51), (2, 52)}, False),
        ("第2回・PDF p.52", set(), False),
        ("出典なし", {(2, 52)}, False),
    ],
)
def test_cited_pages_retrieved(answer, retrieved, expected):
    checks = check_answer(answer, ["search_materials"], [], 2, retrieved)
    assert checks["cited_pages_retrieved"] is expected
    assert all(checks.values()) is expected

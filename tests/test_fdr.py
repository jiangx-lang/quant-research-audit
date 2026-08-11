import pytest

from quant_research_audit.fdr import benjamini_hochberg


def test_bh_known_rejections():
    results = benjamini_hochberg([0.01, 0.04, 0.03, 0.2], q=0.05)
    assert [item.rejected for item in results] == [True, False, False, False]


def test_bh_adjusted_values_are_input_order():
    results = benjamini_hochberg([0.04, 0.01, 0.03])
    assert [round(item.adjusted_pvalue, 3) for item in results] == [0.04, 0.03, 0.04]


def test_bh_empty_input():
    assert benjamini_hochberg([]) == []


@pytest.mark.parametrize("q", [0, 1, -0.1, 1.1])
def test_bh_rejects_invalid_q(q):
    with pytest.raises(ValueError, match="q"):
        benjamini_hochberg([0.1], q=q)


def test_bh_rejects_invalid_pvalue():
    with pytest.raises(ValueError, match="p-values"):
        benjamini_hochberg([1.01])


def test_bh_ties_are_stable():
    results = benjamini_hochberg([0.01, 0.01], q=0.05)
    assert all(item.rejected for item in results)

import pytest

from culturecarbon import Levers, Project, apply_levers, compare, compute
from culturecarbon.demo import demo_project


def test_compute_simple():
    p = Project("t").add(expo="A", key="freight_sea", quantity=1000)
    assert compute(p).kgco2e.iloc[0] == pytest.approx(16.0)


def test_unknown_factor():
    with pytest.raises(KeyError):
        compute(Project("t").add(expo="A", key="nope", quantity=1))


def test_sea_lever_reduces_and_conserves_mass():
    p = Project("t").add(expo="A", key="freight_air", quantity=1000)
    s = apply_levers(p, Levers(sea_share=0.8))
    assert sum(a.quantity for a in s.activities) == pytest.approx(1000)
    assert compute(s).kgco2e.sum() < compute(p).kgco2e.sum()


def test_reuse_only_after_first_expo():
    p = Project("t").add(expo="A", key="wood", quantity=100).add(expo="B", key="wood", quantity=100)
    s = apply_levers(p, Levers(reuse_rate=0.5))
    assert [a.quantity for a in s.activities] == [100, 50]


def test_invalid_lever():
    with pytest.raises(ValueError):
        apply_levers(Project("t"), Levers(sea_share=1.5))


def test_demo_gain_positive():
    df = compare(demo_project(), Levers(sea_share=0.9, train_share=1, reuse_rate=0.6, veg_share=0.7))
    assert df.loc["TOTAL", "gain_t"] > 0

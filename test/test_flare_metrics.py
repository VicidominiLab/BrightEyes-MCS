import pytest

from brighteyes_mcs.acquisition.flare_metrics import FlareMetrics


def test_metrics_bound_retained_samples_and_keep_total():
    metrics = FlareMetrics(enabled=True)
    for _ in range(3000):
        metrics.observe("decode", 0.001)
    result = metrics.snapshot()["decode"]
    assert result["count"] == 3000
    assert result["recent_samples"] == 2048
    assert result["total_seconds"] == pytest.approx(3)
    assert result["p99_ms"] == pytest.approx(1)


def test_metrics_disabled_has_no_samples():
    metrics = FlareMetrics(enabled=False)
    with metrics.measure("unused"):
        pass
    assert metrics.snapshot() == {}

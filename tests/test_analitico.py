import pytest

import config
from generators.rngs import plantSeeds
from metrics.utils import compute_confidence_interval
from simulator.Coordinator import Coordinator

R = 20
MAX_CLOCK = 10_000.0
CONFIDENCE_LEVEL = 0.95


def test_confronto_analitico_edge_mm1():
    # Parametri M/M/1 (pc = 0)
    lam = 1.4
    mu = config.EDGE_SERVICE_RATES[0]  # 2.0 j/s

    rho_teorico = lam / mu
    es_teorico = 1.0 / mu
    tq_teorico = (rho_teorico * es_teorico) / (1.0 - rho_teorico)
    ts_teorico = tq_teorico + es_teorico
    nq_teorico = (rho_teorico ** 2) / (1.0 - rho_teorico)
    ns_teorico = lam / (mu - lam)

    rho_list = []
    es_list = []
    tq_list = []
    ts_list = []
    nq_list = []
    ns_list = []

    plantSeeds(123456789)

    for _ in range(R):
        c = Coordinator(
            max_clock=MAX_CLOCK,
            arrival_rate=lam,
            edge_service_rates=config.EDGE_SERVICE_RATES,
            cloud_service_rate=config.CLOUD_SERVICE_RATE,
            pc=0.0,
        )
        m = c.start_simulation()

        assert m.utilization_cloud() == pytest.approx(0.0, abs=1e-9)
        assert m.response_time_edge() == pytest.approx(m.mean_response_time_edge(), rel=1e-9)

        rho_list.append(m.utilization_edge())
        es_list.append(m.service_time_edge())
        tq_list.append(m.wait_time_edge())
        ts_list.append(m.response_time_edge())
        nq_list.append(m.population_queue_edge())
        ns_list.append(m.population_edge())

    # Intervalli di confidenza al 95%
    mean_rho, hw_rho, low_rho, high_rho = compute_confidence_interval(rho_list, CONFIDENCE_LEVEL)
    mean_es, hw_es, low_es, high_es = compute_confidence_interval(es_list, CONFIDENCE_LEVEL)
    mean_tq, hw_tq, low_tq, high_tq = compute_confidence_interval(tq_list, CONFIDENCE_LEVEL)
    mean_ts, hw_ts, low_ts, high_ts = compute_confidence_interval(ts_list, CONFIDENCE_LEVEL)
    mean_nq, hw_nq, low_nq, high_nq = compute_confidence_interval(nq_list, CONFIDENCE_LEVEL)
    mean_ns, hw_ns, low_ns, high_ns = compute_confidence_interval(ns_list, CONFIDENCE_LEVEL)

    print("\n" + "=" * 84)
    print(f"CONFRONTO ANALITICO NODO EDGE (M/M/1 | lambda = {lam} j/s, mu = {mu} j/s, pc = 0)")
    print("=" * 84)
    print(f"{'Metrica':<12} | {'Simulato (media ± hw)':<23} | {'IC 95% [low, high]':<24} | {'Teorico':<10}")
    print("-" * 84)
    print(f"{'rho':<12} | {mean_rho:.6f} ± {hw_rho:.6f}     | [{low_rho:.6f}, {high_rho:.6f}]   | {rho_teorico:.6f}")
    print(f"{'E[S]  (s)':<12} | {mean_es:.6f} ± {hw_es:.6f}     | [{low_es:.6f}, {high_es:.6f}]   | {es_teorico:.6f}")
    print(f"{'E[Tq] (s)':<12} | {mean_tq:.6f} ± {hw_tq:.6f}     | [{low_tq:.6f}, {high_tq:.6f}]   | {tq_teorico:.6f}")
    print(f"{'E[Ts] (s)':<12} | {mean_ts:.6f} ± {hw_ts:.6f}     | [{low_ts:.6f}, {high_ts:.6f}]   | {ts_teorico:.6f}")
    print(f"{'E[Nq] (j)':<12} | {mean_nq:.6f} ± {hw_nq:.6f}     | [{low_nq:.6f}, {high_nq:.6f}]   | {nq_teorico:.6f}")
    print(f"{'E[Ns] (j)':<12} | {mean_ns:.6f} ± {hw_ns:.6f}     | [{low_ns:.6f}, {high_ns:.6f}]   | {ns_teorico:.6f}")
    print("=" * 84)

    assert low_rho <= rho_teorico <= high_rho
    assert low_es <= es_teorico <= high_es
    assert low_tq <= tq_teorico <= high_tq
    assert low_ts <= ts_teorico <= high_ts
    assert low_nq <= nq_teorico <= high_nq
    assert low_ns <= ns_teorico <= high_ns




def test_confronto_analitico_cloud():
    lam = 1.4
    pc = 0.4
    lam_cloud = lam * pc
    mu_cloud = config.CLOUD_SERVICE_RATE

    rho_teorico = lam_cloud / mu_cloud
    es_teorico = 1.0 / mu_cloud
    tq_teorico = (rho_teorico * es_teorico) / (1.0 - rho_teorico)
    ts_teorico = tq_teorico + es_teorico
    nq_teorico = (rho_teorico ** 2) / (1.0 - rho_teorico)
    ns_teorico = lam_cloud / (mu_cloud - lam_cloud)

    rho_list = []
    es_list = []
    tq_list = []
    ts_list = []
    nq_list = []
    ns_list = []

    plantSeeds(123456789)

    for _ in range(R):
        c = Coordinator(
            max_clock=MAX_CLOCK,
            arrival_rate=lam,
            edge_service_rates=config.EDGE_SERVICE_RATES,
            cloud_service_rate=mu_cloud,
            pc=pc,
        )
        m = c.start_simulation()

        rho_list.append(m.utilization_cloud())
        es_list.append(m.service_time_cloud())
        tq_list.append(m.waiting_time_cloud())
        ts_list.append(m.response_time_cloud())
        nq_list.append(m.population_queue_cloud())
        ns_list.append(m.population_cloud())

    mean_rho, hw_rho, low_rho, high_rho = compute_confidence_interval(rho_list, CONFIDENCE_LEVEL)
    mean_es, hw_es, low_es, high_es = compute_confidence_interval(es_list, CONFIDENCE_LEVEL)
    mean_tq, hw_tq, low_tq, high_tq = compute_confidence_interval(tq_list, CONFIDENCE_LEVEL)
    mean_ts, hw_ts, low_ts, high_ts = compute_confidence_interval(ts_list, CONFIDENCE_LEVEL)
    mean_nq, hw_nq, low_nq, high_nq = compute_confidence_interval(nq_list, CONFIDENCE_LEVEL)
    mean_ns, hw_ns, low_ns, high_ns = compute_confidence_interval(ns_list, CONFIDENCE_LEVEL)

    print("\n" + "=" * 84)
    print(f"CONFRONTO ANALITICO NODO CLOUD (lambda_2 = {lam_cloud:.2f} j/s, mu = {mu_cloud} j/s, pc = {pc})")
    print("=" * 84)
    print(f"{'Metrica':<12} | {'Simulato (media ± hw)':<23} | {'IC 95% [low, high]':<24} | {'Teorico':<10}")
    print("-" * 84)
    print(f"{'rho':<12} | {mean_rho:.6f} ± {hw_rho:.6f}     | [{low_rho:.6f}, {high_rho:.6f}]   | {rho_teorico:.6f}")
    print(f"{'E[S]  (s)':<12} | {mean_es:.6f} ± {hw_es:.6f}     | [{low_es:.6f}, {high_es:.6f}]   | {es_teorico:.6f}")
    print(f"{'E[Tq] (s)':<12} | {mean_tq:.6f} ± {hw_tq:.6f}     | [{low_tq:.6f}, {high_tq:.6f}]   | {tq_teorico:.6f}")
    print(f"{'E[Ts] (s)':<12} | {mean_ts:.6f} ± {hw_ts:.6f}     | [{low_ts:.6f}, {high_ts:.6f}]   | {ts_teorico:.6f}")
    print(f"{'E[Nq] (j)':<12} | {mean_nq:.6f} ± {hw_nq:.6f}     | [{low_nq:.6f}, {high_nq:.6f}]   | {nq_teorico:.6f}")
    print(f"{'E[Ns] (j)':<12} | {mean_ns:.6f} ± {hw_ns:.6f}     | [{low_ns:.6f}, {high_ns:.6f}]   | {ns_teorico:.6f}")
    print("=" * 84)

    assert low_rho <= rho_teorico <= high_rho
    assert low_es <= es_teorico <= high_es
    assert low_tq <= tq_teorico <= high_tq
    assert low_ts <= ts_teorico <= high_ts
    assert low_nq <= nq_teorico <= high_nq
    assert low_ns <= ns_teorico <= high_ns
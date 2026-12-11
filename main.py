import config
from Coordinator import Coordinator
from metrics.MetricsCoordinator import MetricsCoordinator


metrics_coordinator = MetricsCoordinator()

for i in range(config.NUM_RUNS):
    coordinator: Coordinator = Coordinator(max_clock=config.MAX_CLOCK,
                                           arrival_rate=config.ARRIVAL_RATE,
                                           edge_service_rates=config.EDGE_SERVICE_RATES,
                                           cloud_service_rate=config.CLOUD_SERVICE_RATE,
                                           pc=config.PC)

    run = coordinator.start_simulation()
    metrics_coordinator.save_run(run)


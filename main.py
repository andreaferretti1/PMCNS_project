import config
from simulator.Coordinator import Coordinator
from generators.rngs import plantSeeds
from metrics.MetricsCoordinator import MetricsCoordinator
from plots.validation import plot_utilizations


results: dict[tuple[float, float], MetricsCoordinator] = {}

for arrival_rate in config.ARRIVAL_RATES:
    for pc in config.PC:
        plantSeeds(123456789)
        metrics_coordinator = MetricsCoordinator()

        for i in range(config.NUM_RUNS):
            coordinator = Coordinator(config.MAX_CLOCK, arrival_rate = arrival_rate, edge_service_rates = config.EDGE_SERVICE_RATES, cloud_service_rate = config.CLOUD_SERVICE_RATE, pc = pc)
            
            run = coordinator.start_simulation()
            metrics_coordinator.save_run(run)


        results[(arrival_rate, pc)] = metrics_coordinator

MetricsCoordinator.save_to_csv(results)

if config.VALIDATION:
    plot_utilizations("results.csv", "utilization_plot.png", config.ARRIVAL_RATES[0])
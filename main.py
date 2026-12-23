import config
from simulator.Coordinator import Coordinator
from generators.rngs import plantSeeds
from metrics.MetricsCoordinator import MetricsCoordinator
from plots.validation import plot_utilizations
from plots.transient_analysis import plot_transient


def run_validation() -> None:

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

    MetricsCoordinator.save_to_csv(results, "results.csv")
    plot_utilizations("results.csv", "utilization_plot.png", config.ARRIVAL_RATES[0])


def run_transient_analysis() -> None:
    results = {}

    for arrival_rate in config.ARRIVAL_RATES:
        for pc in config.PC:
            runs = {}
            for seed in config.SEEDS:
                plantSeeds(seed)

                coordinator = Coordinator(config.MAX_CLOCK, arrival_rate = arrival_rate, edge_service_rates = config.EDGE_SERVICE_RATES, cloud_service_rate = config.CLOUD_SERVICE_RATE, pc = pc)
                            
                runs[seed] = coordinator.start_transient_analysis()
            
            results[(arrival_rate, pc)] = runs
            plot_transient(runs, arrival_rate, pc)

    MetricsCoordinator.save_to_csv(results, "transient_results.csv")


def run_infinite_horizon_simulation() -> None:
    results = {}
    max_clock = config.WARMUP + config.NUM_BATCHES * config.BATCH_SIZE

    for arrival_rate in config.ARRIVAL_RATES:
        for pc in config.PC:
            plantSeeds(123456789)

            coordinator = Coordinator(
                max_clock,
                arrival_rate=arrival_rate,
                edge_service_rates=config.EDGE_SERVICE_RATES,
                cloud_service_rate=config.CLOUD_SERVICE_RATE,
                pc=pc,
            )

            run = coordinator.start_infinite_horizon_simulation(config.NUM_BATCHES, config.BATCH_SIZE,)
            results[(arrival_rate, pc)] = run
    
    MetricsCoordinator.save_to_csv(results, "infinite_results.csv")


def autocorrelation():
    run_infinite_horizon_simulation()
    MetricsCoordinator.read_from_csv("infinite_results.csv", ["arrival_rate", "pc", "batch"])
 

def main() -> None:
    match input("Modalità:"):
        case "validation":
            run_validation()
        case "transient":
            run_transient_analysis()
        case "infinite":
            run_infinite_horizon_simulation()
        case _:
            print("Comando non valido")



if __name__ == "__main__":
    main()
import config
import config_validation
import os

from experiments.loader import load_experiment
from simulator.Coordinator import Coordinator
from generators.rngs import plantSeeds
from metrics.MetricsCoordinator import MetricsCoordinator
from metrics.table import print_infinite_tables
from plots.validation import plot_utilizations
from plots.transient_analysis import plot_transient
from plots.autocorrelation import plot_autocorrelation
from plots.infinite_horizon import plot_batch_means, plot_batch_means_overlay, plot_population



def run_validation() -> None:

    results: dict[tuple[float, float], MetricsCoordinator] = {}

    for arrival_rate in config_validation.ARRIVAL_RATES:
        for pc in config_validation.PC:
            plantSeeds(123456789)
            metrics_coordinator = MetricsCoordinator()

            for i in range(config_validation.NUM_RUNS):
                coordinator = Coordinator(config_validation.MAX_CLOCK, arrival_rate = arrival_rate, edge_service_rates = config_validation.EDGE_SERVICE_RATES, cloud_service_rate = config_validation.CLOUD_SERVICE_RATE, pc = pc)
            
                run = coordinator.start_simulation()
                metrics_coordinator.save_run(run)


            results[(arrival_rate, pc)] = metrics_coordinator

    MetricsCoordinator.save_to_csv(results, "results.csv")
    plot_utilizations("results.csv", "utilization_plot.png", config_validation.ARRIVAL_RATES[0])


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
            plot_transient(runs, arrival_rate, pc, config.DIR_TRANSIENT)

    MetricsCoordinator.save_to_csv(results, config.TRANSIENT_CSV)


def run_infinite_horizon_simulation() -> None:
    setup_infinite_horizon(config.INFINITE_CSV)
    data = MetricsCoordinator.read_from_csv(config.INFINITE_CSV, ["arrival_rate", "pc", "batch"])
    for (lam, pc), metrics in data.items():
        for name, batches in metrics.items():
            plot_batch_means(batches, f"batch_{lam}_{pc}_{name}.png", name, config.DIR_INFINITE,batch_size=config.BATCH_SIZE)


def autocorrelation():
    setup_infinite_horizon(config.AUTOCORRELATION_CSV)
    results = MetricsCoordinator.read_from_csv(config.AUTOCORRELATION_CSV, ["arrival_rate", "pc", "batch"])

    for (lam, pc), metrics in results.items():
        for name, batches in metrics.items():
            plot_autocorrelation(batches, 10, f"acf_{lam}_{pc}_{name}.png", config.BATCH_SIZE, name, config.DIR_AUTOCORRELATION)


def setup_infinite_horizon(filename: str):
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

    MetricsCoordinator.save_to_csv(results, filename)



def plot_infinite_overlay() -> None:
    data = MetricsCoordinator.read_from_csv(config.INFINITE_CSV, ["arrival_rate", "pc", "batch"])
    data = {key: value for key, value in data.items() if key not in config.ESCLUSI}
    scenario = os.path.basename(os.path.normpath(config.DIR_INFINITE)).upper()

    for name in next(iter(data.values())):
        plot_batch_means_overlay(data, name, f"confronto_{name}.png", config.DIR_INFINITE,
                                 scenario, batch_size=config.BATCH_SIZE)



def run_population_edge() -> None:
    results = {}
    max_clock = config.WARMUP + config.NUM_BATCHES * config.BATCH_SIZE

    for arrival_rate in config.ARRIVAL_RATES:
        for pc in config.PC:
            if (arrival_rate, pc) in config.ESCLUSI:
                continue

            plantSeeds(123456789)

            coordinator = Coordinator(max_clock, arrival_rate=arrival_rate, edge_service_rates=config.EDGE_SERVICE_RATES, cloud_service_rate=config.CLOUD_SERVICE_RATE, pc=pc)

            run = coordinator.start_infinite_horizon_simulation(
                config.NUM_BATCHES,
                config.BATCH_SIZE,
            )
            #results[(arrival_rate, pc)] = run.batch_population_edge
            results[(arrival_rate, pc)] = run 

    #MetricsCoordinator.save_to_csv(results, config.INFINITE_CSV) 
    MetricsCoordinator.save_soglie_to_csv(results, config.INFINITE_CSV) 
    data = MetricsCoordinator.read_from_csv(config.INFINITE_CSV, ["arrival_rate", "pc", "batch"])
    plot_population(data, metric_name="population_edge", figure_output="population_edge_grid.png", output_dir=config.DIR_INFINITE, ylabel="Popolazione media nodo Edge E[N_E]")



def main() -> None:

    linea = input("Modalità:").split()

    comando, *experiment = linea

    if experiment:
        load_experiment(experiment[0])

    match comando:
        case "validation":
            run_validation()
        case "transient":
            run_transient_analysis()
        case "infinite":
            run_infinite_horizon_simulation()
        case "autocorrelation":
            autocorrelation()
        case "results":
            plot_infinite_overlay()
        case "table":
            print_infinite_tables(config.INFINITE_CSV)
        case "soglie":
            run_population_edge()
        case _:
            print("Comando non valido")



if __name__ == "__main__":
    main()
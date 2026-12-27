import importlib
import config


def load_experiment(name: str) -> None:
    module = importlib.import_module(f"experiments.{name}")
    for key, value in vars(module).items():
        if key.isupper():                              
            if not hasattr(config, key):
                raise AttributeError(f"'{key}' non esiste in config.py")
            setattr(config, key, value)
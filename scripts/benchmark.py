"""Run the isolated offline benchmark."""

from insurance_poc.benchmark import benchmark
from insurance_poc.config import Settings

if __name__ == "__main__":
    raise SystemExit(benchmark(Settings()))


import argparse
import logging
import time
from pathlib import Path

from agent.file_monitor import start_monitoring, stop_monitoring
from agent.system_monitor import get_system_metrics


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MONITOR_DIR = PROJECT_ROOT / "lab_files"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def run_agent(directory: Path, metrics_interval: int = 10):
    """Start endpoint monitoring and periodically collect system metrics."""

    directory = directory.resolve()
    directory.mkdir(parents=True, exist_ok=True)

    logger.info("Starting endpoint monitoring agent...")
    logger.info("Monitoring directory: %s", directory)

    observer = start_monitoring(str(directory))

    try:
        while True:
            metrics = get_system_metrics()

            if metrics:
                logger.info(
                    "System metrics | CPU: %.1f%% | RAM: %.1f%% | "
                    "Disk: %.1f%% | Processes: %s",
                    metrics["cpu_percent"],
                    metrics["memory_percent"],
                    metrics["disk_percent"],
                    metrics["process_count"]
                )

            time.sleep(metrics_interval)

    except KeyboardInterrupt:
        logger.info("Shutdown requested by user.")

    finally:
        stop_monitoring(observer)
        logger.info("Endpoint monitoring agent stopped.")


def main():
    parser = argparse.ArgumentParser(
        description="Behavior-Based AI Ransomware Detection - Endpoint Agent"
    )

    parser.add_argument(
        "--directory",
        type=Path,
        default=DEFAULT_MONITOR_DIR,
        help="Directory to monitor (default: project lab_files directory)"
    )

    parser.add_argument(
        "--interval",
        type=int,
        default=10,
        help="System metrics collection interval in seconds"
    )

    args = parser.parse_args()

    if args.interval < 1:
        parser.error("--interval must be at least 1 second")

    run_agent(args.directory, args.interval)


if __name__ == "__main__":
    main()

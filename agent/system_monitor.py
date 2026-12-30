
import logging
import socket
from datetime import datetime, timezone
from pathlib import Path

import psutil

logger = logging.getLogger(__name__)


def get_system_metrics():
    """
    Collect basic endpoint system metrics.
    """

    try:
        # CPU usage
        cpu_usage = psutil.cpu_percent(interval=1)

        # Memory usage
        memory = psutil.virtual_memory()

        # Disk usage on the Windows system drive
        system_drive = Path.home().anchor
        disk = psutil.disk_usage(system_drive)

        # Running process count
        process_count = len(psutil.pids())

        metrics = {
            "host": socket.gethostname(),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "cpu_percent": cpu_usage,
            "memory_percent": memory.percent,
            "memory_used_mb": round(memory.used / (1024 * 1024), 2),
            "memory_total_mb": round(memory.total / (1024 * 1024), 2),
            "disk_percent": disk.percent,
            "disk_used_gb": round(disk.used / (1024 ** 3), 2),
            "disk_total_gb": round(disk.total / (1024 ** 3), 2),
            "process_count": process_count
        }

        return metrics

    except (psutil.Error, OSError) as error:
        logger.error("Unable to collect system metrics: %s", error)
        return None


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    result = get_system_metrics()

    if result:
        print("\nSYSTEM METRICS")
        for key, value in result.items():
            print(f"{key}: {value}")

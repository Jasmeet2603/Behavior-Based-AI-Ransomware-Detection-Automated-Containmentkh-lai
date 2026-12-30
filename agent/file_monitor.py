
import logging
import time
from pathlib import Path

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from agent.event_sender import create_event, send_event

logger = logging.getLogger(__name__)


class RansomwareFileHandler(FileSystemEventHandler):
    """Detect file-system activity inside the monitored directory."""

    def on_created(self, event):
        if event.is_directory:
            return

        self._process_event("file_created", event.src_path)

    def on_modified(self, event):
        if event.is_directory:
            return

        self._process_event("file_modified", event.src_path)

    def on_deleted(self, event):
        if event.is_directory:
            return

        self._process_event("file_deleted", event.src_path)

    def on_moved(self, event):
        if event.is_directory:
            return

        self._process_event(
            "file_renamed",
            event.src_path,
            destination_path=event.dest_path
        )

    def _process_event(
        self,
        event_type: str,
        file_path: str,
        destination_path: str | None = None
    ):
        """Create and send a file activity event."""

        event = create_event(
            event_type=event_type,
            file_path=file_path,
            destination_path=destination_path
        )

        logger.info(
            "Detected %s: %s",
            event_type,
            file_path
        )

        send_event(event)


def start_monitoring(directory: str):
    """Start monitoring a directory recursively."""

    monitor_path = Path(directory).resolve()

    if not monitor_path.exists():
        raise FileNotFoundError(
            f"Monitoring directory does not exist: {monitor_path}"
        )

    if not monitor_path.is_dir():
        raise NotADirectoryError(
            f"Monitoring path is not a directory: {monitor_path}"
        )

    event_handler = RansomwareFileHandler()

    observer = Observer()

    observer.schedule(
        event_handler,
        str(monitor_path),
        recursive=True
    )

    observer.start()

    logger.info("Monitoring started: %s", monitor_path)

    return observer


def stop_monitoring(observer):
    """Stop the file-system observer safely."""

    observer.stop()
    observer.join(timeout=5)

    logger.info("File monitoring stopped.")


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

    test_directory = Path("lab_files")
    test_directory.mkdir(exist_ok=True)

    observer = start_monitoring(str(test_directory))

    try:
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        stop_monitoring(observer)

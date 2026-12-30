
import logging
from pathlib import Path
import time

# All simulator activity is restricted to this directory.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
LAB_DIR = (PROJECT_ROOT / "lab_files").resolve()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def prepare_lab():
    """Create the dedicated lab directory."""

    LAB_DIR.mkdir(parents=True, exist_ok=True)
    logger.info("Lab directory: %s", LAB_DIR)


def create_sample_files():
    """Create harmless sample text files."""

    logger.info("Creating sample files...")

    for i in range(1, 6):
        file_path = LAB_DIR / f"sample_{i}.txt"
        file_path.write_text(
            f"This is a harmless ransomware detection test file {i}.\n",
            encoding="utf-8"
        )
        time.sleep(0.3)

    logger.info("Sample files created.")


def modify_sample_files():
    """Modify only the simulator's sample files."""

    logger.info("Modifying sample files...")

    for i in range(1, 6):
        file_path = LAB_DIR / f"sample_{i}.txt"

        if file_path.is_file():
            with file_path.open("a", encoding="utf-8") as file:
                file.write("Safe test modification.\n")

            time.sleep(0.3)

    logger.info("Sample files modified.")


def rename_sample_files():
    """Rename selected simulator-created files."""

    logger.info("Renaming sample files...")

    for i in range(1, 4):
        source = LAB_DIR / f"sample_{i}.txt"
        destination = LAB_DIR / f"sample_{i}.test"

        if source.is_file() and not destination.exists():
            source.rename(destination)

        time.sleep(0.3)

    logger.info("Sample files renamed.")


def delete_sample_files():
    """Delete only files explicitly created by this simulator."""

    logger.info("Deleting simulator-created files...")

    for i in range(1, 6):
        for extension in (".txt", ".test"):
            file_path = LAB_DIR / f"sample_{i}{extension}"

            if file_path.is_file():
                file_path.unlink()

            time.sleep(0.2)

    logger.info("Simulator-created files deleted.")


def run_simulation():
    """Run the harmless file activity simulation."""

    prepare_lab()

    create_sample_files()
    time.sleep(1)

    modify_sample_files()
    time.sleep(1)

    rename_sample_files()
    time.sleep(1)

    delete_sample_files()

    logger.info("Safe simulation completed.")


if __name__ == "__main__":
    run_simulation()

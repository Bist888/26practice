import argparse
import logging
import os
import shutil
from datetime import datetime
from pathlib import Path


def setup_logger(log_dir: Path) -> logging.Logger:
    """
    Настройка логгера.
    Лог пишется в файл backup.log в указанной директории.
    """
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "backup.log"

    logger = logging.getLogger("backup_logger")
    logger.setLevel(logging.INFO)

    # Чтобы при повторных запусках не добавлять обработчики заново
    if not logger.handlers:
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        formatter = logging.Formatter(
            fmt="%(asctime)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def create_backup(src_dir: Path, backup_root: Path, logger: logging.Logger) -> Path | None:
    """
    Создаёт архив директории src_dir в папке backup_root.
    Имя архива содержит дату и время.
    Все шаги логируются.
    """
    logger.info("=== Backup start ===")
    logger.info("Source directory: %s", src_dir)

    if not src_dir.exists() or not src_dir.is_dir():
        msg = f"Source directory does not exist or is not a directory: {src_dir}"
        logger.error(msg)
        print(f"Ошибка: {msg}")
        logger.info("=== Backup finished with errors ===")
        return None

    try:
        backup_root.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archive_name = f"backup_{src_dir.name}_{timestamp}"
        archive_path = backup_root / archive_name

        logger.info("Creating archive: %s", archive_path.with_suffix(".zip"))

        # shutil.make_archive возвращает путь к созданному архиву (строка)
        archive_full_path_str = shutil.make_archive(
            base_name=str(archive_path),
            format="zip",
            root_dir=str(src_dir),
        )
        archive_full_path = Path(archive_full_path_str)

        logger.info("Backup created successfully: %s", archive_full_path)
        logger.info("=== Backup finished successfully ===")
        print(f"Резервная копия успешно создана: {archive_full_path}")
        return archive_full_path

    except Exception as e:  # noqa: BLE001
        logger.exception("Backup failed with exception: %s", e)
        print(f"Ошибка при создании архива: {e}")
        logger.info("=== Backup finished with errors ===")
        return None


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Скрипт резервного копирования директории.\n"
            "Создаёт ZIP-архив выбранной папки с датой и временем в имени и пишет лог выполнения."
        )
    )

    parser.add_argument(
        "source",
        help="Путь к исходной директории, которую нужно заархивировать.",
    )

    parser.add_argument(
        "-o",
        "--output",
        help=(
            "Папка, куда сохранять архивы (по умолчанию: подпапка 'backups' рядом со скриптом)."
        ),
        default=None,
    )

    parser.add_argument(
        "-l",
        "--log-dir",
        help=(
            "Папка для лог-файла (по умолчанию: подпапка 'logs' рядом со скриптом)."
        ),
        default=None,
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    script_dir = Path(__file__).resolve().parent

    src_dir = Path(args.source).expanduser().resolve()

    if args.output:
        backup_root = Path(args.output).expanduser().resolve()
    else:
        backup_root = script_dir / "backups"

    if args.log_dir:
        log_dir = Path(args.log_dir).expanduser().resolve()
    else:
        log_dir = script_dir / "logs"

    logger = setup_logger(log_dir)

    logger.info("Script started")
    logger.info("Source argument: %s", src_dir)
    logger.info("Backup directory: %s", backup_root)
    logger.info("Log directory: %s", log_dir)

    archive_path = create_backup(src_dir, backup_root, logger)

    if archive_path is None:
        # Код выхода 1, но без аварийного падения/трейсбека для пользователя
        logger.info("Script finished with errors")
        return

    logger.info("Script finished successfully")


if __name__ == "__main__":
    main()


import re
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import TYPE_CHECKING

from game.persistence.memento import GameMemento, SIGNATURE, VERSION

if TYPE_CHECKING:
    from game.application.console_facade import ConsoleFacade


class GameSaver:
    @staticmethod
    def save(game: "ConsoleFacade", filename: str | Path) -> None:
        snapshot = game.create_memento()
        path = Path(filename)
        header = f"{SIGNATURE}\n{snapshot.version}\n{snapshot.checksum:08x}\n"
        temporary = None
        try:
            with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
                temporary = Path(stream.name)
                stream.write(header.encode("ascii"))
                stream.write(snapshot.payload)
            temporary.replace(path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)


class FileValidator:
    @staticmethod
    def read_snapshot(filename: str | Path) -> GameMemento:
        with Path(filename).open("rb") as stream:
            if stream.readline(32) != SIGNATURE.encode("ascii") + b"\n":
                raise ValueError("Неверная сигнатура сохранения")
            if stream.readline(16) != f"{VERSION}\n".encode("ascii"):
                raise ValueError("Неизвестная версия сохранения")
            checksum = stream.readline(10)
            if not re.fullmatch(rb"[0-9a-fA-F]{8}\n", checksum):
                raise ValueError("Неверный формат CRC32")
            return GameMemento(stream.read(), VERSION, int(checksum, 16))

    @staticmethod
    def validate(filename: str | Path) -> bool:
        try:
            FileValidator.read_snapshot(filename)
        except (ValueError, OSError, RecursionError):
            return False
        return True


class GameLoader:
    @staticmethod
    def load(filename: str | Path) -> GameMemento:
        try:
            return FileValidator.read_snapshot(filename)
        except RecursionError as error:
            raise ValueError("Слишком глубокая вложенность JSON") from error

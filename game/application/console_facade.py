from game.application.game_facade import GameFacade
from game.application.game_mediator import GameMediator
from game.application.handlers import BaseHandler, LoggingHandler, QueryHandler, SaveLoadHandler, UnitHandler
from game.logging.logging_proxy import LoggingProxy
from game.logging.session import record, recording
from game.persistence.memento import GameMemento
from game.persistence.storage import GameLoader, GameSaver
from game.persistence.world import capture, restore_world
from game.units.unit_kind import UnitKind


class ConsoleFacade(GameFacade):
    def __init__(self, mediator: GameMediator, logger: LoggingProxy | None = None) -> None:
        self._game = mediator
        self._logger = logger if logger is not None else LoggingProxy()
        self._handler = SaveLoadHandler(LoggingHandler(UnitHandler(BaseHandler(QueryHandler()))))

    def create_memento(self) -> GameMemento:
        return capture(self._game)

    def restore(self, snapshot: GameMemento) -> None:
        self._game = restore_world(snapshot)

    def save_game(self, filename: str) -> str:
        try:
            GameSaver.save(self, filename)
        except (ValueError, OSError) as error:
            record("SAVE", f"{filename}: {error}", "ERROR")
            raise
        result = f"Игра сохранена: {filename}"
        record("SAVE", result)
        return result

    def load_game(self, filename: str) -> str:
        try:
            self.restore(GameLoader.load(filename))
        except (ValueError, OSError) as error:
            record("LOAD", f"{filename}: {error}", "ERROR")
            raise
        result = f"Игра загружена: {filename}"
        record("LOAD", result)
        return result

    def process_input(self, line: str) -> str:
        with recording(self._logger) as journal:
            record("USER", line)
            try:
                result = self._handler.handle(line).execute(self)
            except (ValueError, KeyError, IndexError, OverflowError, OSError) as error:
                result = f"Ошибка: {error}"
                record("USER", result, "WARNING")
        return f"{result}\n{journal.error}" if journal.error else result

    def set_logger(self, name: str, path: str | None = None) -> str:
        self._logger.set_logger_from_string(name, path)
        return f"Журнал: {name}"

    def set_format(self, name: str) -> str:
        self._logger.set_formatter_from_string(name)
        return f"Формат: {name}"

    def create_unit(self, kind: UnitKind, x: int, y: int) -> str:
        unit = self._game.create_unit(kind, x, y)
        return f"Создан {unit.get_type()} на {unit.position}, ID {unit.unit_id}"

    def move_unit(self, unit_id: str, x: int, y: int) -> str:
        self._game.move_unit(unit_id, x, y)
        return f"Юнит перемещён на ({x}, {y})"

    def attack(self, unit_id: str, target_id: str) -> str:
        return f"Нанесён урон: {self._game.attack(unit_id, target_id)}"

    def collect_resource(self, unit_id: str) -> str:
        return f"Собрано ресурсов: {self._game.collect_resource(unit_id)}"

    def interact(self, unit_id: str) -> str:
        return f"Величина эффекта: {self._game.interact(unit_id)}"

    def heal(self, unit_id: str) -> str:
        return f"Восстановлено HP: {self._game.heal(unit_id)}"

    def build_building(self, kind: str, x: int, y: int) -> str:
        building = self._game.build_building(kind, x, y)
        return f"Построена казарма на ({x}, {y}), ID {building.building_id}"

    def research(self, technology: str) -> str:
        self._game.research(technology)
        return f"Завершено исследование {technology}"

    def distribute_resources(self, amount: int, building_id: str) -> str:
        self._game.distribute_resources(amount, building_id)
        return f"Казарме выделено ресурсов: {amount}"

    def produce_unit(self, kind: UnitKind, building_id: str, x: int, y: int) -> str:
        unit = self._game.produce_unit(kind, building_id, x, y)
        return f"Произведён {unit.get_type()} на {unit.position}, ID {unit.unit_id}"

    def get_stats(self, section: str = "all") -> str:
        if section not in ("all", "units", "buildings", "resources", "research"):
            raise ValueError("Неизвестный раздел статистики")
        base = self._game.base
        lines = []
        if section == "all":
            lines.append(f"База: HP {base.health.value}, защита {base.defense_level}, войска {base.size()}/{base.max_units}")
        if section in ("all", "units"):
            lines.append("Юниты:")
            lines.extend(f"{unit.unit_id} — {unit}, скорость {unit.speed}, дальность {unit.attack_range}" for unit in base.field)
        if section in ("all", "buildings"):
            lines.append("Здания:")
            for b in base.buildings():
                lines.append(f"{b.building_id} — {b.kind} ({b.x}, {b.y}), резерв {base.reserved(b.building_id)}")
        if section in ("all", "resources"):
            lines.append(f"Казна: {base.resources}, свободно: {base.available}")
        if section in ("all", "research"):
            lines.append("Исследования: " + (", ".join(base.technologies) or "нет"))
        return "\n".join(lines)

    def help(self) -> str:
        forms = [*SaveLoadHandler.usage.values(), *LoggingHandler.usage.values(), *UnitHandler.usage.values(), *BaseHandler.usage.values(), *QueryHandler.usage.values()]
        kinds = ", ".join(kind.value for kind in UnitKind)
        return "\n".join([*forms, f"Виды юнитов: {kinds}"])

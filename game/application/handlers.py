from game.application import commands
from game.application.command import Command
from game.application.handler import Handler
from game.units.unit_kind import UnitKind


def coordinates(token: str) -> tuple[int, int]:
    try:
        x, y = token.split(",")
        return int(x), int(y)
    except ValueError:
        raise ValueError("Координаты задаются двумя целыми числами: x,y") from None


def unit_kind(token: str) -> UnitKind:
    try:
        return UnitKind(token)
    except ValueError:
        raise ValueError(f"Неизвестный вид юнита: {token}") from None


class UnitHandler(Handler):
    usage = {
        "create": "create <вид> at <x,y>",
        "move": "move <id> to <x,y>",
        "attack": "attack <id> target <id>",
        "collect": "collect <id>",
        "heal": "heal <id>",
        "interact": "interact <id>",
    }

    def parse(self, words: list[str]) -> Command:
        match words:
            case ["create", kind, "at", pos]:
                return commands.CreateUnitCommand(unit_kind(kind), *coordinates(pos))
            case ["move", uid, "to", pos]:
                return commands.MoveUnitCommand(uid, *coordinates(pos))
            case ["attack", uid, "target", target]:
                return commands.AttackCommand(uid, target)
            case ["collect", uid]:
                return commands.CollectResourceCommand(uid)
            case ["interact", uid]:
                return commands.InteractCommand(uid)
            case ["heal", uid]:
                return commands.HealCommand(uid)
        raise ValueError(f"Формат: {self.usage[words[0]]}")


class BaseHandler(Handler):
    usage = {
        "build": "build barracks at <x,y>",
        "research": "research attack_upgrade",
        "distribute": "distribute <количество> to <id казармы>",
        "produce": "produce <вид> in <id казармы> at <x,y>",
    }

    def parse(self, words: list[str]) -> Command:
        match words:
            case ["build", kind, "at", pos]:
                return commands.BuildBuildingCommand(kind, *coordinates(pos))
            case ["research", technology]:
                return commands.ResearchCommand(technology)
            case ["distribute", amount, "to", bid]:
                try:
                    value = int(amount)
                except ValueError:
                    raise ValueError("Количество ресурсов должно быть целым") from None
                return commands.DistributeResourcesCommand(value, bid)
            case ["produce", kind, "in", bid, "at", pos]:
                return commands.ProduceUnitCommand(unit_kind(kind), bid, *coordinates(pos))
        raise ValueError(f"Формат: {self.usage[words[0]]}")


class QueryHandler(Handler):
    usage = {"stats": "stats [units|buildings|resources|research]", "help": "help"}

    def parse(self, words: list[str]) -> Command:
        match words:
            case ["help"]:
                return commands.HelpCommand()
            case ["stats"]:
                return commands.StatsCommand()
            case ["stats", section] if section in ("units", "buildings", "resources", "research"):
                return commands.StatsCommand(section)
        raise ValueError(f"Формат: {self.usage[words[0]]}")


class LoggingHandler(Handler):
    usage = {
        "set_logger": "set_logger console|null|file <путь>",
        "set_format": "set_format text|json|csv",
    }

    def parse(self, words: list[str]) -> Command:
        match words:
            case ["set_logger", name]:
                return commands.SetLoggerCommand(name)
            case ["set_logger", "file", *path] if path:
                return commands.SetLoggerCommand("file", " ".join(path))
            case ["set_format", name]:
                return commands.SetFormatCommand(name)
        raise ValueError(f"Формат: {self.usage[words[0]]}")


class SaveLoadHandler(Handler):
    usage = {"save": "save <файл>", "load": "load <файл>"}

    def parse(self, words: list[str]) -> Command:
        match words:
            case ["save", filename]:
                return commands.SaveCommand(filename)
            case ["load", filename]:
                return commands.LoadCommand(filename)
        raise ValueError(f"Формат: {self.usage[words[0]]}")

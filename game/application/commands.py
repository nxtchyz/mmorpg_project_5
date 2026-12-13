from dataclasses import dataclass

from game.application.command import Command
from game.application.game_facade import GameFacade
from game.units.unit_kind import UnitKind


@dataclass(frozen=True)
class CreateUnitCommand(Command):
    kind: UnitKind
    x: int
    y: int

    def execute(self, receiver: GameFacade) -> str:
        return receiver.create_unit(self.kind, self.x, self.y)


@dataclass(frozen=True)
class MoveUnitCommand(Command):
    unit_id: str
    x: int
    y: int

    def execute(self, receiver: GameFacade) -> str:
        return receiver.move_unit(self.unit_id, self.x, self.y)


@dataclass(frozen=True)
class AttackCommand(Command):
    unit_id: str
    target_id: str

    def execute(self, receiver: GameFacade) -> str:
        return receiver.attack(self.unit_id, self.target_id)


@dataclass(frozen=True)
class CollectResourceCommand(Command):
    unit_id: str

    def execute(self, receiver: GameFacade) -> str:
        return receiver.collect_resource(self.unit_id)


@dataclass(frozen=True)
class HealCommand(Command):
    unit_id: str

    def execute(self, receiver: GameFacade) -> str:
        return receiver.heal(self.unit_id)


@dataclass(frozen=True)
class BuildBuildingCommand(Command):
    kind: str
    x: int
    y: int

    def execute(self, receiver: GameFacade) -> str:
        return receiver.build_building(self.kind, self.x, self.y)


@dataclass(frozen=True)
class ResearchCommand(Command):
    technology: str

    def execute(self, receiver: GameFacade) -> str:
        return receiver.research(self.technology)


@dataclass(frozen=True)
class DistributeResourcesCommand(Command):
    amount: int
    building_id: str

    def execute(self, receiver: GameFacade) -> str:
        return receiver.distribute_resources(self.amount, self.building_id)


@dataclass(frozen=True)
class ProduceUnitCommand(Command):
    kind: UnitKind
    building_id: str
    x: int
    y: int

    def execute(self, receiver: GameFacade) -> str:
        return receiver.produce_unit(self.kind, self.building_id, self.x, self.y)


@dataclass(frozen=True)
class StatsCommand(Command):
    section: str = "all"

    def execute(self, receiver: GameFacade) -> str:
        return receiver.get_stats(self.section)


@dataclass(frozen=True)
class InteractCommand(Command):
    unit_id: str

    def execute(self, receiver: GameFacade) -> str:
        return receiver.interact(self.unit_id)


@dataclass(frozen=True)
class HelpCommand(Command):
    def execute(self, receiver: GameFacade) -> str:
        return receiver.help()


@dataclass(frozen=True)
class SetLoggerCommand(Command):
    name: str
    path: str | None = None

    def execute(self, receiver: GameFacade) -> str:
        return receiver.set_logger(self.name, self.path)


@dataclass(frozen=True)
class SetFormatCommand(Command):
    name: str

    def execute(self, receiver: GameFacade) -> str:
        return receiver.set_format(self.name)


@dataclass(frozen=True)
class SaveCommand(Command):
    filename: str

    def execute(self, receiver: GameFacade) -> str:
        return receiver.save_game(self.filename)


@dataclass(frozen=True)
class LoadCommand(Command):
    filename: str

    def execute(self, receiver: GameFacade) -> str:
        return receiver.load_game(self.filename)

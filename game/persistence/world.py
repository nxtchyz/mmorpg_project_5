from dataclasses import asdict

from game.application.game_mediator import GameMediator
from game.attributes.armor import Armor
from game.attributes.attack import Attack
from game.attributes.health import Health
from game.base.base import Base
from game.base.building import Building
from game.field.game_field import GameField
from game.objects.altar import Altar
from game.objects.energy_source import EnergySource
from game.objects.trap import Trap
from game.objects.treasure_chest import TreasureChest
from game.persistence.memento import GameMemento
from game.terrain.forest import Forest
from game.terrain.plain import Plain
from game.terrain.swamp import Swamp
from game.units.unit_kind import UnitKind


TERRAINS = {cls.__name__: cls for cls in (Plain, Forest, Swamp)}
OBJECTS = {cls.__name__: cls for cls in (Altar, EnergySource, Trap, TreasureChest)}
UNIT_KINDS = {kind.value.replace("_", ""): kind for kind in UnitKind}


def capture(game: GameMediator) -> GameMemento:
    base = game.base
    field = base.field
    terrain = field.terrain_map
    if field._bases != [base]:
        raise ValueError("Формат версии 1 рассчитан на одну базу")
    units = []
    for unit in field:
        kind = UNIT_KINDS[type(unit).__name__.lower()]
        units.append(dict(kind=kind.value, id=unit.unit_id, x=unit.x, y=unit.y,
                          hp=unit.health.value, max_hp=unit.health.max_value,
                          armor=unit._armor.value, attack=unit._attack.value,
                          speed=unit._speed, attack_range=unit.attack_range,
                          armor_bonus=unit._armor_bonus, attack_bonus=unit._attack_bonus,
                          speed_bonus=unit._speed_bonus))
    objects = []
    for (x, y), obj in terrain._objects.items():
        data = dict(kind=type(obj).__name__, x=x, y=y)
        if isinstance(obj, TreasureChest):
            data["resources"] = obj._resources
        if isinstance(obj, Trap):
            data["armed"] = obj._armed
        objects.append(data)
    return GameMemento.from_state({
        "units": units,
        "base": dict(position=next(iter(terrain._base_sites), None),
                     hp=base.health.value, max_hp=base.health.max_value,
                     defense=base.defense_level, resources=base.resources,
                     max_units=base.max_units, members=sorted(base._units),
                     buildings=[asdict(b) for b in terrain.buildings()],
                     reserves=dict(base._reserves)),
        "map": dict(width=field.width, height=field.height, max_units=field.max_units,
                    terrain=[[type(cell).__name__ for cell in row] for row in terrain._cells]),
        "neutral_objects": objects,
        "progress": dict(research=list(base.technologies), production_queue=[]),
    })


def number(data: dict, key: str, minimum: int = 0) -> int:
    value = data[key]
    if type(value) is not int or value < minimum:
        raise ValueError(f"Недопустимое значение {key}")
    return value


def identifier(value: object) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError("Пустой или неверный ID")
    return value


def health(data: dict) -> Health:
    return Health(number(data, "hp"), number(data, "max_hp", 1))


def rebuild(state: dict) -> GameMediator:
    data = state["map"]
    width, height = number(data, "width", 1), number(data, "height", 1)
    rows = data["terrain"]
    if not isinstance(rows, list) or len(rows) != height:
        raise ValueError("Неверная высота карты")
    if any(not isinstance(row, list) or len(row) != width for row in rows):
        raise ValueError("Неверная ширина карты")
    field = GameField(width, height, number(data, "max_units", 1))
    terrain = field.terrain_map
    terrain._cells = [[TERRAINS[name]() for name in row] for row in rows]

    data = state["base"]
    pos = data["position"]
    if pos is not None and (not isinstance(pos, list) or len(pos) != 2 or
                            any(type(v) is not int for v in pos)):
        raise ValueError("Неверные координаты базы")
    base = Base(field, number(data, "max_units", 1), defense_level=number(data, "defense"),
                resources=number(data, "resources"), position=pos)
    base._health = health(data)
    game = GameMediator(base)
    for entry in state["neutral_objects"]:
        obj = OBJECTS[entry["kind"]]()
        if isinstance(obj, TreasureChest):
            obj._resources = number(entry, "resources")
        if isinstance(obj, Trap):
            if type(entry["armed"]) is not bool:
                raise ValueError("Неверное состояние ловушки")
            obj._armed = entry["armed"]
        terrain.place_neutral_object(number(entry, "x"), number(entry, "y"), obj)

    ids = set()
    if not isinstance(data["buildings"], list) or not isinstance(data["reserves"], dict):
        raise ValueError("Неверная структура зданий или резервов")
    for entry in data["buildings"]:
        bid = identifier(entry["building_id"])
        if bid in ids or entry["kind"] != "barracks":
            raise ValueError("Неверная запись здания")
        field.place_building(Building("barracks", number(entry, "x"), number(entry, "y"), bid))
        ids.add(bid)
    for bid in data["reserves"]:
        if bid not in ids:
            raise ValueError("Резерв ссылается на отсутствующее здание")
        base._reserves[bid] = number(data["reserves"], bid)
    if base.available < 0:
        raise ValueError("Резервы превышают казну")
    members = data["members"]
    if not isinstance(members, list):
        raise ValueError("Ожидался список бойцов базы")
    owned = {identifier(uid) for uid in members}
    if len(owned) != len(members) or len(owned) > base.max_units:
        raise ValueError("Неверный состав базы")
    for entry in state["units"]:
        uid = identifier(entry["id"])
        if uid in ids:
            raise ValueError("Повторный ID")
        ids.add(uid)
        kind = UnitKind(entry["kind"])
        unit = game._factory(kind).create_unit(kind, number(entry, "x"), number(entry, "y"))
        unit._unit_id = uid
        field.add_unit(unit)
        unit._health = health(entry)
        unit._health._on_damage = unit._on_damage
        unit._attack = Attack(number(entry, "attack"))
        unit._armor = Armor(number(entry, "armor"))
        unit._speed = number(entry, "speed", 1)
        unit._attack_range = number(entry, "attack_range", 1)
        unit.empower(armor=number(entry, "armor_bonus"), attack=number(entry, "attack_bonus"),
                     speed=number(entry, "speed_bonus"))
        if uid in owned:
            if not unit.is_alive():
                raise ValueError("Погибший юнит в составе базы")
            base._units[uid] = unit
            unit.set_owner(base)
            unit.subscribe(base)
    if owned != base._units.keys():
        raise ValueError("Отсутствует юнит базы")
    progress = state["progress"]
    if progress["production_queue"] != [] or progress["research"] not in ([], ["attack_upgrade"]):
        raise ValueError("Недопустимый прогресс")
    base._research = set(progress["research"])
    return game


def restore_world(snapshot: GameMemento) -> GameMediator:
    try:
        return rebuild(snapshot.to_state())
    except (TypeError, KeyError, IndexError, OverflowError) as error:
        raise ValueError("Некорректные данные игрового мира") from error

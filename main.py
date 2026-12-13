import argparse

from game.application.console_facade import ConsoleFacade
from game.application.game_mediator import GameMediator
from game.base.base import Base
from game.field.game_field import GameField
from game.objects.altar import Altar
from game.objects.energy_source import EnergySource
from game.objects.trap import Trap
from game.objects.treasure_chest import TreasureChest
from game.terrain.forest import Forest
from game.terrain.swamp import Swamp


def new_game() -> ConsoleFacade:
    field = GameField(8, 4, 6)
    base = Base(field, 4, resources=100, position=(0, 0))
    terrain = field.terrain_map
    terrain.set_terrain(4, 0, Forest())
    terrain.set_terrain(5, 0, Swamp())
    terrain.place_neutral_object(1, 0, TreasureChest())
    terrain.place_neutral_object(2, 0, EnergySource())
    terrain.place_neutral_object(3, 0, Altar())
    terrain.place_neutral_object(3, 1, Trap())
    return ConsoleFacade(GameMediator(base))


def play(game: ConsoleFacade) -> None:
    print("Поле 8×4. База (0,0), казна 100. Команды: help. Выход: exit.")
    print("Сундук (1,0), источник (2,0), алтарь (3,0), ловушка (3,1), лес (4,0), болото (5,0).")
    while True:
        try:
            line = input("> ").strip()
        except EOFError:
            break
        if line == "exit":
            break
        print(game.process_input(line))


def demo(game: ConsoleFacade) -> None:
    def run(line: str) -> str:
        print(f"> {line}")
        result = game.process_input(line)
        print(result)
        return result

    print("1. Создание войск и ресурсов")
    sword = run("create swordsman at 1,0").split()[-1]
    archer = run("create light_archer at 2,0").split()[-1]
    run(f"collect {sword}")
    run("stats units")

    print("\n2. Ход, бой, лечение и алтарь")
    run(f"move {sword} to 1,1")
    run(f"attack {sword} target {archer}")
    run(f"heal {archer}")
    run(f"move {archer} to 3,0")
    run(f"interact {archer}")
    run(f"attack {archer} target {sword}")

    print("\n3. Строительство, исследование и производство")
    barracks = run("build barracks at 3,3").split()[-1]
    run("research attack_upgrade")
    run(f"distribute 20 to {barracks}")
    rider = run(f"produce cataphract in {barracks} at 4,1").split()[-1]
    run("stats")

    print("\n4. Отказы и проверка результата")
    run(f"move {rider} to 4,0")
    run(f"produce spearman in {barracks} at 3,0")
    run(f"distribute 1000 to {barracks}")
    run("research attack_upgrade")
    run("move missing to 1,2")
    run("move")
    run("unknown")
    run("stats")


def logging_demo(game: ConsoleFacade) -> None:
    def run(line: str) -> str:
        print(f"> {line}")
        result = game.process_input(line)
        print(result)
        return result

    print("1. Текстовый журнал в консоли")
    run("set_logger console")
    sword = run("create swordsman at 1,0").split()[-1]
    archer = run("create light_archer at 2,0").split()[-1]
    run(f"move {sword} to 1,1")
    run(f"attack {sword} target {archer}")

    print("\n2. Строительство с записью JSON в game_log.jsonl")
    run("set_format json")
    run("set_logger file game_log.jsonl")
    run("build barracks at 3,3")

    print("\n3. Отключение журнала и повторное включение")
    run("set_logger null")
    run("research attack_upgrade")
    run("set_logger console")
    run("stats research")

    print("\n4. Смена формата во время игры")
    run("set_format csv")
    run(f"move {sword} to 1,0")
    run(f"collect {sword}")
    run("set_format text")
    run(f"heal {archer}")


def main() -> None:
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--demo", action="store_true", help="сценарии третьей лабораторной")
    modes.add_argument("--lab1", action="store_true", help="демо первой лабораторной")
    modes.add_argument("--lab2", action="store_true", help="демо второй лабораторной")
    modes.add_argument("--lab4", action="store_true", help="демо журнала событий")
    modes.add_argument("--lab5", action="store_true", help="демо сохранения и загрузки")
    args = parser.parse_args()
    if args.lab1:
        from demo_lab1 import main as previous_demo
        previous_demo()
    elif args.lab2:
        from demo_lab2 import main as previous_demo
        previous_demo()
    elif args.lab5:
        from demo_lab5 import run_demo
        run_demo(new_game())
    elif args.lab4:
        logging_demo(new_game())
    elif args.demo:
        demo(new_game())
    else:
        play(new_game())


if __name__ == "__main__":
    main()

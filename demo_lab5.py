from pathlib import Path
from tempfile import TemporaryDirectory

from game.application.console_facade import ConsoleFacade


def run_demo(game: ConsoleFacade) -> None:
    def run(command: str) -> str:
        print(f"> {command}")
        result = game.process_input(command)
        print(result)
        return result

    with TemporaryDirectory(dir=".") as directory:
        folder = Path(Path(directory).name)
        save = folder / "world.sav"
        damaged = folder / "damaged.sav"
        run("set_logger console")
        print("\n1. Сохранение мира после хода")
        sword = run("create swordsman at 1,0").split()[-1]
        archer = run("create light_archer at 2,0").split()[-1]
        run(f"collect {sword}")
        run(f"move {sword} to 1,1")
        run(f"save {save}")

        print("\n2. Возврат на сохранённую позицию")
        run(f"move {sword} to 0,1")
        run("stats units")
        run(f"load {save}")
        run("stats units")

        print("\n3. Отказ при повреждении файла")
        damaged.write_bytes(save.read_bytes() + b" ")
        run(f"load {damaged}")
        run("stats units")

        print("\n4. Продолжение боя после загрузки")
        run(f"attack {sword} target {archer}")
        run("stats units")
        run(f"load {save}")
        run("stats units")
        run(f"attack {sword} target {archer}")

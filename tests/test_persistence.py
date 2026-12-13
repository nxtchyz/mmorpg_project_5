import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from main import new_game


class PersistenceTests(unittest.TestCase):
    def test_round_trip(self):
        game = new_game()
        sword = game.process_input("create swordsman at 1,0").split()[-1]
        game.process_input(f"collect {sword}")
        building = game.process_input("build barracks at 3,3").split()[-1]
        game.process_input(f"distribute 10 to {building}")
        game.process_input("research attack_upgrade")
        game.process_input(f"move {sword} to 3,0")
        game.process_input(f"interact {sword}")
        before = game.create_memento()
        state = before.to_state()
        self.assertGreater(state["units"][0]["armor_bonus"], 0)
        self.assertEqual(state["base"]["reserves"][building], 10)
        self.assertEqual(state["progress"]["research"], ["attack_upgrade"])
        self.assertEqual(state["map"]["terrain"][0][4], "Forest")
        chest = next(obj for obj in state["neutral_objects"] if obj["kind"] == "TreasureChest")
        self.assertEqual(chest["resources"], 0)
        with TemporaryDirectory() as directory:
            path = Path(directory) / "game.sav"
            game.save_game(str(path))
            game.process_input(f"move {sword} to 2,0")
            self.assertNotEqual(before, game.create_memento())
            game.load_game(str(path))
        self.assertEqual(before, game.create_memento())
        unit = game._game._unit(sword)
        unit.take_damage(unit.health.value)
        self.assertEqual(game._game.base.size(), 0)
        self.assertEqual(before.to_state()["base"]["members"], [sword])

    def test_rejected_load_keeps_current_game(self):
        game = new_game()
        before = game.create_memento()
        with TemporaryDirectory() as directory:
            path = Path(directory) / "game.sav"
            game.save_game(str(path))
            path.write_bytes(path.read_bytes() + b" ")
            with self.assertRaisesRegex(ValueError, "сумма"):
                game.load_game(str(path))
        self.assertEqual(game.create_memento(), before)

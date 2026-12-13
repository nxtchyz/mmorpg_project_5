import json
from dataclasses import dataclass
from zlib import crc32


SIGNATURE = "GAME_SAVE_V1"
VERSION = 1
SECTIONS = {"units": list, "base": dict, "map": dict, "neutral_objects": list, "progress": dict}


def validate_sections(state: object) -> dict:
    if not isinstance(state, dict) or state.keys() != SECTIONS.keys():
        raise ValueError("Неверный набор разделов снимка")
    for name, section_type in SECTIONS.items():
        if not isinstance(state[name], section_type):
            raise ValueError(f"Неверный тип раздела {name}")
    return state


@dataclass(frozen=True)
class GameMemento:
    payload: bytes
    version: int
    checksum: int

    def __post_init__(self) -> None:
        if type(self.version) is not int or self.version != VERSION:
            raise ValueError("Неизвестная версия снимка")
        if type(self.payload) is not bytes:
            raise ValueError("Тело снимка должно содержать байты")
        if type(self.checksum) is not int or crc32(self.payload) != self.checksum:
            raise ValueError("Контрольная сумма снимка не совпадает")
        self.to_state()

    @classmethod
    def from_state(cls, state: dict) -> "GameMemento":
        body = json.dumps(validate_sections(state), ensure_ascii=False, sort_keys=True,
                          separators=(",", ":"), allow_nan=False).encode("utf-8")
        return cls(body, VERSION, crc32(body))

    def to_state(self) -> dict:
        return validate_sections(json.loads(self.payload.decode("utf-8")))

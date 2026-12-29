
import json
from dataclasses import dataclass, fields
from datetime import date
from pathlib import Path

def oblicz_wiek(data_urodzenia: date, na_dzien: date | None = None) -> int:
    dzien = na_dzien or date.today()
    wiek = dzien.year - data_urodzenia.year
    if (dzien.month, dzien.day) < (data_urodzenia.month, data_urodzenia.day):
        wiek -= 1
    return wiek

class Dane:

    imie: str = ""
    nazwisko: str = ""
    data_urodzenia: date | None = None
    waga_kg: float | None = None
    wzrost_cm: float | None = None

    def wiek(self, na_dzien: date | None = None) -> int | None:
        if self.data_urodzenia is None:
            return None
        return oblicz_wiek(self.data_urodzenia, na_dzien)

    def pelne_imie(self) -> str:
        return f"{self.imie} {self.nazwisko}".strip()

    def aktualizuj(self, inne: "Dane") -> None:
        for pole in fields(self):
            setattr(self, pole.name, getattr(inne, pole.name))

    def to_dict(self) -> dict:
        return {
            "imie": self.imie,
            "nazwisko": self.nazwisko,
            "data_urodzenia": self.data_urodzenia.isoformat() if self.data_urodzenia else None,
            "waga_kg": self.waga_kg,
            "wzrost_cm": self.wzrost_cm,
        }

    @classmethod
    def from_dict(cls, dane: dict) -> "Dane":
        data = dane.get("data_urodzenia")
        return cls(
            imie=dane.get("imie", ""),
            nazwisko=dane.get("nazwisko", ""),
            data_urodzenia=date.fromisoformat(data) if data else None,
            waga_kg=dane.get("waga_kg"),
            wzrost_cm=dane.get("wzrost_cm"),
        )
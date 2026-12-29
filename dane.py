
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

def _na_liczbe(tekst: str, nazwa: str, minimum: float, maksimum: float, jednostka: str) -> float | None:
    tekst = tekst.strip().replace(",", ".")
    if not tekst:
        return None
    try:
        wartosc = float(tekst)
    except ValueError:
        raise ValueError(f"{nazwa} musi być liczbą (np. 72,5).") from None
    if not (minimum <= wartosc <= maksimum):
        raise ValueError(f"{nazwa} musi być w zakresie {minimum:g}–{maksimum:g} {jednostka}.")
    return wartosc
    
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

    @classmethod
    def z_formularza(
        cls,
        imie: str,
        nazwisko: str,
        data_urodzenia: date | None,
        waga: str,
        wzrost: str,
    ) -> "Dane":
        """Tworzy Dane z tego, co wpisano w formularzu.
        Przy błędnych danych zgłasza ValueError z komunikatem po polsku."""
        if data_urodzenia is not None and not (date(1900, 1, 1) <= data_urodzenia <= date.today()):
            raise ValueError("Data urodzenia musi być z przeszłości (nie wcześniej niż 1900 r.).")
        return cls(
            imie=imie.strip(),
            nazwisko=nazwisko.strip(),
            data_urodzenia=data_urodzenia,
            waga_kg=_na_liczbe(waga, "Waga", 20, 400, "kg"),
            wzrost_cm=_na_liczbe(wzrost, "Wzrost", 50, 260, "cm"),
        )
        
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
        def zapisz(self, sciezka: str | Path) -> None:
        Path(sciezka).write_text(json.dumps(self.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def wczytaj(cls, sciezka: str | Path) -> "Dane":
        p = Path(sciezka)
        if not p.exists():
            return cls()  # pierwszy start: puste dane
        return cls.from_dict(json.loads(p.read_text(encoding="utf-8")))

import json
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

DNI_TYGODNIA = [
    "Poniedziałek",
    "Wtorek",
    "Środa",
    "Czwartek",
    "Piątek",
    "Sobota",
    "Niedziela",
]


@dataclass
class Seria:
    ciezar_kg: float
    powtorzenia: int
    data: date = field(default_factory=date.today)

    def szacowany_1rm(self) -> float:
        return self.ciezar_kg * (1 + self.powtorzenia / 30)

    def to_dict(self) -> dict:
        return {
            "data": self.data.isoformat(),
            "ciezar_kg": self.ciezar_kg,
            "powtorzenia": self.powtorzenia,
        }

    @classmethod
    def from_dict(cls, dane: dict) -> "Seria":
        return cls(
            ciezar_kg=float(dane["ciezar_kg"]),
            powtorzenia=int(dane["powtorzenia"]),
            data=date.fromisoformat(dane["data"]),
        )

    def __str__(self) -> str:
        return f"{self.ciezar_kg:g} kg x {self.powtorzenia}"


class Cwiczenie:
    typ = "ogolne"
    etykieta = "Ogólne"
    pytanie = "Wartość: "
    sledzi_serie = False

    def __init__(self, nazwa: str):
        self.nazwa = nazwa

    def ustaw_parametr(self, wartosc: int) -> None:
        raise NotImplementedError

    def to_dict(self) -> dict:
        raise NotImplementedError


class CwiczenieSilowe(Cwiczenie):
    typ = "silowe"
    etykieta = "Siłowe (powtórzenia)"
    pytanie = "Docelowa liczba powtórzeń: "
    sledzi_serie = True

    def __init__(self, nazwa: str, powtorzenia: int = 8):
        super().__init__(nazwa)
        self.powtorzenia = powtorzenia

    def ustaw_parametr(self, wartosc: int) -> None:
        self.powtorzenia = wartosc

    def to_dict(self) -> dict:
        return {"typ": self.typ, "nazwa": self.nazwa, "powtorzenia": self.powtorzenia}

    def __str__(self) -> str:
        return f"{self.nazwa} ({self.powtorzenia} powt.)"


class CwiczenieCardio(Cwiczenie):
    typ = "cardio"
    etykieta = "Cardio (minuty)"
    pytanie = "Czas w minutach: "
    sledzi_serie = False

    def __init__(self, nazwa: str, minuty: int = 10):
        super().__init__(nazwa)
        self.minuty = minuty

    def ustaw_parametr(self, wartosc: int) -> None:
        self.minuty = wartosc

    def to_dict(self) -> dict:
        return {"typ": self.typ, "nazwa": self.nazwa, "minuty": self.minuty}

    def __str__(self) -> str:
        return f"{self.nazwa} ({self.minuty} min)"


TYPY_CWICZEN = {
    CwiczenieSilowe.typ: CwiczenieSilowe,
    CwiczenieCardio.typ: CwiczenieCardio,
}


def cwiczenie_from_dict(dane: dict) -> Cwiczenie:
    typ = dane.get("typ", "silowe")
    if typ == "cardio":
        return CwiczenieCardio(dane["nazwa"], int(dane.get("minuty", 10)))
    return CwiczenieSilowe(dane["nazwa"], int(dane.get("powtorzenia", 8)))


class Trening:
    def __init__(self, cwiczenia: list[Cwiczenie] | None = None):
        self.cwiczenia: list[Cwiczenie] = cwiczenia or []

    def dodaj_cwiczenie(self, cwiczenie: Cwiczenie) -> None:
        self.cwiczenia.append(cwiczenie)

    def usun_cwiczenie(self, numer_1_based: int) -> Cwiczenie | None:
        idx = numer_1_based - 1
        if 0 <= idx < len(self.cwiczenia):
            return self.cwiczenia.pop(idx)
        return None

    def wyczysc(self) -> None:
        self.cwiczenia.clear()

    def wypisz_plan(self, dziennik: "Dziennik | None" = None) -> None:
        for i, cw in enumerate(self.cwiczenia, 1):
            extra = ""
            if dziennik and cw.sledzi_serie:
                best = dziennik.najlepsza_seria(cw.nazwa)
                if best:
                    extra = f" | Najlepsza: {best}"
            print(f"  {i}. {cw}{extra}")


class PlanTygodniowy:
    def __init__(self, treningi: dict[str, Trening] | None = None):
        self.treningi: dict[str, Trening] = {
            dzien: (treningi.get(dzien) if treningi and dzien in treningi else Trening())
            for dzien in DNI_TYGODNIA
        }

    def wypisz(self, dziennik: "Dziennik | None" = None) -> None:
        for dzien in DNI_TYGODNIA:
            print(f"\n{dzien}:")
            if not self.treningi[dzien].cwiczenia:
                print("  (brak)")
            else:
                self.treningi[dzien].wypisz_plan(dziennik)

    def zapisz(self, sciezka: str | Path) -> None:
        dane = {
            dzien: [cw.to_dict() for cw in self.treningi[dzien].cwiczenia]
            for dzien in DNI_TYGODNIA
        }
        Path(sciezka).write_text(json.dumps(dane, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def wczytaj(cls, sciezka: str | Path) -> "PlanTygodniowy":
        p = Path(sciezka)
        if not p.exists():
            return cls()
        surowe = json.loads(p.read_text(encoding="utf-8"))
        treningi = {
            dzien: Trening([cwiczenie_from_dict(x) for x in surowe.get(dzien, [])])
            for dzien in DNI_TYGODNIA
        }
        return cls(treningi)


class Dziennik:
    def __init__(self, wpisy: dict[str, list[Seria]] | None = None):
        self.wpisy: dict[str, list[Seria]] = wpisy or {}

    def historia(self, nazwa_cwiczenia: str) -> list[Seria]:
        return sorted(self.wpisy.get(nazwa_cwiczenia, []), key=lambda s: s.data)

    def seria_z_dnia(self, nazwa_cwiczenia: str, dzien: date) -> Seria | None:
        for s in self.wpisy.get(nazwa_cwiczenia, []):
            if s.data == dzien:
                return s
        return None

    def najlepsza_seria(self, nazwa_cwiczenia: str) -> Seria | None:
        lista = self.wpisy.get(nazwa_cwiczenia, [])
        if not lista:
            return None
        return max(lista, key=lambda s: s.szacowany_1rm())

    def dodaj_serie(self, nazwa_cwiczenia: str, nowa: Seria) -> bool:
        lista = self.wpisy.setdefault(nazwa_cwiczenia, [])
        for i, s in enumerate(lista):
            if s.data == nowa.data:
                lista[i] = nowa
                return True
        lista.append(nowa)
        return False

    def zapisz(self, sciezka: str | Path) -> None:
        dane = {
            nazwa: [s.to_dict() for s in self.historia(nazwa)]
            for nazwa in self.wpisy
        }
        Path(sciezka).write_text(json.dumps(dane, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def wczytaj(cls, sciezka: str | Path) -> "Dziennik":
        p = Path(sciezka)
        if not p.exists():
            return cls()
        surowe = json.loads(p.read_text(encoding="utf-8"))
        wpisy = {
            nazwa: [Seria.from_dict(item) for item in lista]
            for nazwa, lista in surowe.items()
        }
        return cls(wpisy)
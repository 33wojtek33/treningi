# treningi
# GymTracker

Aplikacja do planowania treningów na siłowni i śledzenia progresu (Python + [Flet]): plan tygodniowy, kalendarz, zapis najlepszej serii i wykres postępu.

## Struktura projektu

```
gymtracker/
├── main.py            # interfejs (Flet): plan dnia, kalendarz, okna zapisu serii i progresu
├── modele.py          # logika: ćwiczenia, plan tygodniowy, dziennik serii
├── wykresy.py         # wykres progresu 1RM (obraz PNG)
└── plan.json          # plan tygodniowy (dane startowe)

```

### Co jest w plikach

| Plik | Zawartość |
|---|---|
| `main.py` | buduje ekran; kopiuje plan i progres do katalogu danych przy pierwszym starcie; zamienia datę z kalendarza na zwykłą datę 
| `modele.py` | klasy `Seria`, `Cwiczenie` (`CwiczenieSilowe`, `CwiczenieCardio`), `Trening`, `PlanTygodniowy`, `Dziennik` oraz zapis i odczyt JSON 
| `wykresy.py` | rysuje wykres szacowanego w czasie 

### Zależności

```
main.py ──→ modele.py
   └──────→ wykresy.py
```

`modele.py` nie korzysta z Fleta, więc logikę można uruchomić bez interfejsu.

### Klasy w `modele.py`

```
PlanTygodniowy
└── Trening                     (po jednym na każdy dzień tygodnia)
    └── Cwiczenie               (klasa bazowa)
        ├── CwiczenieSilowe     (powtórzenia)
        └── CwiczenieCardio     (minuty)

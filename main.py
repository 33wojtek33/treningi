import os
import shutil
from datetime import date, datetime
from pathlib import Path

import flet as ft

from modele import PlanTygodniowy, Dziennik, Seria, CwiczenieSilowe, DNI_TYGODNIA
from wykresy import wykres_png

KATALOG_DANYCH = Path(os.getenv("FLET_APP_STORAGE_DATA") or Path(__file__).parent)
PLIK_PLANU = KATALOG_DANYCH / "plan.json"
PLIK_PROGRESU = KATALOG_DANYCH / "progres.json"


def przygotuj_dane_startowe() -> None:
    KATALOG_DANYCH.mkdir(parents=True, exist_ok=True)
    katalog_aplikacji = Path(__file__).parent
    for nazwa in ("plan.json", "progres.json"):
        cel = KATALOG_DANYCH / nazwa
        zrodlo = katalog_aplikacji / nazwa
        if not cel.exists() and zrodlo.exists() and zrodlo != cel:
            shutil.copy2(zrodlo, cel)


def na_date(wartosc) -> date:
    if wartosc is None:
        return date.today()
    if isinstance(wartosc, datetime):
        if wartosc.tzinfo is not None:
            wartosc = wartosc.astimezone()
        return wartosc.date()
    return wartosc


def main(page: ft.Page):
    page.title = "GymTracker"
    polski = ft.Locale(language_code="pl", country_code="PL")
    page.locale_configuration = ft.LocaleConfiguration(
        supported_locales=[polski], current_locale=polski
    )

    przygotuj_dane_startowe()
    plan = PlanTygodniowy.wczytaj(PLIK_PLANU)
    dziennik = Dziennik.wczytaj(PLIK_PROGRESU)
    wybrana_data = date.today()

    def dzien_tygodnia() -> str:
        return DNI_TYGODNIA[wybrana_data.weekday()]

    przycisk_daty = ft.Button(content="", icon=ft.Icons.CALENDAR_MONTH)
    kalendarz = ft.DatePicker(
        value=datetime.combine(wybrana_data, datetime.min.time()),
        help_text="Wybierz dzień",
        cancel_text="Anuluj",
        confirm_text="OK",
    )
    lista = ft.Column(spacing=3)
    pole_nazwy = ft.TextField(label="Nazwa ćwiczenia")
    pole_powtorzen = ft.TextField(
        label="Powt.", width=90, keyboard_type=ft.KeyboardType.NUMBER
    )
    pole_typu_cwiczenia = ft.Dropdown(
        label="Typ ćwiczenia",
        value="Silowe",
        options=[
            ft.dropdown.Option("Silowe","Silowe"),
            ft.dropdown.Option("Kardio","Kardio"),
        ],
    )
    blad = ft.Text(color=ft.Colors.RED)
    przycisk_dodaj = ft.Button(content="Dodaj", icon=ft.Icons.ADD)

    def odswiez():
        przycisk_daty.content = f"{dzien_tygodnia()}, {wybrana_data.strftime('%d.%m.%Y')}"
        przycisk_dodaj.content = f"Dodaj do planu: {dzien_tygodnia()}"

        trening = plan.treningi[dzien_tygodnia()]
        lista.controls.clear()

        if not trening.cwiczenia:
            lista.controls.append(ft.Text("Brak ćwiczeń w tym dniu."))

        for numer, cwiczenie in enumerate(trening.cwiczenia, 1):
            opis = [ft.Text(str(cwiczenie))]
            przyciski = []

            if cwiczenie.sledzi_serie:
                tego_dnia = dziennik.seria_z_dnia(cwiczenie.nazwa, wybrana_data)
                if tego_dnia is not None:
                    opis.append(
                        ft.Text(f"Zapisano w tym dniu: {tego_dnia}", size=12, color=ft.Colors.GREEN)
                    )
                najlepsza = dziennik.najlepsza_seria(cwiczenie.nazwa)
                if najlepsza is not None:
                    opis.append(
                        ft.Text(f"Najlepsza seria: {najlepsza}", size=12, color=ft.Colors.GREY)
                    )
                przyciski.append(
                    ft.IconButton(
                        icon=ft.Icons.EDIT_NOTE,
                        tooltip="Zapisz serię",
                        on_click=lambda e, c=cwiczenie: otworz_dialog_serii(c),
                    )
                )
                przyciski.append(
                    ft.IconButton(
                        icon=ft.Icons.SHOW_CHART,
                        tooltip="Pokaż postęp",
                        on_click=lambda e, c=cwiczenie: otworz_dialog_progresu(c),
                    )
                )

            przyciski.append(
                ft.IconButton(
                    icon=ft.Icons.DELETE_OUTLINE,
                    tooltip="Usuń",
                    on_click=lambda e, n=numer: usun(n),
                )
            )

            lista.controls.append(
                ft.Row([ft.Column(opis, spacing=0, expand=True), *przyciski])
            )

        page.update()

    def wybrano_date():
        nonlocal wybrana_data
        wybrana_data = na_date(kalendarz.value)
        odswiez()

    def dodaj():
       nazwa = (pole_nazwy.value or "").strip()
        typ = (pole_typu_cwiczenia.value or "").strip()
        powt = (pole_powtorzen.value or "").strip()

        if not nazwa:
            blad.value = "Podaj nazwę ćwiczenia"
            page.update()
            return
        
        if not powt.isdigit() or int(powt) <= 0:
            blad.value = "Podaj liczbę powtórzeń większą od zera."
            page.update()
            return
        
        if typ not in ("Silowe", "Kardio"):
            blad.value = "Podaj poprawny typ ćwiczenia."
            page.update()
            return

        if typ == "Silowe":
            cwiczenie = CwiczenieSilowe(nazwa, int(powt))
        else:
            cwiczenie = CwiczenieCardio(nazwa, int(powt))
        

        blad.value = ""
        plan.treningi[dzien_tygodnia()].dodaj_cwiczenie(cwiczenie)
        plan.zapisz(PLIK_PLANU)
        pole_nazwy.value = ""
        pole_powtorzen.value = ""
        pole_typu_cwiczenia.value = "Silowe"
        pole_powtorzen.label = "Powt."
        odswiez()
    def usun(numer):
        plan.treningi[dzien_tygodnia()].usun_cwiczenie(numer)
        plan.zapisz(PLIK_PLANU)
        odswiez()

    def otworz_dialog_serii(cwiczenie):
        data_serii = wybrana_data
        istniejaca = dziennik.seria_z_dnia(cwiczenie.nazwa, data_serii)

        pole_ciezaru = ft.TextField(
            label="Ciężar (kg)",
            value=f"{istniejaca.ciezar_kg:g}" if istniejaca else "",
            keyboard_type=ft.KeyboardType.NUMBER,
            autofocus=True,
        )
        pole_serii_powt = ft.TextField(
            label="Powtórzenia",
            value=str(istniejaca.powtorzenia) if istniejaca else "",
            keyboard_type=ft.KeyboardType.NUMBER,
        )

        def zapisz_serie():
            try:
                ciezar = float((pole_ciezaru.value or "").replace(",", "."))
                powtorzenia = int(pole_serii_powt.value or "")
            except ValueError:
                ciezar, powtorzenia = 0, 0

            if not (0 < ciezar < 1000) or powtorzenia <= 0:
                pole_ciezaru.error = "Podaj poprawny ciężar i liczbę powtórzeń"
                page.update()
                return

            dziennik.dodaj_serie(cwiczenie.nazwa, Seria(ciezar, powtorzenia, data_serii))
            dziennik.zapisz(PLIK_PROGRESU)
            page.pop_dialog()
            odswiez()

        page.show_dialog(
            ft.AlertDialog(
                title=ft.Text(f"Seria: {cwiczenie.nazwa} ({data_serii.strftime('%d.%m.%Y')})"),
                content=ft.Column([pole_ciezaru, pole_serii_powt], tight=True),
                actions=[
                    ft.TextButton(content="Anuluj", on_click=lambda: page.pop_dialog()),
                    ft.Button(content="Zapisz", on_click=zapisz_serie),
                ],
            )
        )

    def otworz_dialog_progresu(cwiczenie):
        historia = dziennik.historia(cwiczenie.nazwa)

        if not historia:
            tresc = ft.Text("Brak zapisanych serii dla tego ćwiczenia.")
        else:
            try:
                wykres = ft.Image(src=wykres_png(cwiczenie.nazwa, historia), width=560)
            except ImportError:
                wykres = ft.Text(
                    "Nie udane wczytanie wykresu",
                    color=ft.Colors.RED,
                )
            najlepsza = dziennik.najlepsza_seria(cwiczenie.nazwa)
            tresc = ft.Column(
                [wykres, ft.Text(f"Najlepsza seria: {najlepsza}", weight=ft.FontWeight.BOLD)],
                tight=True,
            )

        page.show_dialog(
            ft.AlertDialog(
                title=ft.Text(f"Progres: {cwiczenie.nazwa}"),
                content=tresc,
                scrollable=True,
                actions=[ft.TextButton(content="Zamknij", on_click=lambda: page.pop_dialog())],
            )
        )

    przycisk_daty.on_click = lambda: page.show_dialog(kalendarz)
    kalendarz.on_change = wybrano_date
    przycisk_dodaj.on_click = dodaj

    page.add(
        ft.SafeArea(
            content=ft.Column(
                [
                    przycisk_daty,
                    lista,
                    ft.Divider(),
                    ft.Row([pole_typu_cwiczenia,pole_nazwy, pole_powtorzen]),
                    blad,
                    przycisk_dodaj,
                ],
                scroll=ft.ScrollMode.AUTO,
                expand=True,
            )
        )
    )
    odswiez()


if __name__ == "__main__":
    ft.run(main)

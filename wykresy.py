import io


def nazwa_pliku_wykresu(nazwa_cwiczenia: str) -> str:
    bezpieczna = "".join(znak if znak.isalnum() else "_" for znak in nazwa_cwiczenia.lower())
    return f"progres_{bezpieczna}.png"


def _narysuj(ax, nazwa_cwiczenia: str, historia: list):
    import matplotlib.dates as mdates

    daty = [seria.data for seria in historia]
    wartosci = [seria.szacowany_1rm() for seria in historia]
    najlepsza = max(historia, key=lambda seria: seria.szacowany_1rm())

    ax.plot(daty, wartosci, marker="o", color="tab:blue")

    if len(historia) <= 12:
        for seria, wartosc in zip(historia, wartosci):
            ax.annotate(
                str(seria),
                (seria.data, wartosc),
                textcoords="offset points",
                xytext=(0, 9),
                ha="center",
                fontsize=9,
            )

    ax.scatter(
        [najlepsza.data],
        [najlepsza.szacowany_1rm()],
        s=220,
        marker="*",
        color="gold",
        zorder=3,
    )

    ax.set_title(f"Progres: {nazwa_cwiczenia}")
    ax.set_xlabel("Data")
    ax.set_ylabel("Szacowany max rep(1RM)")
    ax.grid(True, alpha=0.3)
    ax.margins(x=0.05, y=0.15)
    ax.legend(loc="upper left")

    lokator = mdates.AutoDateLocator()
    ax.xaxis.set_major_locator(lokator)
    ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(lokator))


def wykres_png(nazwa_cwiczenia: str, historia: list) -> bytes:
    from matplotlib.figure import Figure

    fig = Figure(figsize=(9, 5))
    ax = fig.subplots()
    _narysuj(ax, nazwa_cwiczenia, historia)
    fig.tight_layout()

    bufor = io.BytesIO()
    fig.savefig(bufor, format="png", dpi=110)
    return bufor.getvalue()

"""
dane.py - wspólny moduł ładowania zbiorów danych dla kursu
"Przetwarzanie danych i Feature Engineering" (studia podyplomowe W11 PWr).

Po co ten plik?
---------------
Żeby żadne laboratorium nie zatrzymało się na "u mnie nie działa internet"
albo "nie mam tego pliku". Każdy zbiór jest najpierw szukany lokalnie
w katalogu ./dane/, a dopiero gdyby go tam nie było - pobierany z sieci.
W komplecie materiałów wszystkie pliki CSV są dołączone, więc kurs działa
w pełni offline.

Użycie w notatniku:
-------------------
    from dane import wczytaj, lista_zbiorow

    df = wczytaj("titanic")
    lista_zbiorow()          # co mamy do dyspozycji
"""

from pathlib import Path

import pandas as pd

# Katalog z plikami CSV - szukany względem tego pliku, a gdyby notatnik był
# uruchamiany z innego miejsca, także względem bieżącego katalogu roboczego.
_KANDYDACI = [
    Path(__file__).resolve().parent / "dane",
    Path.cwd() / "dane",
    Path.cwd().parent / "dane",
]

KATALOG_DANYCH = next((p for p in _KANDYDACI if p.is_dir()), _KANDYDACI[0])


OPISY = {
    # nazwa                (źródło,      krótki opis,                                            typowe zadanie)
    "titanic": ("seaborn", "Pasażerowie Titanica, 891 x 15. Braki w 'age' i 'deck', mieszanka cech liczbowych i kategorycznych.", "klasyfikacja: survived"),
    "penguins": ("seaborn", "Pingwiny z Palmer Station, 344 x 7. Czytelne braki, 3 gatunki, cechy morfometryczne.", "klasyfikacja: species"),
    "diamonds": ("seaborn", "Diamenty, 53 940 x 10. Skośne rozkłady, kategorie porządkowe (cut, color, clarity).", "regresja: price"),
    "tips": ("seaborn", "Rachunki w restauracji, 244 x 7. Mały i czytelny, dobry na pierwsze demonstracje.", "regresja: tip"),
    "taxis": ("seaborn", "Przejazdy taksówek w Nowym Jorku, 6433 x 14. Znaczniki czasu, współrzędne, dzielnice.", "cechy czasowe, regresja: fare"),
    "mpg": ("seaborn", "Spalanie samochodów, 398 x 9. Braki w 'horsepower', kolumna tekstowa 'name'.", "regresja: mpg"),
    "planets": ("seaborn", "Egzoplanety, 1035 x 6. Bardzo skośne rozkłady i sporo braków.", "transformacje rozkładów"),
    "healthexp": ("seaborn", "Wydatki na zdrowie w krajach OECD, 274 x 4. Dane panelowe w formacie długim.", "przekształcanie kształtu tabeli"),
    "breast_cancer": ("sklearn", "Diagnostyka guzów piersi, 569 x 31. Same cechy liczbowe, silnie skorelowane.", "selekcja cech, klasyfikacja: target"),
    "wine": ("sklearn", "Analiza chemiczna win, 178 x 14. Różne rzędy wielkości - pokazowy zbiór do skalowania.", "skalowanie, klasyfikacja: target"),
    "pracownicy_brudne": ("syntetyczny", "Fikcyjni pracownicy, 1245 x 11. Celowo zabrudzony: duplikaty, markery braków, przecinki dziesiętne, outliery, niespójne kategorie.", "czyszczenie, klasyfikacja: odszedl"),
    "sklep_transakcje": ("syntetyczny", "Fikcyjne transakcje sklepu, 9060 x 10. Znaczniki czasu, opisy tekstowe, identyfikator klienta.", "inżynieria cech, klasyfikacja: zwrot"),
}

# Zbiory syntetyczne i te wyeksportowane ze sklearn istnieją wyłącznie lokalnie.
_TYLKO_LOKALNIE = {"pracownicy_brudne", "sklep_transakcje", "breast_cancer", "wine"}


def wczytaj(nazwa: str, **kwargs) -> pd.DataFrame:
    """Wczytuje zbiór danych po nazwie.

    Najpierw próbuje pliku ./dane/<nazwa>.csv, a jeśli go nie ma - sięga do
    seaborn.load_dataset (wymaga internetu).

    Parametry dodatkowe (**kwargs) są przekazywane do pandas.read_csv,
    np. wczytaj("pracownicy_brudne", na_values=["brak", "N/A", "-"]).
    """
    sciezka = KATALOG_DANYCH / f"{nazwa}.csv"
    if sciezka.exists():
        df = pd.read_csv(sciezka, **kwargs)
        # Kolumny z datami/znacznikami czasu zapisane w ISO wczytujemy jako daty
        if nazwa == "sklep_transakcje" and "znacznik_czasu" in df.columns:
            df["znacznik_czasu"] = pd.to_datetime(df["znacznik_czasu"])
        if nazwa == "taxis":
            for kol in ("pickup", "dropoff"):
                if kol in df.columns:
                    df[kol] = pd.to_datetime(df[kol])
        return df

    if nazwa in _TYLKO_LOKALNIE:
        raise FileNotFoundError(
            f"Nie znaleziono pliku {sciezka}. Zbiór '{nazwa}' jest dostępny wyłącznie "
            f"lokalnie - upewnij się, że katalog 'dane' leży obok notatnika."
        )

    try:
        import seaborn as sns

        print(f"[dane.py] Brak pliku lokalnego - pobieram '{nazwa}' z sieci...")
        return sns.load_dataset(nazwa)
    except Exception as blad:
        raise FileNotFoundError(
            f"Nie udało się wczytać zbioru '{nazwa}'. Szukałam pliku {sciezka} "
            f"oraz próbowałam pobrać go przez seaborn. Szczegóły: {blad}"
        ) from blad


def lista_zbiorow() -> pd.DataFrame:
    """Zwraca tabelkę z dostępnymi zbiorami, ich źródłem i typowym zastosowaniem."""
    wiersze = []
    for nazwa, (zrodlo, opis, zadanie) in OPISY.items():
        wiersze.append(
            {
                "zbior": nazwa,
                "zrodlo": zrodlo,
                "plik_lokalny": (KATALOG_DANYCH / f"{nazwa}.csv").exists(),
                "opis": opis,
                "typowe_zadanie": zadanie,
            }
        )
    return pd.DataFrame(wiersze)


def sprawdz_srodowisko() -> None:
    """Wypisuje wersje bibliotek - warto uruchomić na początku pierwszych zajęć."""
    import sys

    print("Python     ", sys.version.split()[0])
    for modul in ("pandas", "numpy", "sklearn", "matplotlib", "seaborn", "scipy"):
        try:
            m = __import__(modul)
            print(f"{modul:<11}", getattr(m, "__version__", "?"))
        except ImportError:
            print(f"{modul:<11} BRAK - w nowej komórce uruchom: %pip install {modul}")
    try:
        import sklearn
        glowna, poboczna = (int(x) for x in sklearn.__version__.split(".")[:2])
        if (glowna, poboczna) < (1, 3):
            print("\nUWAGA: scikit-learn jest starszy niż 1.3 - temat 6 wymaga TargetEncoder.")
    except Exception:
        pass
    print("\nKatalog z danymi:", KATALOG_DANYCH)
    print("Plików CSV na miejscu:", len(list(KATALOG_DANYCH.glob("*.csv"))) if KATALOG_DANYCH.is_dir() else 0)


if __name__ == "__main__":
    sprawdz_srodowisko()
    print()
    print(lista_zbiorow().to_string(index=False))

# Przetwarzanie danych i Feature Engineering — Zadanie zaliczeniowe

Projekt indywidualny realizowany w ramach studiów podyplomowych **„Data Science – Analiza danych od podstaw”** (Wydział Informatyki i Telekomunikacji, Politechnika Wrocławska).

- **Autor:** Błażej Zięba (`blazej@zieba.info`)
- **Wybrany wariant:** **Wariant B — `sklep_transakcje`**
- **Zadanie:** klasyfikacja binarna (zmienna docelowa: `zwrot`)
- **Cel:** spełnienie pełnych wymagań na ocenę **5,0**

---

## Wybrany zbiór danych (`sklep_transakcje`)

Zbiór [dane/sklep_transakcje.csv](dane/sklep_transakcje.csv) zawiera syntetyczne dane transakcyjne sklepu wielokanałowego:

| Parametr | Wartość |
|---|---|
| Wymiary surowego zbioru | `9 060` wierszy × `10` kolumn |
| Unikalne transakcje (`id_transakcji`) | `9 000` (`60` pełnych duplikatów) |
| Unikalni klienci (`id_klienta`) | `876` |
| Zakres czasowy (`znacznik_czasu`) | `2024-01-01 07:00:00` – `2025-12-30 20:00:00` |
| Zmienna docelowa (`zwrot`) | `0`: ~89,8%, `1`: ~10,2% (klasy niezrównoważone) |
| Jawne braki danych | `kanal` (4,0%), `kwota` (2,0%) |

### Główne wyzwania inżynierii cech i metodyki
1. **Dyscyplina punktu w czasie (*point-in-time*):** podział na zbiór roboczy i odłożony po czasie, walidacja czasowa oraz brak wycieku informacji z przyszłości.
2. **Historia klienta (`id_klienta`) o wysokiej kardynalności:** budowa własnego transformatora (`BaseEstimator`, `TransformerMixin`, `get_feature_names_out`) działającego wewnątrz `Pipeline`, bez użycia bieżącej etykiety `zwrot`.
3. **Cechy tekstowe i domenowe:** ekstrakcja sygnału z kolumny `opis_produktu`, cechy kalendarzowe z `znacznik_czasu` oraz relacje cenowo-rabatowe (`kwota`, `liczba_sztuk`, `rabat_proc`).
4. **Kontrola wycieku informacji i jakości:** obsługa braków wewnątrz `Pipeline`, analiza mechanizmu braków (MCAR/MAR/MNAR), detekcja wartości odstających metodami odpornymi (IQR/MAD) i pełny audyt wycieku.

---

## Struktura repozytorium

| Ścieżka | Rola |
|---|---|
| `Zieba_Blazej_FE_zaliczenie.ipynb` | Główny notatnik zaliczeniowy (sekcje 0–13) |
| `dane.py` | Moduł wczytujący zbiory (`wczytaj`, `lista_zbiorow`, `sprawdz_srodowisko`) |
| `dane/` | Katalog z danymi wejściowymi (`sklep_transakcje.csv`) |
| `.gitignore` | Wykluczenia dla `.venv/`, cache Pythona, plików tymczasowych Jupytera oraz lokalnego katalogu `doc/` |
| `.venv/` | Lokalne środowisko wirtualne Python 3.13 (nieśledzone przez Git) |

> **Do oddania:** oprócz wykonanego od początku do końca notatnika `Zieba_Blazej_FE_zaliczenie.ipynb` wymagany jest raport końcowy (2–4 strony, PDF lub DOCX).

---

## Uruchomienie lokalne

W repozytorium skonfigurowano środowisko wirtualne `.venv` (Python `3.13.5`).

```bash
# 1. (Opcjonalnie na nowej maszynie) utworzenie środowiska i instalacja zależności
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install numpy pandas scikit-learn scipy matplotlib seaborn ipykernel nbconvert jupyter

# 2. Weryfikacja środowiska i lokalnych plików danych
.venv/bin/python dane.py

# 3. Uruchomienie Jupyter Lab / notatnika z jądrem .venv
.venv/bin/jupyter lab Zieba_Blazej_FE_zaliczenie.ipynb
```

Przed oddaniem pracy notatnik musi przejść pełne uruchomienie bez błędów:
`Kernel → Restart Kernel and Run All Cells` (lub w Google Colab: *Środowisko wykonawcze → Uruchom ponownie sesję i uruchom wszystko*).

---

## Kamienie milowe (poziom 5,0)

- [ ] **0–1.** Konfiguracja, ziarno losowości oraz podział czasowy na zbiór roboczy i **odłożony** (nietknięty aż do sekcji 11)
- [ ] **2–3.** Audyt danych (braki jawne i ukryte, duplikaty, kolumny wykluczone, ≥ 4 reguły poprawności) i czyszczenie w funkcjach `.pipe()`
- [ ] **4–5.** Analiza mechanizmu braków (≥ 2 kolumny z dowodem, porównanie imputacji) i obsługa wartości odstających (IQR/MAD)
- [ ] **6–7.** Cechy pochodne (≥ 3 z uzasadnieniem dziedzinowym i pomiarem wpływu), `ColumnTransformer` + `Pipeline` i model bazowy
- [ ] **8.** Porównanie ≥ 2 rodzin modeli (średnia ± odch. std. z CV), selekcja cech z 2 rodzin w `Pipeline`, własny transformator oraz strojenie całego `Pipeline` (`GridSearchCV`/`RandomizedSearchCV`)
- [ ] **9–10.** Sekcja audytu wycieku (w tym analiza *point-in-time*) oraz interpretacja modelu (≥ 2 metody ważności cech, w tym permutacyjna)
- [ ] **11–13.** Jednorazowa ocena na zbiorze odłożonym, karta zbioru, analiza etyczna, ograniczenia i krytyczna ocena własnej pracy
- [ ] **Raport (2–4 strony, PDF/DOCX)** opisujący proces, wyniki, ograniczenia i najsłabszy punkt analizy

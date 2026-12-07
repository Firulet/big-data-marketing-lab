# Big Data w marketingu – LAB 1 (ćwiczenia 41–60)

Dwupanelowa aplikacja Streamlit: po lewej kod Python do modyfikacji, po prawej tabela wyników, wykres i zadania interpretacyjne. Wszystkie 20 ćwiczeń ma **3 poziomy modyfikacji** (60 zadań praktycznych) plus możliwość uruchomienia wersji wyjściowej.

## Uruchamianie

```bash
pip install -r requirements.txt
streamlit run app.py
```

Publikacja: wrzuć pliki `app.py`, `engine.py`, `exercises.json`, `requirements.txt` i `README.md` bezpośrednio do głównego katalogu repozytorium GitHub, następnie w Streamlit Community Cloud wybierz `app.py` i gałąź `main`.

## Jak działa sprawdzanie

Kod wpisywany przez użytkownika nie jest wykonywany na serwerze. Aplikacja porównuje jego składnię z przygotowanymi wariantami, a wyniki oblicza bezpieczną, wbudowaną logiką. Z tego względu nie wszystkie dowolne modyfikacje kodu są obsługiwane. Każde zadanie ma przykład poprawnej modyfikacji do podejrzenia.

Przycisk „Przywróć kod” korzysta z callbacku, dzięki czemu nie modyfikuje stanu edytora po jego utworzeniu i nie powoduje `StreamlitWidgetAlreadyInstantiatedError`.

Dane domyślne: rzeczywisty zbiór UCI Bank Marketing pobierany podczas działania, lub własny `bank-full.csv`. Zapasowe dane syntetyczne są wyraźnie oznaczone jako demonstracyjne, nie są zastępczymi prawdziwymi obserwacjami.

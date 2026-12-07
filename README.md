# Big Data w marketingu – LAB 1 (ćwiczenia 41–60)

Dwu-panelowa aplikacja edukacyjna Streamlit oparta na oryginalnym notebooku użytkownika. Po lewej kod Pythona do modyfikacji i słowniczek, po prawej tabela wyników, wykres i miejsce na interpretację.

## Uruchomienie lokalne

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Publikacja na Streamlit Community Cloud

1. Umieść `app.py`, `engine.py`, `exercises.json` i `requirements.txt` w repozytorium GitHub.
2. W Streamlit Community Cloud wybierz repozytorium oraz plik główny `app.py`.
3. Aplikacja domyślnie pobiera rzeczywiste dane UCI. Jeśli sieć nie działa, można wgrać `bank-full.csv` lub użyć **wyraźnie oznaczonego syntetycznego demo**.

## Bezpieczeństwo

W publicznej aplikacji **nie wykonuje się dowolnego kodu wpisanego przez użytkownika**. Edytor rozpoznaje syntaktycznie oryginalną wersję kodu i konkretną zmianę wskazaną przez polecenie ćwiczenia. Po rozpoznaniu wykonuje odpowiadające jej, zaufane obliczenia na DataFrame. Inne zmiany nie są uruchamiane. To świadomy kompromis pozwalający ćwiczyć modyfikację kodu bez otwierania serwera na wykonywanie nieograniczonego Pythona.

Wyniki są przeznaczone do nauki interpretacji, nie do wnioskowania przyczynowego.

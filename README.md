# Big Data w marketingu – LAB 1 (ćwiczenia 41–60)

Wersja 3 aplikacji Streamlit: 20 ćwiczeń, po trzy zadania praktyczne na każde ćwiczenie, wyjaśnienia funkcji Pythona oraz wyniki, wykresy i interpretacja.

## Publikacja w Streamlit Community Cloud

1. W repozytorium `Firulet/big-data-marketing-lab` zastąp pięć plików: `app.py`, `engine.py`, `exercises.json`, `requirements.txt`, `README.md`.
2. Zatwierdź zmiany przyciskiem **Commit changes** (na istniejącej gałęzi `main`).
3. Community Cloud automatycznie wdroży nową wersję z `app.py`. W razie potrzeby wybierz **Reboot app** z menu zarządzania aplikacją.
4. Gdy przeglądarka pokazuje poprzedni stan, odśwież stronę, a w razie potrzeby otwórz nową kartę.

## Nowości w wersji 3

- Puste lub nieprawidłowo zachowane pole kodu jest inicjalizowane kodem bazowym **przed** utworzeniem widżetu.
- Reset edytora wykorzystuje callback wykonany **przed** ponownym rysowaniem widżetu; nie przepisuje `session_state` po instancjacji.
- Nie wymuszamy jasnych kolorów tła. Streamlit ustala wygląd dla motywów **Light**, **Dark** i **System**.
- Przy węższych ekranach kolumny przechodzą do układu pionowego, zmniejszają się marginesy, a wykresy z wieloma kategoriami są poziome.
- Bezpieczeństwo: wpisany kod nie jest wykonywany na serwerze. Aplikacja rozpoznaje z góry przygotowane warianty i oblicza je poprzez zaufane funkcje.

## Uruchomienie lokalne

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Krótka lista testów po wdrożeniu

1. W ćwiczeniu 41 i w trybie **Demo** kod powinien pokazać się automatycznie.
2. Skasuj kod w edytorze, przejdź do innego ćwiczenia i wróć; możesz również użyć **Przywróć kod**. Nie powinno być wyjątku `StreamlitWidgetAlreadyInstantiatedError`.
3. Zmień kod zgodnie z poziomem 1 i wybierz **Sprawdź i uruchom**.
4. Sprawdź Light/Dark/System (menu aplikacji, w prawym górnym rogu), szczególnie legendy, teksty i wykresy.
5. Zweryfikuj telefon (iOS Safari/Android Chrome), tablet (iPad Safari/Android Chrome), szerokości pionowe i poziome, rozwijanie menu bocznego oraz poziome przewijanie szerokich tabel.

**Ograniczenia:** Zdalny zbiór UCI wymaga internetu. Dane demonstracyjne są syntetyczne. Aplikacja wspiera ustrukturyzowane modyfikacje, nie wykonuje dowolnego Pythona wpisanego przez użytkownika. Aktualizacja została sprawdzona statycznie i testami obliczeniowymi, a nie pełnym testem przeglądarkowym na wszystkich urządzeniach.

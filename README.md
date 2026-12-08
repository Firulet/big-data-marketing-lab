# Big Data w marketingu - LAB 1 (zadania 41-60) - wersja 4

Aplikacja edukacyjna Streamlit: 20 cwiczen, po 3 modyfikacje kazdego (60 zadan).

## Co nowego w wersji 4

- Naprawiono wyswietlanie `pd.Interval` i indeksow kategorialnych (w tym wszystkie warianty cwiczenia 43) w tabelach i wykresach Streamlit.
- Rozszerzono mini-slownik o terminy dotyczace danego cwiczenia oraz pelny slownik: test A/B, hipoteza, randomizacja, grupa kontrolna, istotnosc statystyczna, kwartyle, wyciek informacji itd.
- Dodano raport odpowiedzi w DOCX: dane studenta, zadania, zmodyfikowany kod, uruchomienia, wyniki i wlasne interpretacje.
- Dodano liczniki ukonczonych odpowiedzi i uruchomien, osobna sekcje pobierania raportu przy zadaniu 60.
- Dodano zapis postepow do pliku JSON oraz pozniejsze przywracanie. Odpowiedzi przechowywane sa w sesji przegladarki, **nie** w bazie danych aplikacji.
- Zachowano obsluge danych UCI, CSV i syntetycznych. Wersja publiczna nie wykonuje dowolnego kodu uzytkownika - oblicza zatwierdzone warianty.

## Pliki na GitHubie

Wglownym katalogu repozytorium umiesc:

- `app.py`
- `engine.py`
- `exercises.json`
- `requirements.txt`
- `README.md`

Aplikacja wdrozona w Streamlit Community Cloud powinna wskazywac `app.py` jako glowny plik.

## Raport do przeslania prowadzacej

W panelu bocznym wpisz imie, nazwisko i grupe. Po kazdym zadaniu uruchom kod i wpisz wlasna interpretacje. Odpowiedzi zapisuja sie automatycznie w biezacej sesji. Po zadaniu 60 uzyj przycisku **Pobierz wszystkie odpowiedzi - DOCX**. Raport zawiera zadania z interpretacja lub uruchomionym kodem oraz wykaz zadan bez zapisu.

Jesli praca trwa dlugo, wybierz **Zapisz postepy (.json)**. Aby kontynuowac na kolejnym spotkaniu, wybierz **Przywroc postepy z pliku**, wgraj JSON i kliknij **Wczytaj zapisane postepy**. Raport DOCX wysylany jest przez uczestnika; aplikacja nie wysyla go automatycznie.

## Ograniczenia i bezpieczenstwo

- Wyniki statystyczne pochodza z danych historycznych lub z jawnie oznaczonego trybu demo. Nie oznaczaja automatycznie przyczynowosci.
- Zadanie 60 nie uruchamia testu A/B, ale pokazuje jak przygotowac hipoteze do pozniejszego eksperymentu.
- Streamlit Community Cloud moze wznowic aplikacje lub wyczyscic sesje - zapisuj kopie postepow.
- Nie przetestowano wygladu we wszystkich przegladarkach urzadzen mobilnych, dlatego po wdrozeniu warto sprawdzic telefon i tablet.

## Wersja 5 – czytelność kodu

- Kolorowy edytor Ace z numeracją linii i auto-wcięciami; jasny/ciemny motyw edytora.
- Kod wyjściowy i wszystkie 60 wariantów poleceń sformatowane z zachowaniem drzewa składniowego Python.
- Reset edytora działa przez zmianę klucza komponentu, bez modyfikowania aktywnego widgetu.
- Dodano zależność `streamlit-ace` w `requirements.txt`.

## Wersja 6: znaczenie zmiennych i kategorii
- Przy każdym ćwiczeniu 41–60 sekcja **Co oznaczają zmienne i kategorie w tym ćwiczeniu?** definiuje pola danych i ich wartości.
- Pod tabelą wyników rozwijana legenda **Jak czytać nazwy w tabeli wyników?** automatycznie tłumaczy kategorie, np. `marital = divorced` oznacza osoby rozwiedzione **lub owdowiałe**.
- Źródło definicji: UCI Bank Marketing, wersja `bank-full.csv` (17 kolumn). Dla własnego CSV należy zweryfikować zgodność znaczenia kategorii.
- Dodatkowy plik `variable_dictionary.py` musi zostać wgrany razem z pozostałymi plikami na GitHub.


## Wersja 7

- Tryb Demo: 16000 spójnych rekordów syntetycznych, zróżnicowana konwersja i wystarczająca liczebność dla progów ćwiczeń.
- Przy pierwszym wejściu pokazuje wynik kodu wyjściowego automatycznie; po zmianie źródła przelicza ostatnio rozpoznany kod.
- Słownik zmiennych i pojęć ograniczony do aktywnego zadania, bez pełnego słownika zbiorczego.
- Kolorowe bloki „Jak czytać kod?” z neutralnymi kolorami motywu oraz automatyczne zapisywanie odpowiedzi w obrębie sesji.
- Dla zachowania odpowiedzi między sesjami trzeba pobrać JSON; raport DOCX zbiera wykonane zadania.


## Wersja 9 – jednolita wizualizacja
- We wszystkich ćwiczeniach 41–60 i trzech poziomach trudności używany jest poziomy wykres słupkowy o identycznym układzie.
- Kod wyjściowy i zmodyfikowany kod wyświetlają tę samą formę wykresu, ale z aktualnymi wartościami i kategoriami.
- W większych zestawieniach wykres pokazuje do 35 najwyższych wartości; pełne wyniki pozostają w tabeli.
- Puste wyniki nie powodują błędu i są jasno oznaczone.

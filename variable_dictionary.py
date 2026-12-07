"""Polish definitions of variables and category codes in UCI Bank Marketing bank-full.csv.
Reference: https://archive.ics.uci.edu/dataset/222/bank+marketing
Definitions correspond to the 17-column bank-full.csv variant (not bank-additional).
"""

VARIABLES = {
    'age': {'name':'Wiek klienta', 'desc':'Wiek klienta w latach.', 'kind':'liczbowa'},
    'job': {'name':'Zawód', 'desc':'Kategoria zawodowa klienta. Nazwy są zapisane po angielsku.', 'kind':'kategorialna', 'values':{
        'admin.':'administracja / praca biurowa', 'blue-collar':'pracownik fizyczny',
        'entrepreneur':'przedsiębiorca', 'housemaid':'pomoc domowa',
        'management':'kadra zarządzająca', 'retired':'emeryt / emerytka',
        'self-employed':'osoba samozatrudniona', 'services':'praca w usługach',
        'student':'osoba ucząca się / student', 'technician':'technik / zawód techniczny',
        'unemployed':'osoba bezrobotna', 'unknown':'nieznana kategoria zawodu'}},
    'marital': {'name':'Stan cywilny', 'desc':'Stan cywilny klienta. W tym zbiorze `divorced` obejmuje także osoby owdowiałe.', 'kind':'kategorialna', 'values':{
        'married':'osoba pozostająca w związku małżeńskim',
        'single':'osoba stanu wolnego (kategoria single)',
        'divorced':'osoba rozwiedziona LUB owdowiała (zgodnie z dokumentacją zbioru)'}},
    'education': {'name':'Wykształcenie', 'desc':'Poziom wykształcenia klienta (cztery kategorie w pliku bank-full.csv).', 'kind':'kategorialna', 'values':{
        'primary':'podstawowe', 'secondary':'średnie', 'tertiary':'wyższe',
        'unknown':'nieznany poziom wykształcenia'}},
    'default': {'name':'Niespłacone zobowiązanie kredytowe', 'desc':'Informacja, czy klient ma kredyt ze zaległością w spłacie (credit in default). Nie oznacza po prostu posiadania dowolnego kredytu.', 'kind':'kategorialna', 'values':{
        'yes':'tak – kredyt ze stanem niewykonania zobowiązania', 'no':'nie – brak takiego statusu'}},
    'balance': {'name':'Saldo rachunku', 'desc':'Średnie roczne saldo rachunku, w euro. Może być również ujemne.', 'kind':'liczbowa'},
    'housing': {'name':'Kredyt mieszkaniowy', 'desc':'Czy klient posiada kredyt mieszkaniowy?', 'kind':'kategorialna', 'values':{'yes':'tak – posiada kredyt mieszkaniowy','no':'nie – nie posiada kredytu mieszkaniowego'}},
    'loan': {'name':'Kredyt osobisty', 'desc':'Czy klient posiada kredyt osobisty?', 'kind':'kategorialna', 'values':{'yes':'tak – posiada kredyt osobisty','no':'nie – nie posiada kredytu osobistego'}},
    'contact': {'name':'Rodzaj kontaktu', 'desc':'Sposób kontaktu w kampanii: telefon komórkowy, inny telefon albo rodzaj nieznany. Nie jest to podział na telefon i e-mail.', 'kind':'kategorialna', 'values':{
        'cellular':'kontakt przez telefon komórkowy', 'telephone':'kontakt telefoniczny (inny niż cellular)',
        'unknown':'rodzaj kontaktu nieznany'}},
    'day': {'name':'Dzień ostatniego kontaktu', 'desc':'Dzień miesiąca, w którym odbył się ostatni kontakt w bieżącej kampanii (1–31).', 'kind':'liczbowa'},
    'month': {'name':'Miesiąc ostatniego kontaktu', 'desc':'Miesiąc ostatniego kontaktu w bieżącej kampanii, zapisany angielskim trzyliterowym skrótem.', 'kind':'kategorialna', 'values':{
        'jan':'styczeń','feb':'luty','mar':'marzec','apr':'kwiecień','may':'maj',
        'jun':'czerwiec','jul':'lipiec','aug':'sierpień','sep':'wrzesień',
        'oct':'październik','nov':'listopad','dec':'grudzień'}},
    'duration': {'name':'Czas ostatniego kontaktu', 'desc':'Czas trwania ostatniej rozmowy, w sekundach. Informacja powstaje dopiero podczas/po kontakcie, więc nie nadaje się do prognozy przed rozmową.', 'kind':'liczbowa'},
    'campaign': {'name':'Liczba kontaktów w bieżącej kampanii', 'desc':'Liczba kontaktów wykonanych w tej kampanii wobec danego klienta, razem z ostatnim kontaktem.', 'kind':'liczbowa'},
    'pdays': {'name':'Dni od poprzedniego kontaktu', 'desc':'Liczba dni od ostatniego kontaktu w poprzedniej kampanii. Wartość -1 oznacza, że wcześniej nie kontaktowano się z klientem.', 'kind':'liczbowa'},
    'previous': {'name':'Wcześniejsze kontakty', 'desc':'Liczba kontaktów z danym klientem przed bieżącą kampanią.', 'kind':'liczbowa'},
    'poutcome': {'name':'Wynik poprzedniej kampanii', 'desc':'Rezultat poprzedniej kampanii, a nie obecnej. `unknown` nie musi oznaczać niepowodzenia.', 'kind':'kategorialna', 'values':{
        'success':'poprzednia kampania zakończyła się sukcesem',
        'failure':'poprzednia kampania nie zakończyła się sukcesem',
        'other':'inny wynik poprzedniej kampanii',
        'unknown':'brak znanego wyniku poprzedniej kampanii'}},
    'y': {'name':'Rezultat obecnej kampanii', 'desc':'Czy kontakt zakończył się zapisem klienta na lokatę terminową?', 'kind':'kategorialna', 'values':{
        'yes':'tak – zapis na lokatę', 'no':'nie – brak zapisu'}},
    'konwersja': {'name':'Zapis zakodowany liczbowo', 'desc':'Zmienna utworzona w ćwiczeniach: 1 dla `y=yes`, 0 dla `y=no`. Suma jedynek to liczba zapisów; średnia to proporcja zapisów.', 'kind':'obliczona', 'values':{'1':'zapis na lokatę', '0':'brak zapisu'}},
    'grupa_wieku': {'name':'Grupa wieku', 'desc':'Nowa zmienna utworzona przez pd.cut(): przedziały wieku, których granice można zmieniać w kodzie.', 'kind':'obliczona'},
    'saldo_grupa': {'name':'Kwantyl salda', 'desc':'Nowa kategoria uzyskana z pd.qcut() i rangowania salda. Q1 to najniższe pozycje, Q4 najwyższe przy podziale na kwartyle.', 'kind':'obliczona', 'values':{'Q1':'pierwszy kwartyl – najniższe pozycje salda','Q2':'drugi kwartyl','Q3':'trzeci kwartyl','Q4':'czwarty kwartyl – najwyższe pozycje salda'}},
    'czas_grupa': {'name':'Przedział długości rozmowy', 'desc':'Nowa kategoria czasu rozmowy utworzona przez pd.cut(). Granice wyrażone są w sekundach.', 'kind':'obliczona'},
    'size': {'name':'Liczebność grupy', 'desc':'Liczba rekordów w grupie (nie musi oznaczać liczby unikalnych klientów).', 'kind':'statystyka'},
    'n': {'name':'Liczba rekordów', 'desc':'Nazwa kolumny nadana wynikowi `size` – liczy rekordy w grupie.', 'kind':'statystyka'},
    'liczba': {'name':'Liczba rekordów', 'desc':'Liczba kontaktów/rekordów w grupie.', 'kind':'statystyka'},
    'rekordy': {'name':'Liczba rekordów', 'desc':'Liczba obserwacji w danej kategorii.', 'kind':'statystyka'},
    'sum': {'name':'Suma wartości', 'desc':'Dla kolumny `konwersja` suma jedynek oznacza liczbę zapisów.', 'kind':'statystyka'},
    'zapisy': {'name':'Liczba zapisów', 'desc':'Liczba rekordów, dla których klient zapisał się na lokatę.', 'kind':'statystyka'},
    'mean': {'name':'Średnia konwersji', 'desc':'Średnia z wartości 0 i 1: proporcja zapisów, np. 0,15 oznacza 15%.', 'kind':'statystyka'},
    'procent': {'name':'Współczynnik konwersji', 'desc':'Wynik `mean × 100` wyrażony w procentach. Sprawdź jednak kod: niektóre ćwiczenia przechowują proporcję 0–1 mimo nazwy `procent`.', 'kind':'statystyka'},
    'odsetek': {'name':'Odsetek zapisów', 'desc':'Zwykle średnia z wartości 0 i 1, czyli proporcja; 0,12 odpowiada 12%.', 'kind':'statystyka'},
    'różnica_pp': {'name':'Rozpiętość w punktach procentowych', 'desc':'Różnica między maksymalną a minimalną konwersją w grupach, w punktach procentowych.', 'kind':'statystyka'},
}

# Variables relevant to each exercise including optional modification variants.
EXERCISE_VARIABLES = {
    41:['job','y','konwersja','n','zapisy','procent'],
    42:['education','marital','y','konwersja','n','procent'],
    43:['age','grupa_wieku','y','konwersja','size','mean','sum'],
    44:['marital','housing','y','konwersja','size','mean'],
    45:['housing','loan','y','konwersja','size','mean'],
    46:['contact','month','y','konwersja','size','mean'],
    47:['balance','saldo_grupa','y','konwersja','size','mean'],
    48:['poutcome','contact','y','konwersja','size','mean'],
    49:['campaign','y','konwersja','size','mean'],
    50:['duration','czas_grupa','y','konwersja','size','mean'],
    51:['job','education','y','konwersja','liczba','zapisy','procent'],
    52:['job','y','konwersja','liczba','procent'],
    53:['education','job','y','konwersja','size'],
    54:['job','month','y','konwersja','sum'],
    55:['education','y','konwersja','liczba','odsetek'],
    56:['housing','loan','y','konwersja','różnica_pp'],
    57:['age','y','konwersja','mean'],
    58:['job','education','y','konwersja','mean'],
    59:['contact','poutcome','y','konwersja','rekordy','zapisy','procent'],
    60:['education','job','y','konwersja','liczba','procent'],
}

DATA_SOURCE_URL = 'https://archive.ics.uci.edu/dataset/222/bank+marketing'


def terms_for_task(number, code='', target=''):
    """Only variable names present in current and target code, plus directly needed
    y/konwersja. Never include a variable solely because another variant uses it.
    """
    import ast
    used=[]
    for script in (code,target):
        try: tree=ast.parse(script)
        except (ValueError,SyntaxError): continue
        for node in ast.walk(tree):
            if isinstance(node,ast.Subscript) and isinstance(node.slice,ast.Constant) and isinstance(node.slice.value,str):
                used.append(node.slice.value)
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr=='groupby':
                if node.args:
                    arg=node.args[0]
                    if isinstance(arg,ast.Constant) and isinstance(arg.value,str):used.append(arg.value)
                    elif isinstance(arg,ast.List):
                        used.extend(i.value for i in arg.elts if isinstance(i,ast.Constant) and isinstance(i.value,str))
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr=='agg':
                for arg in node.args:
                    if isinstance(arg,(ast.List,ast.Tuple)):
                        used.extend(val.value for val in arg.elts if isinstance(val,ast.Constant) and isinstance(val.value,str) and val.value in VARIABLES)
                for kw in node.keywords:
                    if kw.arg in VARIABLES:used.append(kw.arg)
                    if isinstance(kw.value,ast.Constant) and isinstance(kw.value.value,str) and kw.value.value in VARIABLES:
                        used.append(kw.value.value)
    used.extend(['y','konwersja'])
    seen=set()
    return [VARIABLES[k] | {'key':k} for k in used if k in VARIABLES and not (k in seen or seen.add(k))]


def category_explanations(frame, max_per_col=16):
    """Return visible source category meanings for the displayed result table."""
    mapped={}
    for key in frame.columns:
        item=VARIABLES.get(str(key),{})
        values=item.get('values',{})
        if values:
            present=[]
            for value in frame[key].dropna().astype(str).unique():
                if value in values:
                    present.append((value,values[value]))
            if present:
                mapped[str(key)]=present[:max_per_col]
    return mapped

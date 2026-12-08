"""Big Data w marketingu - LAB 1, zadania 41-60.
Streamlit app: editable code, trusted parameter exercise execution, data visualization and interpretation.
"""
import json
from streamlit_ace import st_ace
from io import BytesIO
from datetime import datetime, timezone
from html import escape as html_escape
import re
from pathlib import Path
import urllib.request
import zipfile

import pandas as pd
import streamlit as st
from docx import Document
from docx.shared import Cm, Pt, RGBColor
import plotly.express as px
from engine import match_variant, compute_for_variant, interpreted
from variable_dictionary import terms_for_task, category_explanations, DATA_SOURCE_URL

BASE=Path(__file__).parent
EXERCISES=json.loads((BASE/'exercises.json').read_text(encoding='utf-8'))
BY_NUMBER={x['number']:x for x in EXERCISES}

st.set_page_config(page_title='Big Data w marketingu | LAB 1',page_icon='📊',layout='wide',initial_sidebar_state='auto')
# Respect Streamlit's active Light/Dark/System theme. Avoid fixed light-only backgrounds.
st.markdown("""<style>
.block-container {max-width: 1540px; padding-top: 1.3rem; padding-bottom: 2rem;}
h1,h2,h3 {letter-spacing: -.02em; overflow-wrap: anywhere;}
[data-testid="stWidgetLabel"] {overflow-wrap: anywhere;}
/* Educational explanation cards inherit light/dark theme tokens. */
.guide-card, .glossary-card {border:1px solid var(--secondary-background-color, #dce5ef);background:var(--secondary-background-color, #f3f6fa); color:var(--text-color, #1d2730);padding:11px 14px;border-radius:10px;margin-bottom:9px;overflow-wrap:anywhere;line-height:1.55;}
.guide-step {display:inline-flex;min-width:30px;justify-content:center;padding:2px 6px;border-radius:7px;background:var(--primary-color, #af3457);color:white;font-size:12px;font-weight:700;margin-right:8px;}
.guide-detail,.glossary-card > div {padding-top:7px;line-height:1.55;}
.guide-card code,.glossary-card code {overflow-wrap:anywhere;color:var(--primary-color, #a73458);font-size:.92em;}
.glossary-card {border-left:4px solid var(--primary-color, #b83e55);}
/* Ace editor uses its own font and background; do not override it with textarea CSS. */
/* Make code and long categories readable without horizontal page overflow. */
[data-testid="stColumn"], [data-testid="stVerticalBlock"] {min-width: 0;}
[data-testid="stMarkdownContainer"] {overflow-wrap: anywhere;}
[data-testid="stDataFrame"] {max-width:100%;}
/* Tablet and phone: code and results each receive the full viewport width. */
@media (max-width: 1024px) {
  .block-container {padding-left: 1rem; padding-right: 1rem; padding-top: .8rem;}
  div[data-testid="stHorizontalBlock"] {flex-direction: column !important; gap: .85rem !important;}
  div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
    min-width: 0 !important; width: 100% !important; flex: 1 1 auto !important;
  }
  .ace_editor {font-size: 14px !important;}
}
@media (max-width: 480px) {
  .block-container {padding-left: .6rem; padding-right: .6rem;}
  h1 {font-size:1.65rem !important;}
  h2 {font-size:1.35rem !important;}
  h3 {font-size:1.1rem !important;}
}
</style>""",unsafe_allow_html=True)

# Portfolio data is kept in this browser session; downloadable JSON backups allow resuming.
st.session_state.setdefault('portfolio', {})
st.session_state.setdefault('student_details', {'name': '', 'group': ''})

GLOSSARY = {
 'Test A/B': 'Eksperyment porównujący dwie wersje działania (A i B), najlepiej przy losowym przydziale odbiorców. Pozwala oceniać wpływ wprowadzonej zmiany; sama tabela historyczna NIE jest testem A/B.',
 'Hipoteza': 'Sprawdzalne przypuszczenie, np. „spersonalizowany komunikat zwiększa odsetek zapisów”. Można je weryfikować w zaplanowanym badaniu.',
 'Grupa kontrolna': 'Grupa pozostająca przy dotychczasowym wariancie działania, używana jako punkt odniesienia w eksperymencie.',
 'Randomizacja': 'Losowe przypisywanie osób do grup; ogranicza systematyczne różnice pomiędzy nimi.',
 'Istotność statystyczna': 'Ocena, czy zaobserwowaną różnicę trudno wyjaśnić samą zmiennością losową przy przyjętym modelu. Nie mówi o wielkości praktycznej korzyści.',
 'Konwersja': 'Odsetek kontaktów zakończonych pożądanym działaniem, tutaj zapisem na lokatę: liczba zapisów / liczba kontaktów × 100%.',
 'Zmienna zero-jedynkowa': 'Zmienna przyjmująca 0 (brak zapisu) lub 1 (zapis). Jej średnia jest proporcją jedynek.',
 'DataFrame (df)': 'Tabela danych w bibliotece Pandas; kolumny przechowują cechy obserwacji.',
 'groupby()': 'Dzieli tabelę na grupy według jednej lub wielu kolumn, aby obliczyć dla nich osobne statystyki.',
 'agg()': 'Agreguje wartości: liczy rekordy (size), sumy (sum), średnie (mean) lub inne statystyki.',
 'size': 'Liczba rekordów w danej grupie. To niekoniecznie liczba unikalnych klientów.',
 'sum': 'Suma wartości; dla zmiennej 0–1 to liczba zapisów na lokatę.',
 'mean': 'Średnia arytmetyczna; dla 0–1 odpowiada proporcji zapisów (np. 0,17 = 17%).',
 'lambda': 'Krótka funkcja bez osobnej nazwy, np. obliczająca średnią i mnożąca ją przez 100.',
 'sort_values()': 'Układa wyniki według wskazanej kolumny; ascending=False oznacza kolejność malejącą.',
 'pd.cut()': 'Przyporządkowuje liczby do przedziałów określonych granicami, np. grup wieku.',
 'pd.qcut()': 'Dzieli obserwacje według kwantyli na grupy o możliwie podobnej liczebności.',
 'rank()': 'Nadaje wartościom kolejność (rangę); method="first" rozstrzyga remisy kolejnością rekordów.',
 'Kwartyl': 'Jedna z czterech części uporządkowanego rozkładu, zwykle obejmująca około 25% obserwacji.',
 'Decyl': 'Jedna z dziesięciu części uporządkowanego rozkładu, zwykle około 10% obserwacji.',
 'nlargest()': 'Wybiera n największych wartości, np. pięć najliczniejszych grup.',
 'Próg selekcji': 'Warunek wyboru obserwacji lub segmentów, np. przynajmniej 1000 rekordów.',
 'Punkt procentowy (p.p.)': 'Jednostka różnicy dwóch procentów, np. 20% − 12% = 8 punktów procentowych.',
 'Korelacja a przyczynowość': 'Związek między cechami nie wystarcza do wykazania, że jedna powoduje drugą.',
 'Zmienna zakłócająca': 'Dodatkowa cecha mogąca wpływać na analizowaną zależność, np. wiek przy porównywaniu zawodu i konwersji.',
 'Data leakage': 'Użycie w prognozie informacji niedostępnej w momencie decyzji, np. czasu przyszłej rozmowy przed jej rozpoczęciem.',
 'unknown': 'Kategoria oznaczająca brak znanego wyniku/informacji, niekoniecznie odpowiedź negatywną.',
 'poutcome': 'Wynik poprzedniej kampanii. Nie jest tym samym co y, czyli rezultat analizowanego kontaktu.',
 'AND (&)': 'Połączenie warunków: oba warunki muszą być spełnione jednocześnie, np. wiek ≥ 30 i ≤ 44.',
 'Wykres słupkowy': 'Pozwala porównać wartości wskaźnika w kategoriach. Trzeba sprawdzić, czy oś pokazuje liczbę zapisów, czy ich procent.',
}

KEYWORDS = {
 41: ['Konwersja','groupby()','agg()','size','sum','mean','sort_values()','lambda'],
 42: ['groupby()','agg()','Zmienna zakłócająca','Konwersja'],
 43: ['pd.cut()','Konwersja','mean','size'],
 44: ['mean','size','Zmienna zakłócająca'],
 45: ['Konwersja','Punkt procentowy (p.p.)','Zmienna zakłócająca'],
 46: ['Konwersja','groupby()','unknown','Korelacja a przyczynowość'],
 47: ['pd.qcut()','rank()','Kwartyl','Decyl'],
 48: ['poutcome','unknown','Konwersja'],
 49: ['Próg selekcji','Korelacja a przyczynowość','mean'],
 50: ['pd.cut()','Data leakage','Konwersja'],
 51: ['groupby()','agg()','sum','mean'],
 52: ['Próg selekcji','size','mean','sort_values()'],
 53: ['nlargest()','size','groupby()'],
 54: ['sum','sort_values()','Konwersja'],
 55: ['Próg selekcji','mean','Konwersja'],
 56: ['Punkt procentowy (p.p.)','Konwersja'],
 57: ['AND (&)','Próg selekcji','mean'],
 58: ['Wykres słupkowy','sort_values()','Konwersja'],
 59: ['unknown','poutcome','groupby()','Konwersja'],
 60: ['Test A/B','Hipoteza','Grupa kontrolna','Randomizacja','Istotność statystyczna','Korelacja a przyczynowość'],
}




def guide_card(content, number):
    """Theme-aware decorated explanation; escape model-provided text."""
    m=re.match(r'^\s*[•-]?\s*(.+?)\s*[—–-]\s*(.+)$', str(content))
    if m:
        label, explanation=m.group(1).strip(),m.group(2).strip()
    else:
        label, explanation=f'Krok {number}',str(content).lstrip('• ').strip()
    def inline_code(text):
        return re.sub(r'`([^`]+)`', lambda mm: '<code>'+html_escape(mm.group(1))+'</code>', html_escape(text))
    return (f'<div class="guide-card"><span class="guide-step">{number:02d}</span> '
            f'<strong><code>{html_escape(label)}</code></strong><div class="guide-detail">{inline_code(explanation)}</div></div>')


def glossary_card(label, explanation):
    return ('<div class="glossary-card"><b>'+html_escape(label)+'</b>'
            '<div>'+html_escape(explanation)+'</div></div>')


def glossary_for_task(number, selected, code, target):
    base=list(KEYWORDS.get(number, []))
    text=(str(code)+'\n'+str(target)).lower()
    conditional={'pd.cut()':'pd.cut', 'pd.qcut()':'pd.qcut', 'rank()':'.rank(',
                 'nlargest()':'nlargest(', 'sort_values()':'sort_values(',
                 'lambda':'lambda ', 'AND (&)':' & ', 'groupby()':'groupby(',
                 'agg()':'.agg(', 'sum':"'sum'", 'mean':"'mean'"}
    found=[]
    for key in base:
        token=conditional.get(key)
        if token is not None and token not in text: continue
        if key in GLOSSARY and key not in found: found.append(key)
    if number==60:
        for term in ('Test A/B','Hipoteza','Grupa kontrolna','Randomizacja','Istotność statystyczna'):
            if term not in found: found.append(term)
    return found

def clean_frame(table):
    """Streamlit/Arrow cannot encode pd.Interval (also categorical Interval).
    Convert every category/index label to an ordinary string before rendering.
    Keep numeric columns numeric for tables, plots and metrics.
    """
    frame=table.reset_index().copy()
    frame.columns=[str(col) for col in frame.columns]
    for col in frame.columns:
        ser=frame[col]
        if isinstance(ser.dtype, pd.CategoricalDtype) or isinstance(ser.dtype, pd.IntervalDtype):
            frame[col]=ser.astype(str)
        elif ser.dtype == 'object':
            frame[col]=ser.map(lambda val: str(val) if isinstance(val,(pd.Interval,tuple)) else val)
    return frame


def save_code(ex_num, variant_id, editor_key):
    entry=st.session_state['portfolio'].setdefault(f'{ex_num}_{variant_id}', {})
    entry['code']=st.session_state.get(editor_key, '')
    if entry.get('run_mode') and match_variant(entry['code'],BY_NUMBER[ex_num])!=entry['run_mode']:
        for field in ('run_mode','rows','summary','data_source'):
            entry.pop(field,None)


def save_answer(ex_num, variant_id, answer_key):
    entry=st.session_state['portfolio'].setdefault(f'{ex_num}_{variant_id}', {})
    entry['answer']=st.session_state.get(answer_key, '')


def student_field(field, widget_key):
    st.session_state['student_details'][field]=st.session_state.get(widget_key, '')


def plain(value):
    if pd.isna(value): return ''
    if isinstance(value, pd.Interval): return str(value)
    try:
        import numpy as np
        if isinstance(value,np.generic): return value.item()
    except ImportError: pass
    return value


def result_export(table, max_rows=75):
    frame=clean_frame(table).head(max_rows)
    return [{str(k):plain(v) for k,v in row.items()} for row in frame.to_dict('records')]


def build_progress_payload():
    return {
        'format':'marketing-lab-progress-v1',
        'student':dict(st.session_state['student_details']),
        'portfolio':st.session_state['portfolio'],
    }

def restore_progress_callback():
    """Runs BEFORE widgets are instantiated, avoiding session-state widget errors."""
    try:
        backup=st.session_state.get('backup_uploader')
        if backup is None:
            raise ValueError('Nie wybrano kopii postępów.')
        if len(backup.getvalue()) > 5_000_000:
            raise ValueError('Plik zapisu jest zbyt duży.')
        payload=json.loads(backup.getvalue())
        if payload.get('format')!='marketing-lab-progress-v1':
            raise ValueError('Nieprawidłowy format kopii postępów.')
        portfolio=payload.get('portfolio',{})
        if not isinstance(portfolio,dict) or len(portfolio)>60:
            raise ValueError('Nieprawidłowa zawartość raportu.')
        if not all(isinstance(k,str) and re.fullmatch(r'(4[1-9]|5[0-9]|60)_(basic|advanced|research)',k) and isinstance(v,dict) for k,v in portfolio.items()):
            raise ValueError('Nieprawidłowe identyfikatory zadań.')
        st.session_state['portfolio']=portfolio
        restored=payload.get('student',{})
        if isinstance(restored,dict):
            st.session_state['student_details']={'name':str(restored.get('name',''))[:150],'group':str(restored.get('group',''))[:100]}
            st.session_state['student_name_input']=st.session_state['student_details']['name']
            st.session_state['student_group_input']=st.session_state['student_details']['group']
        for state_key in list(st.session_state):
            if state_key.startswith(('editor_','answer_','result_')):
                del st.session_state[state_key]
        st.session_state['restore_message']='success'
    except Exception:
        st.session_state['restore_message']='error'


def build_docx_report(exercises, details, portfolio, source_label):
    """Export all completed attempts and interpretations to one editable DOCX."""
    doc=Document()
    normal=doc.styles['Normal'];normal.font.name='Calibri';normal.font.size=Pt(10)
    normal.paragraph_format.space_after=Pt(6)
    section=doc.sections[0];section.top_margin=Cm(1.7);section.bottom_margin=Cm(1.7)
    doc.add_heading('Big Data w marketingu – LAB 1',0)
    doc.add_paragraph('Raport z ćwiczeń 41–60 | kod, wyniki i interpretacje')
    doc.add_paragraph('Imię i nazwisko: '+(details.get('name') or '(nie podano)'))
    doc.add_paragraph('Grupa: '+(details.get('group') or '(nie podano)'))
    doc.add_paragraph('Źródło danych przy pobraniu: '+source_label)
    doc.add_paragraph('Data wygenerowania: '+datetime.now().strftime('%Y-%m-%d %H:%M'))
    done=sum(1 for entry in portfolio.values() if entry.get('answer','').strip())
    attempts=sum(1 for entry in portfolio.values() if entry.get('run_mode'))
    doc.add_paragraph(f'Zapisane interpretacje: {done}/60 | uruchomione zadania: {attempts}/60')
    doc.add_paragraph('Raport zawiera zadania z odpowiedzią lub uruchomionym kodem. Pozostałe zadania są pominięte. Nie stanowi automatycznej oceny poprawności.')
    for item in exercises:
        relevant=[variant for variant in item['variants'] if (portfolio.get(f'{item["number"]}_{variant["id"]}',{}).get('answer','').strip() or portfolio.get(f'{item["number"]}_{variant["id"]}',{}).get('run_mode'))]
        if not relevant:
            continue
        doc.add_heading(f'{item["number"]}. {item["title"]}',level=1)
        for variant in relevant:
            record=portfolio.get(f'{item["number"]}_{variant["id"]}',{})
            doc.add_heading(f'{variant["label"]} ({variant["level"]})',level=2)
            doc.add_paragraph('Polecenie: '+variant['instruction'])
            doc.add_paragraph('Pytanie interpretacyjne: '+variant['question'])
            doc.add_paragraph('Status: '+ ('Uruchomiono zmodyfikowany kod' if record.get('run_mode')==variant['id'] else 'Uruchomiono kod wyjściowy' if record.get('run_mode')=='original' else 'Nie uruchomiono / brak potwierdzenia'))
            doc.add_paragraph('Źródło danych dla ostatniego uruchomienia: '+record.get('data_source','brak'))
            doc.add_paragraph('Kod Python:')
            para=doc.add_paragraph(record.get('code') or item['code'])
            for run in para.runs:run.font.name='Consolas';run.font.size=Pt(8)
            doc.add_paragraph('Interpretacja: '+(record.get('answer') or '(brak odpowiedzi)'))
            if record.get('rows'):
                rows=record['rows']
                doc.add_paragraph('Wyniki obliczeń (maksymalnie 75 wierszy):')
                keys=list(rows[0]);tbl=doc.add_table(rows=1,cols=len(keys));tbl.style='Light Shading Accent 1'
                for i,key in enumerate(keys):tbl.rows[0].cells[i].text=str(key)
                for row in rows:
                    cells=tbl.add_row().cells
                    for i,key in enumerate(keys):cells[i].text=str(row.get(key,''))
            if record.get('summary'):
                doc.add_paragraph('Automatyczne podsumowanie: '+record['summary'])
    omitted=[f'{ex["number"]}/{v["id"]}' for ex in exercises for v in ex['variants'] if not (portfolio.get(f'{ex["number"]}_{v["id"]}',{}).get('answer','').strip() or portfolio.get(f'{ex["number"]}_{v["id"]}',{}).get('run_mode'))]
    if omitted:
        doc.add_heading('Zadania bez zapisu',level=2)
        doc.add_paragraph(', '.join(omitted))
    doc.add_paragraph('Koniec raportu')
    buf=BytesIO();doc.save(buf);return buf.getvalue()

REQUIRED={'age','job','marital','education','housing','loan','contact','month','poutcome','balance','campaign','duration','y'}

@st.cache_data(show_spinner=False,ttl=86400)
def fetch_uci():
    url='https://archive.ics.uci.edu/static/public/222/bank+marketing.zip'
    with urllib.request.urlopen(url,timeout=12) as res:
        raw=res.read()
    with zipfile.ZipFile(BytesIO(raw)) as z:
        inner=next(name for name in z.namelist() if name.endswith('bank.zip'))
        with zipfile.ZipFile(BytesIO(z.read(inner))) as z2:
            name=next(name for name in z2.namelist() if name.endswith('bank-full.csv'))
            return pd.read_csv(BytesIO(z2.read(name)),sep=';')

@st.cache_data(show_spinner=False)
def sample_data():
    # Synthetic demo data, never misrepresented as the UCI dataset.
    import numpy as np
    rng=np.random.default_rng(42)
    n=16000
    job=rng.choice(['admin.','technician','management','services','retired','student','blue-collar'],n,p=[.15,.17,.12,.19,.12,.07,.18])
    age=rng.integers(18,85,n)
    balance=rng.normal(1850,3500,n).astype(int)
    month=rng.choice(['may','jun','jul','aug','nov','oct'],n)
    contact=rng.choice(['cellular','telephone','unknown'],n,p=[.63,.24,.13])
    poutcome=rng.choice(['unknown','failure','success','other'],n,p=[.64,.18,.09,.09])
    housing=rng.choice(['yes','no'],n)
    loan=rng.choice(['yes','no'],n,p=[.2,.8])
    education=rng.choice(['primary','secondary','tertiary','unknown'],n,p=[.18,.52,.25,.05])
    marital=rng.choice(['single','married','divorced'],n,p=[.28,.6,.12])
    duration=rng.gamma(2.5,120,n).astype(int)
    campaign=rng.integers(1,13,n)
    logit=(-2.45 + .0035*(duration-200) + .00008*balance
           + .6*(poutcome=='success') + .35*(job=='retired')
           + .9*(education=='tertiary') + .25*(education=='secondary')
           + .15*(housing=='no'))
    p=1/(1+np.exp(-logit))
    y=['yes' if x else 'no' for x in rng.random(n)<p]
    return pd.DataFrame(dict(age=age,job=job,marital=marital,education=education,housing=housing,loan=loan,contact=contact,month=month,poutcome=poutcome,balance=balance,campaign=campaign,duration=duration,y=y))

st.title('Big Data w marketingu')
st.caption('LAB 1 · Ćwiczenia 41–60 · Python → wyniki → interpretacja')

with st.sidebar:
    st.header('Laboratorium')
    number=st.selectbox('Wybierz ćwiczenie',list(BY_NUMBER),format_func=lambda n:f'{n}. {BY_NUMBER[n]["title"]}')
    st.divider()
    st.subheader('Dane')
    source=st.radio('Źródło danych', ['UCI — dane rzeczywiste','Plik CSV','Demo — dane syntetyczne'],index=0)
    uploaded=st.file_uploader('Wgraj bank-full.csv',type=['csv']) if source=='Plik CSV' else None
    st.caption('Dane UCI Bank Marketing: historyczne kontakty portugalskiego banku. Rekord nie musi oznaczać unikalnego klienta.')
    st.divider()
    st.caption('Ćwiczenia odwzorowano z notebooka LAB 1. Kod edytuje osoba rozwiązująca zadanie; aplikacja sprawdza jego zgodność z dozwolonymi wariantami i wykonuje obliczenia bez uruchamiania dowolnych instrukcji użytkownika.')
    st.divider()
    st.subheader('Raport z odpowiedziami')
    student=st.session_state['student_details']
    if 'student_name_input' not in st.session_state:
        st.session_state['student_name_input']=student.get('name','')
    if 'student_group_input' not in st.session_state:
        st.session_state['student_group_input']=student.get('group','')
    st.text_input('Imię i nazwisko',key='student_name_input',on_change=student_field,args=('name','student_name_input'))
    st.text_input('Grupa / numer grupy',key='student_group_input',on_change=student_field,args=('group','student_group_input'))
    # Sync metadata on each rerun, not only on blur.
    student['name']=st.session_state['student_name_input']
    student['group']=st.session_state['student_group_input']
    answers_done=sum(bool(r.get('answer','').strip()) for r in st.session_state['portfolio'].values())
    runs_done=sum(bool(r.get('run_mode')) for r in st.session_state['portfolio'].values())
    st.progress(min(answers_done/60,1.),text=f'Odpowiedzi: {answers_done}/60 · Uruchomienia: {runs_done}/60')
    st.info('Odpowiedzi i kod zapisują się automatycznie przy zmianie zadania w bieżącej sesji. Aby zachować je po zamknięciu karty, pobierz postępy JSON. Raport DOCX możesz pobrać w dowolnym momencie.')
    st.download_button('📄 Pobierz raport DOCX',
        data=build_docx_report(EXERCISES,student,st.session_state['portfolio'],st.session_state.get('last_source','nie określono')),
        file_name='LAB1_odpowiedzi_41-60.docx',mime='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        use_container_width=True,key='download_docx_sidebar')
    st.download_button('💾 Zapisz postępy (.json)',
        data=json.dumps(build_progress_payload(),ensure_ascii=False,indent=2).encode('utf-8'),
        file_name='LAB1_postepy.json',mime='application/json',use_container_width=True,key='download_progress')
    with st.expander('Przywróć postępy z pliku'):
        backup=st.file_uploader('Wybierz zapisany LAB1_postepy.json',type='json',key='backup_uploader')
        st.button('Wczytaj zapisane postępy',disabled=backup is None,key='restore_progress',
                  on_click=restore_progress_callback)
        if st.session_state.get('restore_message')=='success':
            st.success('Postępy zostały przywrócone. Możesz kontynuować ćwiczenia.')
        elif st.session_state.get('restore_message')=='error':
            st.error('Nie można odczytać tego pliku. Użyj kopii postępów zapisanej z tej aplikacji.')

if source=='UCI — dane rzeczywiste':
    try:
        data=fetch_uci()
        st.success(f'Wczytano rzeczywiste dane UCI: {len(data):,} rekordów.')
    except Exception:
        st.error('Nie udało się teraz pobrać danych UCI. Wybierz „Plik CSV” (bank-full.csv) lub jawnie oznaczone dane demonstracyjne.')
        st.stop()
elif source=='Plik CSV':
    if uploaded is None:
        st.info('Prześlij plik bank-full.csv. Dane nie są nigdzie wysyłane poza aplikację.')
        st.stop()
    try:
        data=pd.read_csv(uploaded,sep=';')
        if len(data.columns)==1:
            uploaded.seek(0);data=pd.read_csv(uploaded)
    except Exception as e:
        st.error(f'Nie udało się odczytać CSV: {e}');st.stop()
else:
    data=sample_data()
    st.warning('TRYB DEMO: wyniki pochodzą z danych syntetycznych, a nie z rzeczywistej kampanii bankowej.')

missing=REQUIRED-set(data.columns)
if missing:
    st.error(f'Plik nie ma wymaganych kolumn: {", ".join(sorted(missing))}')
    st.stop()

st.session_state['last_source']=source
exercise=BY_NUMBER[number]
st.markdown(f'## {number}. {exercise["title"]}')
st.info(f'**Cel analizy:** {exercise["goal"]}')

# Callbacks run before widgets instantiate; never mutate text_area key after creation.
def reset_code(editor_key, initial_code, result_key, number, variant_id):
    # Ace uses a new widget identity after reset, instead of mutating an existing widget.
    st.session_state[f'{editor_key}_revision'] = st.session_state.get(f'{editor_key}_revision', 0) + 1
    st.session_state[f'{editor_key}_draft'] = initial_code
    st.session_state.pop(result_key, None)
    record=st.session_state['portfolio'].setdefault(f'{number}_{variant_id}',{})
    record['code']=initial_code
    for name in ('run_mode','rows','summary','data_source'):
        record.pop(name,None)

left,right=st.columns([1.06,1],gap='large')
with left:
    st.markdown('### 1 · Python: ćwicz i modyfikuj')
    task=st.radio('Wybierz zadanie',exercise['variants'],
        format_func=lambda v:f'{v["label"]} ({v["level"]})',
        key=f'task_{number}')
    selected=task['id']
    result_key=f'result_{number}_{selected}'
    st.markdown('**Twoje zadanie:** '+task['instruction'])
    editor_key=f'editor_{number}_{selected}'
    # Keep one draft per exercise and difficulty level. Legacy text-area keys migrate here.
    draft_key=f'{editor_key}_draft'
    if not isinstance(st.session_state.get(draft_key),str) or not st.session_state[draft_key].strip():
        stored=st.session_state['portfolio'].get(f'{number}_{selected}',{}).get('code')
        legacy=st.session_state.get(editor_key)
        st.session_state[draft_key]=(stored if isinstance(stored,str) and stored.strip()
                    else legacy if isinstance(legacy,str) and legacy.strip() else exercise['code'])
    st.caption('Kolorowy edytor Pythona: składnia, numeracja wierszy, wcięcia i zawijanie długich linii.')
    editor_mode=st.selectbox('Kolory edytora', ['Jasny','Ciemny'],
        index=0, key=f'editor_mode_{number}',help='Przełącza tylko wygląd edytora kodu.')
    code=st_ace(
        value=st.session_state[draft_key], language='python',
        theme='github' if editor_mode=='Jasny' else 'monokai',
        font_size=15, tab_size=4, show_gutter=True, show_print_margin=False,
        wrap=True, auto_update=True, height=340,
        key=f'{editor_key}_ace_{st.session_state.get(f"{editor_key}_revision",0)}_{editor_mode}'
    )
    if not isinstance(code,str):
        code=st.session_state[draft_key]
    st.session_state[draft_key]=code
    record=st.session_state['portfolio'].setdefault(f'{number}_{selected}',{})
    if record.get('code')!=code:
        record['code']=code
        if record.get('run_mode') and match_variant(code,exercise)!=record['run_mode']:
            for field in ('run_mode','rows','summary','data_source'):
                record.pop(field,None)
    buttons=st.columns(2)
    run=buttons[0].button('▶ Sprawdź i uruchom',type='primary',use_container_width=True,key=f'run_{number}_{selected}')
    buttons[1].button('↺ Przywróć kod',use_container_width=True,
        key=f'reset_{number}_{selected}',
        on_click=reset_code,args=(editor_key,exercise['code'],result_key,number,selected))
    with st.expander('💡 Pokaż przykładową poprawną modyfikację'):
        st.code(task['target_code'],language='python')
    with st.expander('🎨 Jak czytać kod? – krok po kroku', expanded=False):
        st.caption('Każdy krok odpowiada fragmentowi kodu w bieżącym ćwiczeniu.')
        for step_number, step in enumerate(exercise['guide'], 1):
            st.markdown(guide_card(step, step_number), unsafe_allow_html=True)
    with st.expander('🧩 Zmienne i wartości – tylko w tym zadaniu', expanded=False):
        st.caption('Pokazujemy wyłącznie pojęcia używane w aktualnym kodzie i wybranej modyfikacji.')
        for definition in terms_for_task(number, code, task['target_code']):
            st.markdown(f'**`{definition["key"]}` — {definition["name"]}** ({definition["kind"]})')
            st.write(definition['desc'])
            if definition.get('values'):
                st.markdown('Wartości: '+ ' · '.join(f'`{key}` = {val}' for key,val in definition['values'].items()))
        st.markdown(f'[Dokumentacja zbioru UCI Bank Marketing]({DATA_SOURCE_URL})')
    with st.expander('📖 Słowniczek pojęć – tylko dla wybranego zadania'):
        for keyword in glossary_for_task(number, selected, code, task['target_code']):
            st.markdown(glossary_card(keyword, GLOSSARY[keyword]), unsafe_allow_html=True)
        if number==60:
            st.info('Test A/B jest proponowanym eksperymentem, nie obliczeniem wykonywanym przez bieżący kod.')

with right:
    st.markdown('### 2 · Wyniki, wizualizacja i interpretacja')
    if run:
        matched=match_variant(code,exercise)
        if matched not in ('original', selected):
            st.warning('Kod nie jest jeszcze zgodny z wybranym zadaniem. Sprawdź polecenie albo rozwiń przykład rozwiązania. Dowolny kod użytkownika nie jest wykonywany na serwerze.')
            st.session_state.pop(result_key,None)
        else:
            st.session_state[result_key]=matched
            st.session_state['portfolio'].setdefault(f'{number}_{selected}',{})['run_mode']=matched
    mode=st.session_state.get(result_key)
    old_record=st.session_state['portfolio'].get(f'{number}_{selected}',{})
    if mode is None and old_record.get('run_mode'):
        # Recalculate deterministically when the source changes, instead of leaving an empty panel.
        previous=old_record['run_mode']
        if match_variant(code,exercise)==previous:
            mode=previous
            st.session_state[result_key]=mode
    if mode is None and match_variant(code,exercise)=='original':
        # Always present the baseline (particularly in Demo) on first entry.
        mode='original'
        st.session_state[result_key]=mode

    if mode is not None and match_variant(code,exercise)!=mode:
        st.info('Kod został zmieniony od ostatniego uruchomienia. Kliknij ponownie „Sprawdź i uruchom”.')
        st.session_state.pop(result_key,None)
        mode=None
    if mode is None:
        st.markdown('Uruchom kod wyjściowy lub zmień go zgodnie z poleceniem i kliknij **Sprawdź i uruchom**.')
    else:
        try:
            result,metric,kind=compute_for_variant(data,number,mode)
            entry=st.session_state['portfolio'].setdefault(f'{number}_{selected}',{})
            entry['run_mode']=mode
            entry['data_source']=source
            entry['rows']=result_export(result)
            entry['summary']=interpreted(result,metric,kind)
            st.caption('Wykonano: '+('wersję wyjściową' if mode=='original' else 'modyfikację z zadania'))
            if result.empty:
                st.warning('Żaden segment nie spełnia obecnych warunków na tym zbiorze. To poprawny wynik pusty – spróbuj zmniejszyć próg albo zmienić źródło danych.')
            view=clean_frame(result)
            st.dataframe(view,hide_index=True,use_container_width=True,height=min(335,75+34*max(2,len(result))))
            categories=category_explanations(view)
            with st.expander('🔤 Jak czytać nazwy w tabeli wyników?', expanded=bool(categories)):
                if categories:
                    for column, pairs in categories.items():
                        st.markdown(f'**Kolumna `{column}` — {len(pairs)} widocznych kategorii:**')
                        for raw, meaning in pairs:
                            st.markdown(f'• `{raw}` — {meaning}')
                else:
                    st.write('Tabela zawiera wartości liczbowe lub przedziały. Ich definicje znajdziesz po lewej w sekcji „Co oznaczają zmienne i kategorie”.')

            if number==56 and not result.empty:
                st.metric('Różnica konwersji',f'{result["różnica_pp"].iloc[0]:.2f} p.p.')
            # One consistent horizontal bar-chart design for EVERY exercise and variant.
            # Never switch chart orientation by label length or the number of segments.
            # Only the measured values/categories are updated after editing the code.
            st.markdown('**Wizualizacja wyników**')
            if not result.empty:
                chart_df=clean_frame(result)
                index_columns=result.index.nlevels
                if index_columns==1:
                    group_col=chart_df.columns[0]
                    chart_df['Segment']=chart_df[group_col].astype(str)
                else:
                    chart_df['Segment']=chart_df.iloc[:,:index_columns].astype(str).agg(' / '.join,axis=1)
                chart_df['Wartość']=pd.to_numeric(chart_df[metric],errors='coerce')
                if kind=='ratio':
                    chart_df['Wartość']=chart_df['Wartość']*100
                chart_df=chart_df.dropna(subset=['Wartość']).copy()
                if not chart_df.empty:
                    # Larger multi-index tables can have many combinations. Preserve
                    # a useful, legible plot and allow the complete table above.
                    max_bars=35
                    if len(chart_df)>max_bars:
                        chart_df=chart_df.nlargest(max_bars,'Wartość').copy()
                        st.caption(f'Wykres przedstawia {max_bars} najwyższych wartości; komplet {len(result)} grup znajduje się w tabeli powyżej.')
                    chart_df=chart_df.sort_values('Wartość',ascending=True)
                    suffix='%' if kind in ('percent','ratio') else ''
                    chart_df['Etykieta']=chart_df['Wartość'].map(
                        lambda value: f'{value:.1f}%' if suffix else f'{value:,.0f}'.replace(',',' '))
                    fig=px.bar(chart_df,x='Wartość',y='Segment',orientation='h',
                               text='Etykieta',custom_data=['Etykieta'])
                    fig.update_traces(marker_color='#4389BD',textposition='outside',
                                      texttemplate='%{text}',cliponaxis=False,
                                      hovertemplate='%{y}<br>Wartość: %{customdata[0]}<extra></extra>')
                    fig.update_layout(
                        xaxis_title=('Konwersja (%)' if kind in ('ratio','percent') else 'Liczba'),
                        yaxis_title='',height=min(1150,max(320,35*len(chart_df)+110)),
                        margin=dict(l=12,r=50,t=22,b=30),
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        autosize=True,showlegend=False,
                        font=dict(size=12))
                    fig.update_yaxes(automargin=True)
                    fig.update_xaxes(rangemode='tozero',automargin=True)
                    st.plotly_chart(fig,use_container_width=True,theme='streamlit',
                                    config={'displayModeBar':False,'responsive':True},
                                    key=f'chart_{number}_{selected}_{mode}_{source}')
                else:
                    st.info('Brak wartości liczbowych do przedstawienia na wykresie.')
            else:
                st.info('Brak grup spełniających warunki filtra — nie ma wartości do pokazania na wykresie.')
            st.caption(interpreted(result,metric,kind))
            if mode!='original':
                st.success('Modyfikacja została rozpoznana. Porównaj ją z kodem wyjściowym.')
                with st.expander('🔍 Porównaj z wersją wyjściową'):
                    baseline,bmetric,bkind=compute_for_variant(data,number,'original')
                    st.markdown('**Wynik przed zmianą**')
                    st.dataframe(clean_frame(baseline),hide_index=True,use_container_width=True,height=220)
                    st.markdown('**Interpretacja zmiany**')
                    st.write('Sprawdź, czy zmienił się podział grup, próg wyboru, czy jedynie kolejność rankingu. Porównaj liczebności i mianowniki.')
                    st.caption(interpreted(baseline,bmetric,bkind))
        except Exception as e:
            st.error('Nie udało się obliczyć wyników dla tych danych. '+str(e))
    st.markdown('#### 🔎 Zinterpretuj wynik')
    st.caption('Odpowiedź zapisuje się automatycznie w bieżącej sesji także po zmianie poziomu lub ćwiczenia.')
    st.markdown(task['question'])
    answer_key=f'answer_{number}_{selected}'
    if answer_key not in st.session_state:
        st.session_state[answer_key]=st.session_state['portfolio'].get(f'{number}_{selected}',{}).get('answer','')
    answer_text=st.text_area('Twoja interpretacja (zapis w tej sesji)',key=answer_key,height=130,
        on_change=save_answer,args=(number,selected,answer_key),
        placeholder='Napisz 2–3 zdania: co pokazują wyniki, co się zmieniło, jakie są ograniczenia?')
    st.session_state['portfolio'].setdefault(f'{number}_{selected}',{})['answer']=answer_text

    with st.expander('💡 Wskazówka interpretacyjna'):
        st.markdown(task['tip'])
    if st.session_state.get(answer_key):
        answer=f'Ćwiczenie {number}: {exercise["title"]}\n{task["label"]}\n\n'+st.session_state[answer_key]
        st.download_button('↓ Pobierz swoją interpretację (.txt)',data=answer,file_name=f'interpretacja_{number}_{selected}.txt',mime='text/plain')

st.divider()
if number == 60:
    st.subheader('📄 Raport końcowy do przesłania prowadzącej')
    st.write('Po wykonaniu zadań pobierz jeden plik DOCX zawierający kod, status uruchomienia, wyniki i Twoje interpretacje ze wszystkich ćwiczeń 41–60. Nie musisz pobierać 60 osobnych plików.')
    st.download_button('📄 Pobierz wszystkie odpowiedzi – DOCX',
        data=build_docx_report(EXERCISES,st.session_state['student_details'],st.session_state['portfolio'],source),
        file_name='LAB1_odpowiedzi_41-60.docx',mime='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        type='primary',use_container_width=True,key='download_docx_final')
    st.caption('Zapisz również postępy w pliku JSON, jeśli planujesz wrócić do ćwiczeń później. Odpowiedzi nie są wysyłane automatycznie do prowadzącej.')
with st.expander('O danych, metodzie i ograniczeniach'):
    st.markdown('''UCI Bank Marketing opisuje historyczne telemarketingowe kontakty portugalskiego banku. Jednostką wiersza jest rekord kampanii, niekoniecznie unikatowy klient. Wykresy i tabele służą do opisu zależności, a nie automatycznego wykazywania przyczynowości. Kategoria `unknown` nie oznacza braku sukcesu. Czas rozmowy (`duration`) jest informacją dostępną dopiero w trakcie lub po kontakcie, więc nie nadaje się jako cecha znana przed rozpoczęciem rozmowy. W trybie demonstracyjnym dane są **syntetyczne**.''')

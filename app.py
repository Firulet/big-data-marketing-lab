"""Big Data w marketingu - LAB 1, zadania 41-60.
Streamlit app: editable code, trusted parameter exercise execution, data visualization and interpretation.
"""
import json
from io import BytesIO
from pathlib import Path
import urllib.request
import zipfile

import pandas as pd
import streamlit as st
import plotly.express as px
from engine import match_variant, compute_for_variant, interpreted

BASE=Path(__file__).parent
EXERCISES=json.loads((BASE/'exercises.json').read_text(encoding='utf-8'))
BY_NUMBER={x['number']:x for x in EXERCISES}

st.set_page_config(page_title='Big Data w marketingu | LAB 1',page_icon='📊',layout='wide',initial_sidebar_state='auto')
# Respect Streamlit's active Light/Dark/System theme. Avoid fixed light-only backgrounds.
st.markdown("""<style>
.block-container {max-width: 1540px; padding-top: 1.3rem; padding-bottom: 2rem;}
h1,h2,h3 {letter-spacing: -.02em; overflow-wrap: anywhere;}
[data-testid="stWidgetLabel"] {overflow-wrap: anywhere;}
textarea {font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace !important;
          font-size: 13px !important; line-height: 1.55 !important;}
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
  textarea {font-size: 14px !important;}
}
@media (max-width: 480px) {
  .block-container {padding-left: .6rem; padding-right: .6rem;}
  h1 {font-size:1.65rem !important;}
  h2 {font-size:1.35rem !important;}
  h3 {font-size:1.1rem !important;}
}
</style>""",unsafe_allow_html=True)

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
    n=3200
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
    logit=-2.6+.004*(duration-200)+.0001*balance+.4*(poutcome=='success')+.15*(job=='retired')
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

exercise=BY_NUMBER[number]
st.markdown(f'## {number}. {exercise["title"]}')
st.info(f'**Cel analizy:** {exercise["goal"]}')

# Callbacks run before widgets instantiate; never mutate text_area key after creation.
def reset_code(editor_key, initial_code, result_key):
    # Widget callbacks execute before the next render.
    st.session_state[editor_key] = initial_code
    st.session_state.pop(result_key, None)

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
    # Migration / recovery: older deployments could save an empty string in this key.
    # Set the value BEFORE st.text_area is created, never after instantiation.
    if not isinstance(st.session_state.get(editor_key), str) or not st.session_state[editor_key].strip():
        st.session_state[editor_key] = exercise['code']
    code=st.text_area('Edytuj kod Python',key=editor_key,height=270,
                      help='Edytuj kod. Po zmianie użyj „Sprawdź i uruchom”. Kod wykonują tylko sprawdzone warianty ćwiczeń.')
    buttons=st.columns(2)
    run=buttons[0].button('▶ Sprawdź i uruchom',type='primary',use_container_width=True,key=f'run_{number}_{selected}')
    buttons[1].button('↺ Przywróć kod',use_container_width=True,
        key=f'reset_{number}_{selected}',
        on_click=reset_code,args=(editor_key,exercise['code'],result_key))
    with st.expander('💡 Pokaż przykładową poprawną modyfikację'):
        st.code(task['target_code'],language='python')
    with st.expander('📘 Jak czytać kod? – krok po kroku'):
        for step in exercise['guide']:
            st.markdown(f'• {step}')
    with st.expander('📖 Mini-słownik',expanded=False):
        st.markdown("""**`df`** — tabela danych (DataFrame).  
**`groupby()`** — podział na grupy.  
**`agg()`** — zbiorcze obliczenia.  
**`size`** — liczba kontaktów/rekordów.  
**`sum`** — liczba zapisów dla wartości 0–1.  
**`mean`** — proporcja zapisów dla wartości 0–1.  
**`lambda`** — krótka funkcja.  
**`pd.cut()`** — przedziały liczbowe.  
**`pd.qcut()`** — grupy kwantylowe.  
**`rank()`** — rangi.  
**`sort_values()`** — sortowanie.  
**`query()`** — filtrowanie tabeli wyników.  
**`nlargest()`** — wybór najwyższych wartości.  
**`head()`** — pierwsze wiersze.  
**`&`** — logiczne „i”.""")

with right:
    st.markdown('### 2 · Wyniki, wizualizacja i interpretacja')
    if run:
        matched=match_variant(code,exercise)
        if matched not in ('original', selected):
            st.warning('Kod nie jest jeszcze zgodny z wybranym zadaniem. Sprawdź polecenie albo rozwiń przykład rozwiązania. Dowolny kod użytkownika nie jest wykonywany na serwerze.')
            st.session_state.pop(result_key,None)
        else:
            st.session_state[result_key]=matched
    mode=st.session_state.get(result_key)
    if mode is not None and match_variant(code,exercise)!=mode:
        st.info('Kod został zmieniony od ostatniego uruchomienia. Kliknij ponownie „Sprawdź i uruchom”.')
        st.session_state.pop(result_key,None)
        mode=None
    if mode is None:
        st.markdown('Uruchom kod wyjściowy lub zmień go zgodnie z poleceniem i kliknij **Sprawdź i uruchom**.')
    else:
        try:
            result,metric,kind=compute_for_variant(data,number,mode)
            st.caption('Wykonano: '+('wersję wyjściową' if mode=='original' else 'modyfikację z zadania'))
            st.dataframe(result.reset_index(),hide_index=True,use_container_width=True,height=min(335,75+34*max(2,len(result))))
            if number==56 and not result.empty:
                st.metric('Różnica konwersji',f'{result["różnica_pp"].iloc[0]:.2f} p.p.')
            if not result.empty and len(result)<100:
                chart_df=result.reset_index()
                index_columns=result.index.nlevels
                if index_columns==1:
                    x=chart_df.columns[0]
                else:
                    x='Segment'
                    chart_df[x]=chart_df.iloc[:,:index_columns].astype(str).agg(' / '.join,axis=1)
                vals=chart_df[metric]
                if kind=='ratio':
                    chart_df['Konwersja (%)']=vals*100; y='Konwersja (%)'
                else:y=metric
                # Horizontal bars keep long category names legible on phones.
                horizontal = len(chart_df) > 5 or any(len(str(v))>13 for v in chart_df[x])
                if horizontal:
                    chart_df=chart_df.sort_values(y,ascending=True)
                    fig=px.bar(chart_df,x=y,y=x,orientation='h',
                               text=y if kind!='count' else None)
                    fig.update_layout(xaxis_title=('Konwersja (%)' if kind!='count' else 'Liczba'),
                                      yaxis_title='',height=min(790,max(320,35*len(chart_df)+110)))
                    fig.update_yaxes(automargin=True)
                else:
                    fig=px.bar(chart_df,x=x,y=y,
                               text=y if kind!='count' else None)
                    fig.update_layout(xaxis_title='',
                                      yaxis_title=('Konwersja (%)' if kind!='count' else 'Liczba'),
                                      height=345)
                    fig.update_xaxes(automargin=True)
                fig.update_traces(texttemplate='%{text:.1f}' if kind!='count' else '%{text}',
                                  textposition='outside',cliponaxis=False)
                fig.update_layout(margin=dict(l=12,r=22,t=30,b=20),
                                  paper_bgcolor='rgba(0,0,0,0)',
                                  plot_bgcolor='rgba(0,0,0,0)',
                                  autosize=True)
                st.plotly_chart(fig,use_container_width=True,theme='streamlit',
                                config={'displayModeBar':False,'responsive':True})
            st.caption(interpreted(result,metric,kind))
            if mode!='original':
                st.success('Modyfikacja została rozpoznana. Porównaj ją z kodem wyjściowym.')
                with st.expander('🔍 Porównaj z wersją wyjściową'):
                    baseline,bmetric,bkind=compute_for_variant(data,number,'original')
                    st.markdown('**Wynik przed zmianą**')
                    st.dataframe(baseline.reset_index(),hide_index=True,use_container_width=True,height=220)
                    st.markdown('**Interpretacja zmiany**')
                    st.write('Sprawdź, czy zmienił się podział grup, próg wyboru, czy jedynie kolejność rankingu. Porównaj liczebności i mianowniki.')
                    st.caption(interpreted(baseline,bmetric,bkind))
        except Exception as e:
            st.error('Nie udało się obliczyć wyników dla tych danych. '+str(e))
    st.markdown('#### 🔎 Zinterpretuj wynik')
    st.markdown(task['question'])
    answer_key=f'answer_{number}_{selected}'
    st.text_area('Twoja interpretacja (zapis w tej sesji)',key=answer_key,height=130,placeholder='Napisz 2–3 zdania: co pokazują wyniki, co się zmieniło, jakie są ograniczenia?')
    with st.expander('💡 Wskazówka interpretacyjna'):
        st.markdown(task['tip'])
    if st.session_state.get(answer_key):
        answer=f'Ćwiczenie {number}: {exercise["title"]}\n{task["label"]}\n\n'+st.session_state[answer_key]
        st.download_button('↓ Pobierz swoją interpretację (.txt)',data=answer,file_name=f'interpretacja_{number}_{selected}.txt',mime='text/plain')

st.divider()
with st.expander('O danych, metodzie i ograniczeniach'):
    st.markdown('''UCI Bank Marketing opisuje historyczne telemarketingowe kontakty portugalskiego banku. Jednostką wiersza jest rekord kampanii, niekoniecznie unikatowy klient. Wykresy i tabele służą do opisu zależności, a nie automatycznego wykazywania przyczynowości. Kategoria `unknown` nie oznacza braku sukcesu. Czas rozmowy (`duration`) jest informacją dostępną dopiero w trakcie lub po kontakcie, więc nie nadaje się jako cecha znana przed rozpoczęciem rozmowy. W trybie demonstracyjnym dane są **syntetyczne**.''')

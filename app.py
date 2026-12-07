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
from engine import variant_of, compute, interpreted

BASE=Path(__file__).parent
EXERCISES=json.loads((BASE/'exercises.json').read_text(encoding='utf-8'))
BY_NUMBER={x['number']:x for x in EXERCISES}

st.set_page_config(page_title='Big Data w marketingu | LAB 1',page_icon='📊',layout='wide',initial_sidebar_state='expanded')
st.markdown('''<style>
.block-container {max-width: 1540px; padding-top: 1.4rem;}
h1,h2,h3 {letter-spacing:-.02em;}
.stApp {background:#f8fafc;}
[data-testid="stSidebar"] {background:#edf4fa;}
[data-testid="stMetric"] {background:#eef6fb;padding:12px;border-radius:12px;}
textarea {font-family: ui-monospace, SFMono-Regular, Consolas, monospace !important;font-size:13px !important;line-height:1.55!important;}
</style>''',unsafe_allow_html=True)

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

left,right=st.columns([1.04,1],gap='large')
key=f'editor_{number}'
if key not in st.session_state:
    st.session_state[key]=exercise['code']

with left:
    st.markdown('### 1 · Kod Pythona')
    st.markdown(f'**Twoje zadanie:** {exercise["change"]}')
    code=st.text_area('Edytuj kod',key=key,height=265,label_visibility='collapsed')
    controls=st.columns(2)
    run=controls[0].button('▶ Sprawdź i uruchom',type='primary',use_container_width=True)
    if controls[1].button('↺ Przywróć kod',use_container_width=True):
        st.session_state[key]=exercise['code'];st.rerun()
    with st.expander('📘 Jak czytać kod? – krok po kroku',expanded=False):
        for step in exercise['guide']:
            st.markdown(f'• {step}')
    with st.expander('📖 Mini-słownik',expanded=False):
        st.markdown('''**`df`** — tabela danych (DataFrame).  
**`groupby()`** — podział na grupy.  
**`agg()`** — zbiorcze obliczenia.  
**`size`** — liczba kontaktów/rekordów.  
**`sum`** — liczba zapisów dla wartości 0–1.  
**`mean`** — udział zapisów dla wartości 0–1.  
**`lambda`** — krótka funkcja.  
**`pd.cut()`** — przedziały liczbowe.  
**`pd.qcut()`** — grupy kwantylowe.  
**`sort_values()`** — sortowanie.  
**`nlargest()`** — wybór najwyższych wartości.  
**`&`** — logiczne „i”.''')

with right:
    st.markdown('### 2 · Wyniki i interpretacja')
    if run:
        mode=variant_of(code,exercise)
        if mode is None:
            st.warning('Ten tryb bezpiecznego laboratorium obsługuje oryginalny kod i zmianę wskazaną w poleceniu. Sprawdź nazwy kolumn, parametry i składnię. Inne skrypty nie są wykonywane na serwerze.')
            st.session_state.pop(f'result_{number}',None)
        else:
            st.session_state[f'result_{number}']=mode
    mode=st.session_state.get(f'result_{number}')
    if mode is None:
        st.markdown('Wprowadź zmianę w kodzie i kliknij **Sprawdź i uruchom**, aby zobaczyć dane.')
    else:
        if variant_of(code,exercise)!=mode:
            st.info('Kod został zmieniony od ostatniego uruchomienia. Kliknij ponownie „Sprawdź i uruchom”.')
        try:
            result,metric,kind=compute(data,number,mode=='modified')
            st.caption('Tryb: '+('po zmianie kodu' if mode=='modified' else 'kod początkowy'))
            st.dataframe(result.reset_index(),hide_index=True,use_container_width=True,height=min(330,80+35*max(2,len(result))))
            if number==56 and not result.empty:
                st.metric('Różnica konwersji',f'{result["różnica_pp"].iloc[0]:.2f} p.p.')
            if not result.empty:
                chart_df=result.reset_index()
                x=chart_df.columns[0]
                vals=chart_df[metric]
                if kind=='ratio':chart_df['konwersja (%)']=vals*100; y='konwersja (%)'
                else:y=metric
                fig=px.bar(chart_df,x=x,y=y,color_discrete_sequence=['#147eac'],text_auto='.1f' if kind!='count' else True)
                fig.update_layout(height=310,margin=dict(l=12,r=12,t=25,b=15),xaxis_title='',yaxis_title=('Konwersja (%)' if kind!='count' else 'Liczba'),paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)')
                st.plotly_chart(fig,use_container_width=True)
                st.caption(interpreted(result,metric,kind))
                if mode=='modified':
                    st.success('Zastosowano zmianę z polecenia. Zwróć uwagę, co zmieniło się względem wersji początkowej.')
        except Exception as e:
            st.error('Nie udało się obliczyć wyników dla tych danych. '+str(e))

    st.markdown('#### 🔎 Zinterpretuj wynik')
    st.markdown(exercise['question'])
    st.text_area('Twoja interpretacja (zapis w tej sesji)',key=f'answer_{number}',height=120,placeholder='Napisz 2–3 zdania: co pokazują wyniki, co się zmieniło, jakie są ograniczenia?')
    with st.expander('💡 Wskazówka interpretacyjna'):
        st.markdown(exercise['tip'])
    if st.session_state.get(f'answer_{number}'):
        answer=f'Ćwiczenie {number}: {exercise["title"]}\n\n'+st.session_state[f'answer_{number}']
        st.download_button('↓ Pobierz swoją interpretację (.txt)',data=answer,file_name=f'interpretacja_{number}.txt',mime='text/plain')

st.divider()
with st.expander('O danych, metodzie i ograniczeniach'):
    st.markdown('''UCI Bank Marketing opisuje historyczne telemarketingowe kontakty portugalskiego banku. Jednostką wiersza jest rekord kampanii, niekoniecznie unikatowy klient. Wykresy i tabele służą do opisu zależności, a nie automatycznego wykazywania przyczynowości. Kategoria `unknown` nie oznacza braku sukcesu. Czas rozmowy (`duration`) jest informacją dostępną dopiero w trakcie lub po kontakcie, więc nie nadaje się jako cecha znana przed rozpoczęciem rozmowy. W trybie demonstracyjnym dane są **syntetyczne**.''')

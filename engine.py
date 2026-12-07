"""Trusted computations corresponding to LAB 1 exercises 41–60.
No code typed by visitors is ever evaluated or executed.
"""
import ast
import pandas as pd


def same_ast(a,b):
    try:
        return ast.dump(ast.parse(a),include_attributes=False)==ast.dump(ast.parse(b),include_attributes=False)
    except (SyntaxError,ValueError):
        return False


def variant_of(code, exercise):
    if same_ast(code,exercise['code']):
        return 'original'
    if same_ast(code,exercise['changed']):
        return 'modified'
    return None


def compute(data, number, modified=False):
    df=data.copy()
    df['konwersja']=(df['y']=='yes').astype(int)
    m=modified
    if number==41:
        t=df.groupby('job')['konwersja'].agg(n='size',zapisy='sum',procent=lambda x:round(100*x.mean(),1));return t.sort_values('n' if m else 'procent',ascending=False), 'procent','percent'
    if number==42:
        return df.groupby('marital' if m else 'education')['konwersja'].agg(n='size',procent=lambda x:round(100*x.mean(),1)), 'procent','percent'
    if number==43:
        df['grupa_wieku']=pd.cut(df['age'],[0,34 if m else 29,44,59,120]);return df.groupby('grupa_wieku',observed=True)['konwersja'].agg(['size','mean']), 'mean','ratio'
    if number==44:
        return df.groupby('housing' if m else 'marital')['konwersja'].agg(['size','mean']), 'mean','ratio'
    if number==45:
        return df.groupby('loan' if m else 'housing')['konwersja'].agg(['size','mean']), 'mean','ratio'
    if number==46:
        return df.groupby('month' if m else 'contact')['konwersja'].agg(['size','mean']), 'mean','ratio'
    if number==47:
        k=5 if m else 4;df['saldo_grupa']=pd.qcut(df['balance'].rank(method='first'),k,labels=[f'Q{i}' for i in range(1,k+1)]);return df.groupby('saldo_grupa',observed=True)['konwersja'].agg(['size','mean']), 'mean','ratio'
    if number==48:
        return df.groupby('contact' if m else 'poutcome')['konwersja'].agg(['size','mean']), 'mean','ratio'
    if number==49:
        return df[df['campaign'] <= (10 if m else 6)].groupby('campaign')['konwersja'].agg(['size','mean']), 'mean','ratio'
    if number==50:
        df['czas_grupa']=pd.cut(df['duration'],bins=[-1,90 if m else 60,180,360,10000],labels=['0-90' if m else '0-60','91-180' if m else '61-180','181-360','361+']);return df.groupby('czas_grupa',observed=True)['konwersja'].agg(['size','mean']), 'mean','ratio'
    if number==51:
        return df.groupby('education' if m else 'job')['konwersja'].agg(liczba='size',zapisy='sum',procent=lambda x:round(100*x.mean(),1)), 'procent','percent'
    if number==52:
        t=df.groupby('job')['konwersja'].agg(liczba='size',procent='mean');return t[t['liczba'] >= (2000 if m else 1000)].sort_values('procent',ascending=False),'procent','ratio'
    if number==53:
        t=df.groupby('education').size().nlargest(2 if m else 3).to_frame('liczba');return t,'liczba','count'
    if number==54:
        t=df.groupby('month' if m else 'job')['konwersja'].sum().sort_values(ascending=False).to_frame('zapisy');return t,'zapisy','count'
    if number==55:
        t=df.groupby('education')['konwersja'].agg(liczba='size',odsetek='mean');return t[t['odsetek']>(0.15 if m else 0.12)],'odsetek','ratio'
    if number==56:
        s=df.groupby('loan' if m else 'housing')['konwersja'].mean()*100
        t=s.to_frame('konwersja_pct');t['różnica_pp']=round(s.max()-s.min(),2);return t,'konwersja_pct','percent'
    if number==57:
        d=df[(df['age'] >= (45 if m else 30)) & (df['age'] <= (59 if m else 44))]; rate=round(100*d['konwersja'].mean(),1) if len(d) else float('nan');return pd.DataFrame({'liczba':[len(d)],'konwersja_pct':[rate]},index=['wybrana grupa']),'konwersja_pct','percent'
    if number==58:
        t=df.groupby('education' if m else 'job')['konwersja'].mean().mul(100).sort_values(ascending=False).to_frame('konwersja_pct');return t,'konwersja_pct','percent'
    if number==59:
        return df.groupby('poutcome' if m else 'contact')['konwersja'].agg(rekordy='size',zapisy='sum',procent=lambda x:round(100*x.mean(),2)),'procent','percent'
    if number==60:
        t=df.groupby('job' if m else 'education')['konwersja'].agg(liczba='size',procent=lambda x:round(100*x.mean(),1));return t.sort_values('procent',ascending=False),'procent','percent'
    raise ValueError(f'Nieznane ćwiczenie: {number}')


def interpreted(result, metric, kind):
    if result.empty:
        return 'Żadna grupa nie spełnia warunków filtra. Nie oznacza to zerowej konwersji.'
    values=result[metric].dropna()
    if values.empty:
        return 'Brak wystarczających danych do obliczenia wskaźnika.'
    lead=values.idxmax();value=float(values.max())
    fmt=(f'{value*100:.1f}%' if kind=='ratio' else f'{value:.1f}%' if kind=='percent' else f'{value:,.0f}')
    return f'Najwyższy wynik: {lead} ({fmt}). Sprawdź również liczebność grupy i ograniczenia interpretacji.'

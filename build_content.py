import json,re,html
from bs4 import BeautifulSoup
from pathlib import Path
source=Path('/mnt/data/Big_Data_w_marketingu_LAB1_zadania_41-60_kolorowe(1).ipynb')
nb=json.loads(source.read_text())
variants={
41: (".sort_values('procent',ascending=False)",".sort_values('n',ascending=False)"),
42:("groupby('education')","groupby('marital')"),
43:("[0,29,44,59,120]","[0,34,44,59,120]"),
44:("groupby('marital')","groupby('housing')"),
45:("groupby('housing')","groupby('loan')"),
46:("groupby('contact')","groupby('month')"),
47:("4, labels=['Q1','Q2','Q3','Q4']","5, labels=['Q1','Q2','Q3','Q4','Q5']"),
48:("groupby('poutcome')","groupby('contact')"),
49:("['campaign']<=6","['campaign']<=10"),
50:("bins=[-1,60,180,360,10000], labels=['0-60','61-180'","bins=[-1,90,180,360,10000], labels=['0-90','91-180'"),
51:("groupby('job')","groupby('education')"),
52:("['liczba']>=1000","['liczba']>=2000"),
53:("nlargest(3)","nlargest(2)"),
54:("groupby('job')","groupby('month')"),
55:("['odsetek']>0.12","['odsetek']>0.15"),
56:("groupby('housing')","groupby('loan')"),
57:("['age'] >= 30) & (df['age'] <= 44","['age'] >= 45) & (df['age'] <= 59"),
58:("groupby('job')","groupby('education')"),
59:("groupby('contact')","groupby('poutcome')"),
60:("groupby('education')","groupby('job')"),
}
items=[]
for i in range(len(nb['cells'])):
 src=''.join(nb['cells'][i].get('source',[]));m=re.search(r'ĆWICZENIE\s+(4[1-9]|5[0-9]|60)\b',src)
 if not m or nb['cells'][i]['cell_type']!='markdown':continue
 number=int(m.group(1));body=BeautifulSoup(src,'html.parser')
 chunks=body.get_text('\n',strip=True)
 def chunk(begin,end):
  x=chunks.split(begin,1)
  return x[1].split(end,1)[0].strip().replace('\n',' ') if len(x)>1 else ''
 title=next((x for x in chunks.split('\n') if x and not x.startswith(('BIG DATA','🎯','✏️','🔍','💡','CO ANALIZUJEMY','ZMIEŃ','ZINTERPRETUJ','WSKAZÓWKA'))),f'Ćwiczenie {number}')
 goal=chunk('CO ANALIZUJEMY I PO CO?','ZMIEŃ W KODZIE')
 change=chunk('ZMIEŃ W KODZIE','ZINTERPRETUJ')
 question=chunk('ZINTERPRETUJ','WSKAZÓWKA SOCJOLOGICZNA')
 tip=chunk('WSKAZÓWKA SOCJOLOGICZNA','') if False else chunks.split('WSKAZÓWKA SOCJOLOGICZNA',1)[-1].strip().replace('\n',' ')
 guide=BeautifulSoup(''.join(nb['cells'][i+1]['source']),'html.parser')
 steps=[li.get_text(' ',strip=True) for li in guide.find_all('li')]
 code=''.join(nb['cells'][i+2]['source']);code='\n'.join(x for x in code.splitlines() if not x.startswith('# Korzystamy') and not x.startswith('# Jeżeli'))
 old,new=variants[number];assert old in code,(number,old)
 changed=code.replace(old,new,1)
 import ast
 try:ast.parse(code);ast.parse(changed)
 except Exception as e:raise Exception((number,str(e)))
 items.append({'number':number,'title':title,'goal':goal,'change':change,'question':question,'tip':tip,'guide':steps,'code':code,'changed':changed})
assert len(items)==20,len(items)
Path('/mnt/data/marketing_lab_app/exercises.json').write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding='utf-8')
print('created',len(items))
for o in items:print(o['number'],o['title'])

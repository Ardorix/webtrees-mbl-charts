# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
import sys
P={} ; F={}
def ind(x,name,sex,b=None,d=None,bp=None,dp=None,living=False):
    P[x]=dict(name=name,sex=sex,b=b,d=d,bp=bp,dp=dp,living=living,famc=[],fams=[])
def fam(f,h,w,kids,m=None):
    F[f]=dict(h=h,w=w,kids=kids,m=m)
    for k in kids: P[k]['famc'].append(f)
    if h: P[h]['fams'].append(f)
    if w: P[w]['fams'].append(f)
ind('I1','Walter E /Halvorsen/','M','1935',None,'Duluth, Minnesota, USA',None,living=True)
ind('I2','Marlene /Pemberton/','F',None,None,None,None,living=True)
ind('I3','Gordon R /Halvorsen/','M','1937',None,'Duluth, Minnesota, USA',None,living=True)
ind('I4','Dennis Wayne /Halvorsen/','M','1959','1966','St. Cloud, Minnesota, USA','St. Cloud, Minnesota, USA')
ind('I5','Stuart A /Halvorsen/','M','1962',None,None,None,living=True)
ind('I6','Harold N /Halvorsen/','M','4 SEP 1905','1981','Duluth, Minnesota, USA','Superior, Wisconsin, USA')
ind('I7','Agnes Louise /Whitford/','F','1908','1989','Duluth, Minnesota, USA','Duluth, Minnesota, USA')
ind('I8','Frederick Otto /Halvorsen/','M','1871','1944','Bergen, Norway','Duluth, Minnesota, USA')
ind('I9','Ida Belle /Ashby/','F','1876','1958','Eau Claire, Wisconsin, USA',None)
ind('I10','Bartholomew /Whitford/','M','1869','1948','Exeter, Devon, England','Duluth, Minnesota, USA')
ind('I11','Honora /Dunleavy/','F','1878','1963','Halifax, Nova Scotia, Canada','Duluth, Minnesota, USA')
ind('I12','James /Whitford/','M','1837','1903','Crediton, Devon, England',None)
ind('I13','Mary /Kinsella/','F','1840','1917','Exeter, Devon, England',None)
ind('I14','Eamon J /Whitford/','M','1808','1879','Exeter, Devon, England',None)
ind('I15','Johanna /Tierney/','F','1813','1858','Exeter, Devon, England',None)
ind('I16','Bartholomew /Whitford/','M','1771','1846','Exeter, Devon, England',None)
ind('I17','Ellen /O\'Rourke/','F','1779','1832','Exeter, Devon, England',None)
ind('I18','William /Tierney/','M',None,'ABT 1845',None,None)
ind('I19','Ellen /O\'Malley/','F',None,'ABT 1851',None,None)
ind('I20','Patrick /Dunleavy/','M','1844','1911','Halifax, Nova Scotia, Canada',None)
ind('I21','Margaret /Garrity/','F','1849','1925','Halifax, Nova Scotia, Canada',None)
ind('I22','Joseph /Halvorsen/','M','1838','1902','Bergen, Norway','Duluth, Minnesota, USA')
ind('I23','Catherine /Vogel/','F','1842','1911','Bremen, Germany',None)
ind('I24','Thomas /Whitford/','M','1911','1986','Duluth, Minnesota, USA',None)
ind('I25','Helen /Whitford/','F','1914','2003','Duluth, Minnesota, USA',None)
ind('I26','Susan /Halvorsen/','F','1940',None,None,None,living=True)
ind('I27','Barbara /Lindqvist/','F','1939',None,None,None,living=True)
ind('I28','Michael /Halvorsen/','M','1964',None,None,None,living=True)
ind('I29','Dorothy /Prescott/','F','1945',None,None,None,living=True)
ind('I30','Grace /Halvorsen/','F','1972',None,None,None,living=True)
ind('I31','John /Kowal/','M','1938','1999','Minneapolis, Minnesota, USA',None)
ind('I32','Ellen /Bramwell/','F','1941',None,None,None,living=True)
ind('I33','Robert /Halvorsen/','M','1902','1977','Duluth, Minnesota, USA',None)
ind('I34','Alice /Delaney/','F','1906','1990',None,None)
ind('I35','James /Halvorsen/','M','1930',None,None,None,living=True)
ind('I36','Carol /Halvorsen/','F','1933',None,None,None,living=True)
ind('I37','Rose /Quinlan/','F','1913','2006',None,None)
ind('I38','Patrick /Whitford/','M','1940',None,None,None,living=True)
ind('I39','Michael /Whitford/','M','1864','1933','Exeter, Devon, England',None)
ind('I40','Bridget /Whitford/','F','1866','1944','Exeter, Devon, England',None)
ind('I41','Denis /Whitford/','M','1871','1952','Exeter, Devon, England',None)
ind('I42','Hannah /Whitford/','F','1874','1960','Exeter, Devon, England',None)
ind('I43','Nora /Fennelly/','F','1868','1939',None,None)
ind('I44','Daniel /Whitford/','M','1896','1971',None,None)
fam('F1','I1','I2',['I4','I5'],'1958')
fam('F2','I6','I7',['I1','I3','I26'],'1932')
fam('F3','I8','I9',['I33','I6'])
fam('F14','I33','I34',['I35','I36'],'1928')
fam('F15','I24','I37',['I38'],'1937')
fam('F4','I10','I11',['I7','I24','I25'],'1902')
fam('F5','I12','I13',['I39','I40','I10','I41','I42'])
fam('F16','I39','I43',['I44'],'1891')
fam('F6','I14','I15',['I12'])
fam('F7','I16','I17',['I14'])
fam('F8','I18','I19',['I15'])
fam('F9','I20','I21',['I11'])
fam('F10','I22','I23',['I8'])
fam('F11','I3','I27',['I28'],'Y')   # married, date not recorded
fam('F12','I3','I29',['I30'],'1970')
fam('F13','I31','I32',['I28'])
ADOPT={('I28','F11'):'adopted',('I28','F13'):'birth'}
SOURCES={'I6','I7','I10','I11','I1'}
OCC={'I6':'Ore dock foreman','I10':'Stonemason','I8':'Fisherman','I12':'Shepherd','I14':'Thatcher','I1':'Pharmacist'}
o=['0 HEAD','1 SOUR TEST','1 GEDC','2 VERS 5.5.1','2 FORM LINEAGE-LINKED','1 CHAR UTF-8']
for x,p in P.items():
    o+= [f'0 @{x}@ INDI',f'1 NAME {p["name"]}',f'1 SEX {p["sex"]}']
    if p['b'] or p['bp']:
        o.append('1 BIRT')
        if p['b']: o.append(f'2 DATE {p["b"]}')
        if p['bp']: o.append(f'2 PLAC {p["bp"]}')
    if p['d'] or p['dp']:
        o.append('1 DEAT')
        if p['d']: o.append(f'2 DATE {p["d"]}')
        if p['dp']: o.append(f'2 PLAC {p["dp"]}')
    if x in OCC: o.append(f'1 OCCU {OCC[x]}')
    if x in SOURCES: o += ['1 SOUR @S1@', '2 PAGE Birth register']
    for f in p['famc']:
        o.append(f'1 FAMC @{f}@')
        if (x,f) in ADOPT: o.append(f'2 PEDI {ADOPT[(x,f)]}')
    for f in p['fams']: o.append(f'1 FAMS @{f}@')
for f,v in F.items():
    o.append(f'0 @{f}@ FAM')
    if v['h']: o.append(f'1 HUSB @{v["h"]}@')
    if v['w']: o.append(f'1 WIFE @{v["w"]}@')
    if v['m'] == 'Y': o+=['1 MARR Y']           # a marriage recorded without a date
    elif v['m']: o+=['1 MARR',f'2 DATE {v["m"]}']
    for k in v['kids']: o.append(f'1 CHIL @{k}@')
o += ['0 @S1@ SOUR', '1 TITL Parish registers']
o.append('0 TRLR')
open(sys.argv[1],'w').write('\n'.join(o)+'\n')

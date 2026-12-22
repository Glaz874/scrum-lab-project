"""Плановая модель проекта «АгроЛаб» для проектного практикума."""
from datetime import date, timedelta
CAP = 26  # темп исполнителя критической операции, часов в неделю (допущение Д2); в среднем около 10
START = date(2026, 10, 4)  # старт проекта
PEOPLE = {"И":"Иванов О. К. (руководитель проекта, DevOps)","П":"Першин Н. Г. (аналитик)","Д":"Девятов И. Р. (разработчик)","З":"Замалиев В. Н. (тестировщик)"}
RATE = {"И":500,"П":400,"Д":450,"З":400}  # условные ставки, руб/ч
# id, WBS, название, O, M, P, предшественники, исполнитель
OPS = [
("A01","1.1","Устав проекта и реестр стейкхолдеров",4,6,10,[],"И"),
("A02","1.1","Планы проекта: ИСР, график, бюджет",10,14,22,["A01"],"З"),
("A03","2.1","Продуктовый бэклог и релизный план",8,12,18,["A01"],"П"),
("A04","2.2","Спецификация требований (SRS)",10,16,24,["A03"],"П"),
("A05","2.2","Прототип экранов",4,6,10,["A04"],"З"),
("A06","2.3","Архитектура: модели, C4, ADR",8,12,20,["A04"],"И"),
("A07","3.1","Каркас приложения и БД",6,10,16,["A06"],"Д"),
("A08","3.1","Модуль пользователей и входа",4,6,10,["A07"],"Д"),
("A09","3.2","Модуль каталога оборудования",5,8,14,["A08"],"Д"),
("A10","3.3","Модуль заявок: подача и проверка пересечений",12,18,30,["A09","A05"],"Д"),
("A11","3.4","Модуль согласования заявок",6,10,16,["A10"],"Д"),
("A12","3.3","Лимиты по ролям (паттерн «Стратегия»)",5,8,14,["A10"],"Д"),
("A13","3.5","Администрирование каталога",6,9,14,["A11"],"Д"),
("A14","4.1","Тест-дизайн и автотесты",14,22,34,["A11"],"З"),
("A15","4.1","Исправленные дефекты",4,8,16,["A14","A12","A13"],"Д"),
("A16","4.2","Отчёт о качестве и реестр техдолга",8,12,18,["A15"],"З"),
("A17","5.1","Конвейер CI",6,10,16,["A14"],"И"),
("A18","5.2","Docker-образ и релизы",6,10,16,["A17","A15"],"И"),
("A19","1.2","Реестр рисков и план коммуникаций",6,10,16,["A01"],"З"),
("A20","1.3","Статус-отчёты и контроль изменений",8,12,18,["A19"],"П"),
("A21","6.1","Документация и протоколы",10,16,24,["A12"],"П"),
("A22","6.1","Приёмка продукта и протокол приёмки",4,6,10,["A18","A16","A21"],"З"),
("A23","6.2","Ретроспектива и итоговый отчёт",6,9,14,["A22","A20"],"И"),
("A24","6.2","Презентация и защита",8,12,18,["A23"],"И"),
]
def pert(o,m,p): return (o+4*m+p)/6
def sd(o,p): return (p-o)/6
ops={}
for i,w,n,o,m,p,pr,a in OPS:
    ops[i]=dict(id=i,wbs=w,name=n,o=o,m=m,p=p,e=pert(o,m,p),sd=sd(o,p),pred=pr,who=a)
order=[i for i,*_ in OPS]
# CPM по часам (только логика связей)
for i in order:
    ops[i]["es"]=max([ops[p]["ef"] for p in ops[i]["pred"]],default=0); ops[i]["ef"]=ops[i]["es"]+ops[i]["e"]
T=max(o["ef"] for o in ops.values())
succ={i:[] for i in order}
for i in order:
    for p in ops[i]["pred"]: succ[p].append(i)
for i in reversed(order):
    ops[i]["lf"]=min([ops[s]["ls"] for s in succ[i]],default=T); ops[i]["ls"]=ops[i]["lf"]-ops[i]["e"]
    ops[i]["tf"]=ops[i]["ls"]-ops[i]["es"]
    ops[i]["ff"]=min([ops[s]["es"] for s in succ[i]],default=T)-ops[i]["ef"]
crit=[i for i in order if abs(ops[i]["tf"])<1e-9]
# Ресурсное расписание: у каждого человека одна операция за раз, темп CAP ч/нед
def schedule():
    free={k:0.0 for k in PEOPLE}; done={}; todo=set(order)
    while todo:
        ready=[i for i in todo if all(p in done for p in ops[i]["pred"])]
        i=min(ready,key=lambda x:(ops[x]["ls"],x))
        st=max([done[p] for p in ops[i]["pred"]],default=0)
        st=max(st,free[ops[i]["who"]])
        dur=ops[i]["e"]/CAP*1.0  # недели
        ops[i]["rs"]=st; ops[i]["rf"]=st+dur; free[ops[i]["who"]]=st+dur; done[i]=st+dur; todo.remove(i)
    return max(done.values())
# для расписания в неделях пересчитаем предшественников в неделях
for i in order: ops[i]["ew"]=ops[i]["e"]/CAP
def schedule_weeks():
    free={k:0.0 for k in PEOPLE}; done={}; todo=set(order)
    while todo:
        ready=[i for i in todo if all(p in done for p in ops[i]["pred"])]
        i=min(ready,key=lambda x:(ops[x]["tf"]>1e-9, ops[x]["es"],x))
        st=max([done[p] for p in ops[i]["pred"]],default=0); st=max(st,free[ops[i]["who"]])
        ops[i]["rs"]=st; ops[i]["rf"]=st+ops[i]["ew"]; free[ops[i]["who"]]=ops[i]["rf"]; done[i]=ops[i]["rf"]; todo.remove(i)
    return max(done.values())
L=schedule_weeks()
TOTAL_E=sum(o["e"] for o in ops.values())
COST=sum(o["e"]*RATE[o["who"]] for o in ops.values())
RISK_RES=0.12; MGMT_RES=0.05
if __name__=="__main__":
    print("всего чел-ч (PERT):",round(TOTAL_E,1)," критич. длительность (ч):",round(T,1)," недель (CPM, 1 чел/операция):",round(T/CAP,1))
    print("ресурсное расписание, недель:",round(L,1))
    print("критический путь:"," → ".join(crit))
    for k in PEOPLE: print(k,round(sum(o["e"] for o in ops.values() if o["who"]==k),1),"ч")
    print("бюджет работ:",round(COST),"руб; +риски:",round(COST*RISK_RES),"; +упр.:",round(COST*MGMT_RES),"; всего:",round(COST*(1+RISK_RES+MGMT_RES)))
    for i in order:
        a, b = (START + timedelta(days=ops[i][k] * 7) for k in ("rs", "rf"))
        print(i, ops[i]["wbs"], ops[i]["who"], a.strftime("%d.%m"), "-", b.strftime("%d.%m"), ops[i]["name"])

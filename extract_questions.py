import csv, openpyxl
wb = openpyxl.load_workbook('ASICS_2027_triage.xlsx')
for key, tab in [('upd','UPD (Tab2)'),('mobility','Mobility (Tab3)'),('bmtc','BMTC (Tab4)')]:
    rows = [{'Q_ID':str(r[0] or ''), 'Question':str(r[1] or ''), 'Section':str(r[2] or '')}
            for r in wb[tab].iter_rows(min_row=2, values_only=True)]
    with open(f'data/bengaluru/{key}_questions.csv','w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,['Q_ID','Question','Section']); w.writeheader(); w.writerows(rows)
    print(key, len(rows))

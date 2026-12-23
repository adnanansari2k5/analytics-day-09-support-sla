"""Synthetic help desk snapshot. Run from the repository root."""
import sqlite3
from pathlib import Path
import csv
import random
import matplotlib.pyplot as plt

db = sqlite3.connect(':memory:')
db.execute('CREATE TABLE tickets(id INTEGER PRIMARY KEY, queue TEXT, opened_hr INTEGER, closed_hr INTEGER)')
sql = Path('audit.sql').read_text()
def audit():
    return db.execute(sql, {'cutoff': 168})

# Equal to 24h, one hour over, unresolved, future close and future arrival.
db.executemany("INSERT INTO tickets VALUES(?,?,?,?)", [
    (1,'test',0,24),(2,'test',0,25),(3,'test',144,None),
    (4,'test',143,None),(5,'test',100,170),(6,'test',169,None)])
assert audit().fetchall() == [('test',5,3,1,2)]
db.execute('DELETE FROM tickets')
rng = random.Random(19)
for i in range(1,601):
    queue, mean = rng.choice([('Billing',26),('Access',9),('Technical',36)])
    start = rng.randrange(168)
    end = start + 1 + int(rng.expovariate(1/mean))
    db.execute('INSERT INTO tickets VALUES(?,?,?,?)',
               (i,queue,start,end if end <= 168 else None))
cursor = audit()
rows = cursor.fetchall()
assert sum(r[1] for r in rows) == 600
assert sum(r[3]+r[4] for r in rows) == db.execute(
    'SELECT count(*) FROM tickets WHERE coalesce(closed_hr,168)>opened_hr+24').fetchone()[0]
with open('results.csv','w',newline='') as f:
    writer = csv.writer(f)
    writer.writerow([col[0] for col in cursor.description])
    writer.writerows(rows)
print(rows)
closed, overdue = [sum(r[i] for r in rows) for i in (3,4)]
fig, ax = plt.subplots(figsize=(11,6),facecolor='#f5f7fa')
fig.subplots_adjust(left=.17,right=.92,top=.69,bottom=.23)
ax.set_facecolor('#f5f7fa')
fig.text(.06,.9,'DAY 09    /    SERVICE OPERATIONS                                       SQL   +   PYTHON',color='#126861',weight='bold',size=13)
fig.text(.06,.79,f'{overdue} of {closed+overdue} breaches were still open',size=26,weight='bold',color='#152b43')
for j,(q,n,p,c,o) in enumerate(rows):
    ax.barh(j,c,color='#193551',height=.57,label='Closed late' if not j else None)
    ax.barh(j,o,left=c,color='#087e75',height=.57,label='Open and overdue' if not j else None)
    for x,v in [(c/2,c),(c+o/2,o)]:
        if v >= 5: ax.text(x,j,str(v),color='white',ha='center',va='center',weight='bold',size=13)
    ax.text(c+o+2,j,str(c+o) if o>=5 else f'{c+o} ({o} open)',va='center',weight='bold',size=14)
ax.set_yticks(range(len(rows)),[r[0] for r in rows],size=14)
ax.invert_yaxis()
ax.set_xlim(0,max(r[3]+r[4] for r in rows)*1.12)
ax.spines[:].set_visible(False)
ax.set_xticks([])
ax.tick_params(length=0,pad=10)
ax.legend(loc='upper left',bbox_to_anchor=(0,-.03),frameon=False,ncol=2,fontsize=13)
fig.text(.06,.055,'600 synthetic tickets   /   End of week 1   /   Resolution time over 24 elapsed hours',size=12,color='#37536b')
fig.savefig('breaches.png',dpi=140)

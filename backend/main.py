from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import date, datetime
import sqlite3, json, os, uuid

DB_PATH = os.getenv('FFI_DB_PATH', '/app/data/ffi.db')
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
app = FastAPI(title='Family Finance Intelligence API', version='0.1.0', description='Personal and family financial planning MVP')
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_credentials=True, allow_methods=['*'], allow_headers=['*'])

SCHEMA = '''
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS households(id TEXT PRIMARY KEY, name TEXT NOT NULL, currency TEXT NOT NULL DEFAULT 'VND', created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS members(id TEXT PRIMARY KEY, household_id TEXT NOT NULL, name TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'owner', created_at TEXT NOT NULL, FOREIGN KEY(household_id) REFERENCES households(id));
CREATE TABLE IF NOT EXISTS transactions(id TEXT PRIMARY KEY, household_id TEXT NOT NULL, member_id TEXT, kind TEXT NOT NULL CHECK(kind IN ('income','expense')), category TEXT NOT NULL, description TEXT, amount REAL NOT NULL CHECK(amount>=0), occurred_on TEXT NOT NULL, created_at TEXT NOT NULL, FOREIGN KEY(household_id) REFERENCES households(id));
CREATE TABLE IF NOT EXISTS assets(id TEXT PRIMARY KEY, household_id TEXT NOT NULL, name TEXT NOT NULL, category TEXT NOT NULL, amount REAL NOT NULL CHECK(amount>=0), liquidity TEXT NOT NULL DEFAULT 'medium', as_of TEXT NOT NULL, created_at TEXT NOT NULL, FOREIGN KEY(household_id) REFERENCES households(id));
CREATE TABLE IF NOT EXISTS liabilities(id TEXT PRIMARY KEY, household_id TEXT NOT NULL, name TEXT NOT NULL, category TEXT NOT NULL, outstanding REAL NOT NULL CHECK(outstanding>=0), interest_rate REAL NOT NULL DEFAULT 0, monthly_payment REAL NOT NULL DEFAULT 0, as_of TEXT NOT NULL, created_at TEXT NOT NULL, FOREIGN KEY(household_id) REFERENCES households(id));
CREATE TABLE IF NOT EXISTS goals(id TEXT PRIMARY KEY, household_id TEXT NOT NULL, name TEXT NOT NULL, target_amount REAL NOT NULL, current_amount REAL NOT NULL DEFAULT 0, target_date TEXT, priority TEXT NOT NULL DEFAULT 'medium', created_at TEXT NOT NULL, FOREIGN KEY(household_id) REFERENCES households(id));
CREATE TABLE IF NOT EXISTS analysis_sessions(id TEXT PRIMARY KEY, household_id TEXT NOT NULL, title TEXT NOT NULL, period_start TEXT NOT NULL, period_end TEXT NOT NULL, snapshot_json TEXT NOT NULL, metrics_json TEXT NOT NULL, recommendations_json TEXT NOT NULL, created_at TEXT NOT NULL, FOREIGN KEY(household_id) REFERENCES households(id));
'''

def db():
    con=sqlite3.connect(DB_PATH); con.row_factory=sqlite3.Row; con.executescript(SCHEMA); return con

def now(): return datetime.utcnow().isoformat(timespec='seconds')+'Z'
def rowdict(r): return dict(r) if r else None

class HouseholdIn(BaseModel): name: str = Field(min_length=1, max_length=100); currency: str = 'VND'
class TransactionIn(BaseModel): household_id: str; kind: Literal['income','expense']; category: str; description: str=''; amount: float=Field(gt=0); occurred_on: date
class AssetIn(BaseModel): household_id: str; name: str; category: str; amount: float=Field(ge=0); liquidity: Literal['high','medium','low']='medium'; as_of: date=date.today()
class LiabilityIn(BaseModel): household_id: str; name: str; category: str; outstanding: float=Field(ge=0); interest_rate: float=Field(ge=0); monthly_payment: float=Field(ge=0); as_of: date=date.today()
class GoalIn(BaseModel): household_id: str; name: str; target_amount: float=Field(gt=0); current_amount: float=Field(ge=0); target_date: Optional[date]=None; priority: Literal['low','medium','high']='medium'

@app.on_event('startup')
def startup():
    con=db(); cur=con.cursor()
    if not cur.execute('SELECT id FROM households LIMIT 1').fetchone():
        hid='demo-household'; cur.execute('INSERT INTO households VALUES(?,?,?,?)',(hid,'Gia đình Demo','VND',now()))
        sample=[('income','Lương','Thu nhập chính',40000000,'2026-11-05'),('income','Kinh doanh','Thu nhập phụ',5000000,'2026-11-12'),('expense','Nhà ở','Tiền thuê nhà',9000000,'2026-11-03'),('expense','Ăn uống','Thực phẩm và ăn uống',7500000,'2026-11-10'),('expense','Giáo dục','Học phí và sách',4000000,'2026-11-15'),('expense','Đi lại','Xăng xe và di chuyển',2500000,'2026-11-18'),('expense','Khác','Chi tiêu khác',5000000,'2026-11-20')]
        for kind,cat,desc,amt,dt in sample: cur.execute('INSERT INTO transactions VALUES(?,?,?,?,?,?,?,?,?)',(str(uuid.uuid4()),hid,None,kind,cat,desc,amt,dt,now()))
        cur.execute('INSERT INTO assets VALUES(?,?,?,?,?,?,?,?)',(str(uuid.uuid4()),hid,'Tiền gửi tiết kiệm','cash',120000000,'high','2026-11-30',now()))
        cur.execute('INSERT INTO assets VALUES(?,?,?,?,?,?,?,?)',(str(uuid.uuid4()),hid,'Xe máy','vehicle',35000000,'low','2026-11-30',now()))
        cur.execute('INSERT INTO liabilities VALUES(?,?,?,?,?,?,?,?,?)',(str(uuid.uuid4()),hid,'Vay tiêu dùng','personal_loan',30000000,12,3000000,'2026-11-30',now()))
        cur.execute('INSERT INTO goals VALUES(?,?,?,?,?,?,?,?)',(str(uuid.uuid4()),hid,'Quỹ dự phòng',100000000,30000000,'2027-12-31','high',now()))
    con.commit(); con.close()

@app.get('/api/health')
def health(): return {'status':'ok','service':'ffi-api','version':'0.1.0'}
@app.get('/api/households')
def households():
    con=db(); rows=con.execute('SELECT * FROM households ORDER BY created_at').fetchall(); con.close(); return [rowdict(r) for r in rows]
@app.post('/api/households')
def create_household(x: HouseholdIn):
    hid=str(uuid.uuid4()); con=db(); con.execute('INSERT INTO households VALUES(?,?,?,?)',(hid,x.name,x.currency,now())); con.commit(); con.close(); return {'id':hid,'name':x.name,'currency':x.currency}
@app.get('/api/transactions')
def transactions(household_id: str='demo-household', limit: int=100):
    con=db(); rows=con.execute('SELECT * FROM transactions WHERE household_id=? ORDER BY occurred_on DESC LIMIT ?', (household_id,limit)).fetchall(); con.close(); return [rowdict(r) for r in rows]
@app.post('/api/transactions')
def add_transaction(x: TransactionIn):
    con=db(); hid=con.execute('SELECT id FROM households WHERE id=?',(x.household_id,)).fetchone()
    if not hid: con.close(); raise HTTPException(404,'Household not found')
    tid=str(uuid.uuid4()); con.execute('INSERT INTO transactions VALUES(?,?,?,?,?,?,?,?,?)',(tid,x.household_id,None,x.kind,x.category,x.description,x.amount,x.occurred_on.isoformat(),now())); con.commit(); con.close(); return {'id':tid,'status':'saved'}
@app.get('/api/assets')
def assets(household_id: str='demo-household'):
    con=db(); rows=con.execute('SELECT * FROM assets WHERE household_id=? ORDER BY amount DESC',(household_id,)).fetchall(); con.close(); return [rowdict(r) for r in rows]
@app.post('/api/assets')
def add_asset(x: AssetIn):
    con=db(); aid=str(uuid.uuid4()); con.execute('INSERT INTO assets VALUES(?,?,?,?,?,?,?,?)',(aid,x.household_id,x.name,x.category,x.amount,x.liquidity,x.as_of.isoformat(),now())); con.commit(); con.close(); return {'id':aid,'status':'saved'}
@app.get('/api/liabilities')
def liabilities(household_id: str='demo-household'):
    con=db(); rows=con.execute('SELECT * FROM liabilities WHERE household_id=? ORDER BY outstanding DESC',(household_id,)).fetchall(); con.close(); return [rowdict(r) for r in rows]
@app.post('/api/liabilities')
def add_liability(x: LiabilityIn):
    con=db(); lid=str(uuid.uuid4()); con.execute('INSERT INTO liabilities VALUES(?,?,?,?,?,?,?,?,?)',(lid,x.household_id,x.name,x.category,x.outstanding,x.interest_rate,x.monthly_payment,x.as_of.isoformat(),now())); con.commit(); con.close(); return {'id':lid,'status':'saved'}
@app.get('/api/goals')
def goals(household_id: str='demo-household'):
    con=db(); rows=con.execute('SELECT * FROM goals WHERE household_id=? ORDER BY created_at DESC',(household_id,)).fetchall(); con.close(); return [rowdict(r) for r in rows]
@app.post('/api/goals')
def add_goal(x: GoalIn):
    con=db(); gid=str(uuid.uuid4()); con.execute('INSERT INTO goals VALUES(?,?,?,?,?,?,?,?)',(gid,x.household_id,x.name,x.target_amount,x.current_amount,x.target_date.isoformat() if x.target_date else None,x.priority,now())); con.commit(); con.close(); return {'id':gid,'status':'saved'}

def calculate(hid, start, end):
    con=db(); tx=con.execute('SELECT kind, SUM(amount) total FROM transactions WHERE household_id=? AND occurred_on BETWEEN ? AND ? GROUP BY kind',(hid,start,end)).fetchall()
    sums={r['kind']:r['total'] or 0 for r in tx}; income=sums.get('income',0); expense=sums.get('expense',0)
    asset=con.execute('SELECT COALESCE(SUM(amount),0) v FROM assets WHERE household_id=?',(hid,)).fetchone()['v']
    debt=con.execute('SELECT COALESCE(SUM(outstanding),0) v FROM liabilities WHERE household_id=?',(hid,)).fetchone()['v']
    liquid=con.execute("SELECT COALESCE(SUM(amount),0) v FROM assets WHERE household_id=? AND liquidity='high'",(hid,)).fetchone()['v']
    debt_pay=con.execute('SELECT COALESCE(SUM(monthly_payment),0) v FROM liabilities WHERE household_id=?',(hid,)).fetchone()['v']
    cats=con.execute("SELECT category, SUM(amount) amount FROM transactions WHERE household_id=? AND kind='expense' AND occurred_on BETWEEN ? AND ? GROUP BY category ORDER BY amount DESC",(hid,start,end)).fetchall()
    goals=[rowdict(r) for r in con.execute('SELECT * FROM goals WHERE household_id=?',(hid,)).fetchall()]
    con.close()
    net=income-expense; savings=(net/income*100) if income else 0; networth=asset-debt; dti=(debt_pay/income*100) if income else 0; runway=(liquid/expense) if expense else 0
    score=50
    score += min(20,max(-20,savings*.5))
    score += 10 if runway>=3 else (5 if runway>=1 else -5)
    score += 10 if dti<=20 else (0 if dti<=40 else -10)
    score=max(0,min(100,round(score)))
    rec=[]
    if net<0: rec.append({'priority':'high','title':'Dòng tiền đang âm','detail':'Rà soát chi tiêu linh hoạt và nghĩa vụ cố định trước khi tăng tiết kiệm.'})
    if runway<3: rec.append({'priority':'high','title':'Củng cố quỹ dự phòng','detail':'Mức tài sản thanh khoản hiện tương đương khoảng %.1f tháng chi tiêu.'%runway})
    if dti>30: rec.append({'priority':'medium','title':'Theo dõi áp lực trả nợ','detail':'Khoản trả nợ hàng tháng đang chiếm %.1f%% thu nhập.'%dti})
    if savings>=20: rec.append({'priority':'low','title':'Duy trì thói quen tích lũy','detail':'Tỷ lệ dòng tiền dương đang ở mức %.1f%%.'%savings})
    if not rec: rec.append({'priority':'medium','title':'Bổ sung dữ liệu để phân tích sâu hơn','detail':'Theo dõi dữ liệu ít nhất 3–6 tháng để cải thiện chất lượng xu hướng và dự báo.'})
    return {'period':{'start':start,'end':end},'income':income,'expenses':expense,'net_cash_flow':net,'savings_rate':round(savings,1),'total_assets':asset,'total_liabilities':debt,'net_worth':networth,'liquid_assets':liquid,'emergency_fund_months':round(runway,1),'monthly_debt_payment':debt_pay,'debt_payment_to_income':round(dti,1),'financial_health_score':score,'expense_categories':[rowdict(r) for r in cats],'goals':goals,'recommendations':rec}

@app.get('/api/dashboard')
def dashboard(household_id: str='demo-household'):
    return calculate(household_id,'1900-01-01','2999-12-31')
@app.get('/api/analysis')
def analysis(household_id: str='demo-household', start: str='2026-11-01', end: str='2026-11-30'):
    return calculate(household_id,start,end)
@app.post('/api/analysis/save')
def save_analysis(household_id: str='demo-household', start: str='2026-11-01', end: str='2026-11-30', title: str='Financial review'):
    result=calculate(household_id,start,end); con=db(); sid=str(uuid.uuid4())
    snap={'transactions':[rowdict(r) for r in con.execute('SELECT * FROM transactions WHERE household_id=? AND occurred_on BETWEEN ? AND ?',(household_id,start,end)).fetchall()], 'assets':[rowdict(r) for r in con.execute('SELECT * FROM assets WHERE household_id=?',(household_id,)).fetchall()], 'liabilities':[rowdict(r) for r in con.execute('SELECT * FROM liabilities WHERE household_id=?',(household_id,)).fetchall()]}
    con.execute('INSERT INTO analysis_sessions VALUES(?,?,?,?,?,?,?,?,?)',(sid,household_id,title,start,end,json.dumps(snap),json.dumps(result),json.dumps(result['recommendations']),now())); con.commit(); con.close(); return {'id':sid,'title':title,'created_at':now(),'metrics':result}
@app.get('/api/history')
def history(household_id: str='demo-household'):
    con=db(); rows=con.execute('SELECT id,household_id,title,period_start,period_end,created_at,metrics_json FROM analysis_sessions WHERE household_id=? ORDER BY created_at DESC',(household_id,)).fetchall(); con.close()
    out=[]
    for r in rows:
        d=rowdict(r); d['metrics']=json.loads(d.pop('metrics_json')); out.append(d)
    return out
@app.get('/api/history/{session_id}')
def history_detail(session_id: str):
    con=db(); r=con.execute('SELECT * FROM analysis_sessions WHERE id=?',(session_id,)).fetchone(); con.close()
    if not r: raise HTTPException(404,'Analysis session not found')
    d=rowdict(r); d['snapshot']=json.loads(d.pop('snapshot_json')); d['metrics']=json.loads(d.pop('metrics_json')); d['recommendations']=json.loads(d.pop('recommendations_json')); return d
@app.get('/api/scenario')
def scenario(monthly_income: float, monthly_expenses: float, monthly_saving_change: float=0, income_change_pct: float=0, expense_change_pct: float=0, months: int=12):
    if months<1 or months>600: raise HTTPException(400,'months must be between 1 and 600')
    income=monthly_income*(1+income_change_pct/100); expense=monthly_expenses*(1+expense_change_pct/100); monthly=max(0,income-expense+monthly_saving_change)
    return {'assumptions':{'monthly_income':monthly_income,'monthly_expenses':monthly_expenses,'monthly_saving_change':monthly_saving_change,'income_change_pct':income_change_pct,'expense_change_pct':expense_change_pct,'months':months},'projected_monthly_income':round(income,2),'projected_monthly_expenses':round(expense,2),'monthly_surplus':round(income-expense,2),'additional_accumulation':round(monthly*months,2),'note':'Deterministic what-if estimate; excludes investment returns, inflation, taxes and irregular events.'}

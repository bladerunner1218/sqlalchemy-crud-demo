from fastapi import FastAPI,Request,Form,Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from db import SessionLocal,Base,engine
from models import Purchase
from schemas import  PurchaseRead
app = FastAPI()
templates = Jinja2Templates(directory="templates")

PLANS = {"1m": 100, "3m": 229, "6m": 399}

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
@app.get('/',response_class=HTMLResponse)
async def plans_page(request: Request):
    return templates.TemplateResponse('plans.html',{'request':request})

@app.post('/subscribe',response_class=HTMLResponse)
async def subscribe(request: Request,
                    plan: str = Form(...),
                    user: str = Form("anonymous"),
                    db = Depends(get_db)):
    if plan not in PLANS:
        return templates.TemplateResponse('error.html',{'request':request,'msg':"План не найден"})

    amount = PLANS[plan]

    purchase =Purchase(user=user,plan = plan,amount=amount)

    db.add(purchase)
    db.commit()
    db.refresh(purchase)

    purchase_data = PurchaseRead.model_validate(purchase).model_dump(mode="json")
    return templates.TemplateResponse('success.html',{'request':request,'plan':plan,'amount':amount,
                                                      'id':purchase_data["id"],
                                                      'user': purchase_data["user"],
                                                      'datetime': purchase_data["created_at"],})














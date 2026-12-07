import uvicorn
from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Query, Header
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime, timedelta, timezone

import joblib
import pandas as pd
import os
import json
import secrets
import re
import time
import uuid
from functools import lru_cache

from database import ADMIN_EMAIL, DBUser, DBCustomer, DBDemoRequest, DBAuditLog, DBRAGDocument, DBAIRequest, SessionLocal, pwd_context, LoginRequest, RegisterRequest, get_db
from sqlalchemy.orm import Session
from sqlalchemy import func
from io import BytesIO
from jose import JWTError, jwt
from rag_service import (
    ROLE_DOCUMENT_TYPES,
    cosine_similarity,
    data_fingerprint,
    embed_text,
    generate_response,
    ingest_customer,
    normalize_role,
    retrieve_documents,
)

JWT_SECRET = os.getenv("RETAINIQ_SECRET_KEY") or secrets.token_urlsafe(32)
JWT_ALGORITHM = "HS256"

app = FastAPI(title="RetainIQ API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock model for now if not trained
MODEL_PATH = os.path.join(os.path.dirname(__file__), "ml", "churn_model.joblib")
MODEL_FEATURES = ["tenure", "monthly_charges", "total_charges", "contract"]
COLUMN_ALIASES = {
    "customer_id": ["customer_id", "customerid", "customer", "account_id", "accountid", "id"],
    "tenure": ["tenure", "tenure_months", "months_active", "months_with_company"],
    "monthly_charges": ["monthly_charges", "monthlycharges", "monthly_charge", "monthly_fee", "monthly_revenue"],
    "total_charges": ["total_charges", "totalcharges", "total_charge", "lifetime_value", "total_revenue"],
    "contract": ["contract", "contract_type", "plan", "subscription_plan"],
    "internet_service": ["internet_service", "internetservice", "service_type"],
    "payment_method": ["payment_method", "paymentmethod", "billing_method"],
    "paperless_billing": ["paperless_billing", "paperlessbilling", "paperless", "e_billing"],
    "churn": ["churn", "churned", "is_churned", "churn_flag", "attrition"],
}

class CustomerData(BaseModel):
    customer_id: str
    tenure: int
    monthly_charges: float
    total_charges: float
    contract: str
    internet_service: str
    payment_method: str
    paperless_billing: bool

class PredictionResponse(BaseModel):
    customer_id: str
    churn_probability: float
    prediction: int
    risk_level: str

class DemoRequestInput(BaseModel):
    email: str

class AIQuestion(BaseModel):
    question: str = Field(min_length=3, max_length=2000)

class ProvisionUserInput(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=8, max_length=128)
    role: str

def current_user(authorization: Optional[str] = Header(default=None), db: Session = Depends(get_db)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authentication required")
    try:
        token_data = jwt.decode(authorization.removeprefix("Bearer "), JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = int(token_data["sub"])
    except (JWTError, KeyError, TypeError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    user = db.query(DBUser).filter(DBUser.id == user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

def admin_user(user: DBUser = Depends(current_user)):
    if user.role.lower() != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user

def customer_data_user(user: DBUser = Depends(current_user)):
    if user.role.lower() not in {"analyst", "support", "customer"}:
        raise HTTPException(status_code=403, detail="Customer analysis access required")
    return user

@app.get("/")
def root():
    return {"message": "Welcome to RetainIQ API"}

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "retainiq-api", "model": os.path.exists(MODEL_PATH)}

@app.post("/api/auth/register")
def register_user(req: RegisterRequest, db: Session = Depends(get_db)):
    email = req.email.strip().lower()
    if len(req.password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")
    if email == ADMIN_EMAIL:
        raise HTTPException(status_code=409, detail="This email is reserved for the platform administrator")
    user = db.query(DBUser).filter(DBUser.email == email).first()
    if user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    new_user = DBUser(
        email=email,
        password_hash=pwd_context.hash(req.password),
        role="customer",
        tenant_id=f"tenant-{uuid.uuid4().hex}",
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "User created successfully", "role": new_user.role}

@app.post("/api/auth/login")
def login_user(req: LoginRequest, db: Session = Depends(get_db)):
    email = req.email.strip().lower()
    requested_role = req.role.strip().lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise HTTPException(status_code=400, detail="Enter a valid email address")
    if len(req.password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")

    user = db.query(DBUser).filter(DBUser.email == email).first()
    account_created = False
    if not user and requested_role == "customer":
        user = DBUser(
            email=email,
            password_hash=pwd_context.hash(req.password),
            role="customer",
            tenant_id=f"tenant-{uuid.uuid4().hex}",
        )
        db.add(user)
        db.flush()
        account_created = True
    elif (
        not user
        or user.role.lower() != requested_role
        or (requested_role == "admin" and email != ADMIN_EMAIL)
        or not pwd_context.verify(req.password, user.password_hash)
    ):
        db.add(DBAuditLog(email=email, role=req.role, event="LOGIN_FAILED", method="POST", path="/api/auth/login", status_code=401, tenant_id=user.tenant_id if user else None))
        db.commit()
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = jwt.encode(
        {"sub": str(user.id), "exp": datetime.now(timezone.utc) + timedelta(hours=8)},
        JWT_SECRET,
        algorithm=JWT_ALGORITHM,
    )
    db.add(DBAuditLog(email=user.email, role=user.role, event="LOGIN_SUCCESS", method="POST", path="/api/auth/login", status_code=201 if account_created else 200, tenant_id=user.tenant_id))
    db.commit()
    return {
        "token": token,
        "email": user.email,
        "role": user.role,
        "account_created": account_created,
    }

@app.get("/api/workspace/users")
def list_workspace_users(db: Session = Depends(get_db), user: DBUser = Depends(admin_user)):
    query = db.query(DBUser)
    if not user.is_platform_admin:
        query = query.filter(DBUser.tenant_id == (user.tenant_id or "demo"))
    users = query.order_by(DBUser.email.asc()).all()
    return [{"id": account.id, "email": account.email, "role": account.role} for account in users]

@app.post("/api/workspace/users")
def provision_workspace_user(request: ProvisionUserInput, db: Session = Depends(get_db), user: DBUser = Depends(admin_user)):
    email = request.email.strip().lower()
    role = request.role.strip().lower()
    if "@" not in email or email.startswith("@") or email.endswith("@") or " " in email:
        raise HTTPException(status_code=400, detail="Enter a valid email address")
    if role not in {"analyst", "support"}:
        raise HTTPException(status_code=400, detail="Role must be analyst or support")
    if db.query(DBUser).filter(DBUser.email == email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    account = DBUser(
        email=email,
        password_hash=pwd_context.hash(request.password),
        role=role,
        tenant_id=user.tenant_id or "demo",
    )
    db.add(account)
    db.flush()
    db.add(DBAuditLog(
        email=user.email,
        role=user.role,
        event="USER_PROVISIONED",
        method="POST",
        path="/api/workspace/users",
        status_code=201,
        tenant_id=user.tenant_id,
    ))
    db.commit()
    return {"id": account.id, "email": account.email, "role": account.role}

@app.post("/api/predict", response_model=PredictionResponse)
def predict(customer: CustomerData):
    result = score_customer(customer.dict())
    return PredictionResponse(customer_id=customer.customer_id, **result)

@lru_cache(maxsize=1)
def get_model():
    try:
        return joblib.load(MODEL_PATH)
    except FileNotFoundError:
        return None

def score_customer(customer: dict):
    try:
        model = get_model()
        if model is None:
            raise FileNotFoundError(MODEL_PATH)
        features = pd.DataFrame([{feature: customer[feature] for feature in MODEL_FEATURES}])
        probability = float(model.predict_proba(features)[0][1])
        prediction = int(model.predict(features)[0])
    except (FileNotFoundError, KeyError, ValueError):
        probability = 0.5
        prediction = 0

    risk_level = "HIGH" if probability >= 0.7 else "MEDIUM" if probability >= 0.3 else "LOW"
    return {"churn_probability": round(probability, 4), "prediction": prediction, "risk_level": risk_level}

def score_frame(frame: pd.DataFrame) -> pd.DataFrame:
    model = get_model()
    if model is None:
        frame["churn_probability"] = 0.5
        frame["prediction"] = 0
    else:
        features = frame[MODEL_FEATURES]
        frame["churn_probability"] = model.predict_proba(features)[:, 1]
        frame["prediction"] = model.predict(features).astype(int)
    frame["risk_level"] = frame["churn_probability"].apply(
        lambda probability: "HIGH" if probability >= 0.7 else "MEDIUM" if probability >= 0.3 else "LOW"
    )
    frame["churn_probability"] = frame["churn_probability"].round(4)
    return frame

def normalize_columns(frame: pd.DataFrame) -> pd.DataFrame:
    normalized = frame.copy()
    normalized.columns = [str(column).strip().lower().replace("-", "_").replace(" ", "_") for column in normalized.columns]
    aliases = {alias: target for target, names in COLUMN_ALIASES.items() for alias in names}
    normalized = normalized.rename(columns={column: aliases.get(column, column) for column in normalized.columns})
    return normalized

def customer_response(customer: DBCustomer):
    return {
        "id": customer.id,
        "customer_id": customer.customer_id,
        "tenure": customer.tenure,
        "monthly_charges": customer.monthly_charges,
        "total_charges": customer.total_charges,
        "contract": customer.contract,
        "internet_service": customer.internet_service,
        "payment_method": customer.payment_method,
        "paperless_billing": customer.paperless_billing,
        "churn_probability": customer.churn_probability,
        "prediction": customer.prediction,
        "risk_level": customer.risk_level,
        "uploaded_at": customer.uploaded_at.isoformat() if customer.uploaded_at else None,
    }

def sync_customer_documents(db: Session, customer: DBCustomer):
    db.query(DBRAGDocument).filter(
        DBRAGDocument.tenant_id == customer.tenant_id,
        DBRAGDocument.customer_id == customer.customer_id,
    ).delete(synchronize_session=False)
    for document in ingest_customer(customer):
        db.add(DBRAGDocument(
            id=document["id"],
            tenant_id=document["tenant_id"],
            customer_id=document["customer_id"],
            document_type=document["document_type"],
            access_roles=json.dumps(document["access_roles"]),
            source=document["source"],
            content=document["content"],
            embedding=json.dumps(document["embedding"]),
            created_at=datetime.fromisoformat(document["created_at"]),
        ))

def rag_document_response(document: DBRAGDocument):
    return {
        "id": document.id,
        "tenant_id": document.tenant_id,
        "customer_id": document.customer_id,
        "document_type": document.document_type,
        "access_roles": json.loads(document.access_roles),
        "source": document.source,
        "content": document.content,
        "embedding": json.loads(document.embedding),
        "created_at": document.created_at.isoformat() if document.created_at else None,
    }

def remove_customer_ai_cache(db: Session, tenant_id: str, customer_id: str):
    db.query(DBRAGDocument).filter(
        DBRAGDocument.tenant_id == tenant_id,
        DBRAGDocument.customer_id == customer_id,
    ).delete(synchronize_session=False)
    db.query(DBAIRequest).filter(
        DBAIRequest.tenant_id == tenant_id,
        DBAIRequest.customer_id == customer_id,
    ).update({
        DBAIRequest.response: "{}",
        DBAIRequest.question_vector: "[]",
        DBAIRequest.data_fingerprint: "",
        DBAIRequest.status: "customer_deleted",
    }, synchronize_session=False)

@app.get("/api/customers")
def list_customers(
    risk: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    user: DBUser = Depends(customer_data_user),
):
    query = db.query(DBCustomer).filter(DBCustomer.tenant_id == (user.tenant_id or "demo"))
    if risk and risk.upper() in {"LOW", "MEDIUM", "HIGH"}:
        query = query.filter(DBCustomer.risk_level == risk.upper())
    if search:
        query = query.filter(DBCustomer.customer_id.ilike(f"%{search}%"))
    return [customer_response(customer) for customer in query.order_by(DBCustomer.churn_probability.desc()).all()]

@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db), user: DBUser = Depends(customer_data_user)):
    customer = db.query(DBCustomer).filter(
        DBCustomer.customer_id == customer_id,
        DBCustomer.tenant_id == (user.tenant_id or "demo"),
    ).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer_response(customer)

@app.delete("/api/customers/{customer_id}")
def delete_customer(customer_id: str, db: Session = Depends(get_db), user: DBUser = Depends(admin_user)):
    customer = db.query(DBCustomer).filter(
        DBCustomer.customer_id == customer_id,
        DBCustomer.tenant_id == (user.tenant_id or "demo"),
    ).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    remove_customer_ai_cache(db, user.tenant_id or "demo", customer_id)
    db.delete(customer)
    db.commit()
    return {"deleted": 1, "customer_id": customer_id}

@app.delete("/api/customers")
def clear_customers(db: Session = Depends(get_db), user: DBUser = Depends(admin_user)):
    tenant_id = user.tenant_id or "demo"
    customer_ids = [row[0] for row in db.query(DBCustomer.customer_id).filter(DBCustomer.tenant_id == tenant_id).all()]
    for customer_id in customer_ids:
        remove_customer_ai_cache(db, tenant_id, customer_id)
    deleted = db.query(DBCustomer).filter(DBCustomer.tenant_id == tenant_id).delete()
    db.commit()
    return {"deleted": deleted}

@app.get("/api/dashboard")
def dashboard_summary(db: Session = Depends(get_db), user: DBUser = Depends(current_user)):
    if user.role.lower() not in {"admin", "analyst", "support", "customer"}:
        return {"total_customers": 0, "at_risk": 0, "high_risk": 0, "retention_rate": 0, "risk_distribution": {"LOW": 0, "MEDIUM": 0, "HIGH": 0}}
    tenant_id = user.tenant_id or "demo"
    customers = db.query(DBCustomer).filter(DBCustomer.tenant_id == tenant_id)
    total = customers.count()
    high = customers.filter(DBCustomer.risk_level == "HIGH").count()
    medium = customers.filter(DBCustomer.risk_level == "MEDIUM").count()
    low = customers.filter(DBCustomer.risk_level == "LOW").count()
    at_risk = high + medium
    return {
        "total_customers": total,
        "at_risk": at_risk,
        "high_risk": high,
        "retention_rate": round(((total - high) / total) * 100, 1) if total else 0,
        "risk_distribution": {"LOW": low, "MEDIUM": medium, "HIGH": high},
    }

@app.get("/api/audit-logs")
def list_audit_logs(limit: int = Query(default=100, le=500), db: Session = Depends(get_db), user: DBUser = Depends(current_user)):
    query = db.query(DBAuditLog).filter(
        DBAuditLog.event.in_(["LOGIN_SUCCESS", "DATASET_UPLOADED", "USER_PROVISIONED"])
    )
    if not user.is_platform_admin:
        if user.role.lower() == "admin":
            query = query.filter(DBAuditLog.tenant_id == (user.tenant_id or "demo"))
        else:
            query = query.filter(DBAuditLog.email == user.email)
    logs = query.order_by(DBAuditLog.created_at.desc()).limit(limit).all()
    return [{
        "id": log.id, "email": log.email, "role": log.role, "event": log.event,
        "method": log.method, "path": log.path, "status_code": log.status_code,
        "details": log.details, "created_at": log.created_at.isoformat() if log.created_at else None,
    } for log in logs]

@app.post("/api/customers/{customer_id}/ai")
def ask_customer_ai(
    customer_id: str,
    request: AIQuestion,
    db: Session = Depends(get_db),
    user: DBUser = Depends(customer_data_user),
):
    started_at = time.perf_counter()
    tenant_id = user.tenant_id or "demo"
    try:
        role = normalize_role(user.role)
    except ValueError as error:
        raise HTTPException(status_code=403, detail=str(error)) from error

    customer = db.query(DBCustomer).filter(
        DBCustomer.customer_id == customer_id,
        DBCustomer.tenant_id == tenant_id,
    ).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    sync_customer_documents(db, customer)
    db.commit()
    stored_documents = db.query(DBRAGDocument).filter(
        DBRAGDocument.tenant_id == tenant_id,
        DBRAGDocument.customer_id == customer_id,
    ).all()
    documents = [rag_document_response(document) for document in stored_documents]
    permitted_documents = [
        document for document in documents
        if role in document["access_roles"]
        and document["document_type"] in ROLE_DOCUMENT_TYPES[role]
    ]
    current_fingerprint = data_fingerprint(permitted_documents)
    question_vector = embed_text(request.question)
    cache_candidates = db.query(DBAIRequest).filter(
        DBAIRequest.tenant_id == tenant_id,
        DBAIRequest.user_id == user.id,
        DBAIRequest.user_role == role,
        DBAIRequest.customer_id == customer_id,
        DBAIRequest.data_fingerprint == current_fingerprint,
        DBAIRequest.status == "success",
    ).order_by(DBAIRequest.created_at.desc()).limit(100).all()

    cached_request = next((
        candidate for candidate in cache_candidates
        if cosine_similarity(question_vector, json.loads(candidate.question_vector)) >= 0.86
    ), None)
    if cached_request:
        answer = json.loads(cached_request.response)
        cache_hit = True
        llm_called = False
        estimated_cost = 0.0
        retrieved_ids = json.loads(cached_request.source_ids)
    else:
        retrieved = retrieve_documents(
            documents, request.question, tenant_id, customer_id, role,
        )
        answer, llm_called, estimated_cost = generate_response(request.question, customer, retrieved)
        cache_hit = False
        retrieved_ids = [document["id"] for document in retrieved]

    latency_ms = round((time.perf_counter() - started_at) * 1000, 2)
    db.add(DBAIRequest(
        tenant_id=tenant_id,
        user_id=user.id,
        user_role=role,
        customer_id=customer_id,
        question=request.question,
        question_vector=json.dumps(question_vector),
        data_fingerprint=current_fingerprint,
        response=json.dumps(answer),
        source_ids=json.dumps(retrieved_ids),
        cache_hit=cache_hit,
        llm_called=llm_called,
        status="success",
        latency_ms=latency_ms,
        estimated_cost=estimated_cost,
    ))
    db.commit()
    return {
        "customer_id": customer_id,
        "answer": answer,
        "cache_hit": cache_hit,
        "llm_called": llm_called,
        "latency_ms": latency_ms,
        "estimated_cost": estimated_cost,
    }

@app.get("/api/ai/metrics")
def ai_metrics(db: Session = Depends(get_db), user: DBUser = Depends(customer_data_user)):
    tenant_id = user.tenant_id or "demo"
    requests = db.query(DBAIRequest).filter(DBAIRequest.tenant_id == tenant_id)
    total = requests.count()
    hits = requests.filter(DBAIRequest.cache_hit.is_(True)).count()
    average_latency = db.query(func.avg(DBAIRequest.latency_ms)).filter(DBAIRequest.tenant_id == tenant_id).scalar() or 0
    estimated_cost = db.query(func.sum(DBAIRequest.estimated_cost)).filter(DBAIRequest.tenant_id == tenant_id).scalar() or 0
    llm_requests = requests.filter(DBAIRequest.llm_called.is_(True)).count()
    recent = requests.order_by(DBAIRequest.created_at.desc()).limit(5).all()
    return {
        "total_requests": total,
        "cache_hits": hits,
        "cache_hit_rate": round(hits / total * 100, 1) if total else 0,
        "average_response_ms": round(average_latency, 1),
        "llm_requests": llm_requests,
        "estimated_cost": round(estimated_cost, 6),
        "recent_activity": [{
            "customer_id": item.customer_id,
            "role": item.user_role,
            "cache_hit": item.cache_hit,
            "created_at": item.created_at.isoformat() if item.created_at else None,
        } for item in recent],
    }

@app.get("/api/ai/audit-logs")
def ai_audit_logs(limit: int = Query(default=100, le=500), db: Session = Depends(get_db), user: DBUser = Depends(admin_user)):
    query = db.query(DBAIRequest, DBUser.email).join(DBUser, DBAIRequest.user_id == DBUser.id)
    if not user.is_platform_admin:
        query = query.filter(DBAIRequest.tenant_id == (user.tenant_id or "demo"))
    logs = query.order_by(DBAIRequest.created_at.desc()).limit(limit).all()
    entries = []
    for log, email in logs:
        try:
            answer = json.loads(log.response)
        except (TypeError, json.JSONDecodeError):
            answer = {}
        if not isinstance(answer, dict):
            answer = {}
        entries.append({
        "id": log.id,
        "email": email,
        "user_id": log.user_id,
        "role": log.user_role,
        "customer_id": log.customer_id,
        "question": log.question,
        "result_summary": answer.get("explanation", ""),
        "risk_level": answer.get("risk_level"),
        "churn_probability": answer.get("churn_probability"),
        "source_ids": json.loads(log.source_ids),
        "status": log.status,
        "cache_hit": log.cache_hit,
        "llm_called": log.llm_called,
        "latency_ms": log.latency_ms,
        "created_at": log.created_at.isoformat() if log.created_at else None,
        })
    return entries

@app.get("/api/ai/history")
def customer_ai_history(
    limit: int = Query(default=100, le=500),
    db: Session = Depends(get_db),
    user: DBUser = Depends(customer_data_user),
    customer_id: Optional[str] = None,
):
    query = db.query(DBAIRequest).filter(
        DBAIRequest.tenant_id == (user.tenant_id or "demo"),
        DBAIRequest.user_id == user.id,
    )
    if customer_id:
        query = query.filter(DBAIRequest.customer_id == customer_id)
    logs = query.order_by(DBAIRequest.created_at.desc()).limit(limit).all()
    return [{
        "id": log.id,
        "customer_id": log.customer_id,
        "question": log.question,
        "answer": json.loads(log.response),
        "source_ids": json.loads(log.source_ids),
        "cache_hit": log.cache_hit,
        "llm_called": log.llm_called,
        "latency_ms": log.latency_ms,
        "created_at": log.created_at.isoformat() if log.created_at else None,
    } for log in logs]

@app.delete("/api/ai/history")
def clear_customer_ai_history(db: Session = Depends(get_db), user: DBUser = Depends(customer_data_user)):
    deleted = db.query(DBAIRequest).filter(
        DBAIRequest.tenant_id == (user.tenant_id or "demo"),
        DBAIRequest.user_id == user.id,
    ).delete(synchronize_session=False)
    db.commit()
    return {"deleted": deleted}

@app.delete("/api/audit-logs")
def clear_audit_logs(db: Session = Depends(get_db), user: DBUser = Depends(admin_user)):
    audit_query = db.query(DBAuditLog)
    ai_query = db.query(DBAIRequest)
    if not user.is_platform_admin:
        tenant_id = user.tenant_id or "demo"
        audit_query = audit_query.filter(DBAuditLog.tenant_id == tenant_id)
        ai_query = ai_query.filter(DBAIRequest.tenant_id == tenant_id)
    deleted = audit_query.delete(synchronize_session=False)
    deleted_ai = ai_query.delete(synchronize_session=False)
    db.commit()
    return {"deleted": deleted, "deleted_ai_history": deleted_ai}

@app.post("/api/customers/upload")
async def upload_customers(file: UploadFile = File(...), db: Session = Depends(get_db), user: DBUser = Depends(customer_data_user)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a CSV file")
    try:
        frame = pd.read_csv(BytesIO(await file.read()))
    except Exception as error:
        raise HTTPException(status_code=400, detail=f"Could not read CSV: {error}")

    frame = normalize_columns(frame)
    required = set(MODEL_FEATURES)
    missing = sorted(required - set(frame.columns))
    if missing:
        raise HTTPException(status_code=400, detail=f"Missing required columns: {', '.join(missing)}")

    frame = frame.copy()
    frame["customer_id"] = frame.get("customer_id", pd.Series(dtype=str))
    frame["customer_id"] = frame["customer_id"].fillna("").astype(str)
    frame.loc[frame["customer_id"].isin(["", "nan"]), "customer_id"] = [f"CUST-{index + 1:05d}" for index in range(len(frame[frame["customer_id"].isin(["", "nan"])]))]
    frame["tenure"] = pd.to_numeric(frame["tenure"], errors="coerce")
    frame["monthly_charges"] = pd.to_numeric(frame["monthly_charges"], errors="coerce")
    frame["total_charges"] = pd.to_numeric(frame["total_charges"], errors="coerce")
    frame = frame.dropna(subset=MODEL_FEATURES)
    if frame.empty:
        raise HTTPException(status_code=400, detail="No valid customer rows found")

    frame = score_frame(frame)
    records = frame.to_dict(orient="records")
    customer_ids = [values["customer_id"] for values in records]
    tenant_id = user.tenant_id or "demo"
    existing_customers = {
        customer.customer_id: customer
        for customer in db.query(DBCustomer).filter(
            DBCustomer.customer_id.in_(customer_ids),
            DBCustomer.tenant_id == tenant_id,
        ).all()
    }
    imported = 0
    for values in records:
        customer = existing_customers.get(values["customer_id"]) or DBCustomer(
            customer_id=values["customer_id"], tenant_id=tenant_id,
        )
        for field in MODEL_FEATURES:
            setattr(customer, field, values[field])
        customer.internet_service = str(values.get("internet_service", "Unknown"))
        customer.payment_method = str(values.get("payment_method", "Unknown"))
        customer.paperless_billing = str(values.get("paperless_billing", "Unknown"))
        excluded_fields = set(MODEL_FEATURES) | {
            "customer_id", "churn", "prediction", "churn_probability", "risk_level",
        }
        extra_data = {}
        for field_name, value in values.items():
            if field_name in excluded_fields or pd.isna(value):
                continue
            if len(extra_data) >= 40:
                break
            normalized_value = value if isinstance(value, (str, int, float, bool)) else str(value)
            extra_data[field_name] = normalized_value[:512] if isinstance(normalized_value, str) else normalized_value
        customer.extra_data = json.dumps(extra_data)
        customer.churn_probability = float(values["churn_probability"])
        customer.prediction = int(values["prediction"])
        customer.risk_level = values["risk_level"]
        db.add(customer)
        db.flush()
        sync_customer_documents(db, customer)
        imported += 1
    db.add(DBAuditLog(
        email=user.email,
        role=user.role,
        event="DATASET_UPLOADED",
        method="POST",
        path="/api/customers/upload",
        status_code=200,
        tenant_id=tenant_id,
        details=f"Imported and scored {imported} customer rows",
    ))
    db.commit()
    return {"imported": imported, "total_rows": len(frame), "summary": dashboard_summary(db, user)}

@app.post("/api/demo-requests")
def create_demo_request(req: DemoRequestInput, db: Session = Depends(get_db)):
    new_request = DBDemoRequest(email=req.email, status="PENDING")
    db.add(new_request)
    db.commit()
    db.refresh(new_request)
    return demo_request_response(new_request)

@app.get("/api/demo-requests")
def list_demo_requests(db: Session = Depends(get_db), _: DBUser = Depends(admin_user)):
    requests = db.query(DBDemoRequest).order_by(DBDemoRequest.created_at.desc()).all()
    return [demo_request_response(request) for request in requests]

@app.put("/api/demo-requests/{req_id}/accept")
def accept_demo_request(req_id: int, db: Session = Depends(get_db), _: DBUser = Depends(admin_user)):
    request = db.query(DBDemoRequest).filter(DBDemoRequest.id == req_id).first()
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    request.status = "ACCEPTED"
    db.commit()
    db.refresh(request)
    return demo_request_response(request)

def demo_request_response(request: DBDemoRequest):
    return {
        "id": request.id,
        "email": request.email,
        "status": request.status,
        "created_at": request.created_at.isoformat() if request.created_at else None,
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

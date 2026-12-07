import os
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text, Index, inspect
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from passlib.context import CryptContext
from pydantic import BaseModel
from datetime import datetime

DATABASE_PATH = os.path.join(os.path.dirname(__file__), "retainiq.db")
SQLALCHEMY_DATABASE_URL = f"sqlite:///{DATABASE_PATH}"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
ADMIN_EMAIL = "yug@gmail.com"
DEFAULT_ADMIN_PASSWORD = "12345678"

class DBUser(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    password_hash = Column(String)
    role = Column(String, default="customer") # 'admin' or 'customer'
    tenant_id = Column(String, default="demo", nullable=False, index=True)
    is_platform_admin = Column(Boolean, default=False, nullable=False)

class DBCustomer(Base):
    __tablename__ = "customers"
    __table_args__ = (Index("ux_customers_tenant_customer_id", "tenant_id", "customer_id", unique=True),)
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(String, index=True, nullable=False)
    tenure = Column(Integer, nullable=False)
    monthly_charges = Column(Float, nullable=False)
    total_charges = Column(Float, nullable=False)
    contract = Column(String, nullable=False)
    internet_service = Column(String, default="Unknown")
    payment_method = Column(String, default="Unknown")
    paperless_billing = Column(String, default="Unknown")
    churn_probability = Column(Float, nullable=False)
    prediction = Column(Integer, nullable=False)
    risk_level = Column(String, nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    tenant_id = Column(String, default="demo", nullable=False, index=True)
    extra_data = Column(Text, default="{}", nullable=False)

class DBRAGDocument(Base):
    __tablename__ = "rag_documents"
    id = Column(String, primary_key=True)
    tenant_id = Column(String, nullable=False, index=True)
    customer_id = Column(String, nullable=False, index=True)
    document_type = Column(String, nullable=False)
    access_roles = Column(Text, nullable=False)
    source = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    embedding = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

class DBAIRequest(Base):
    __tablename__ = "ai_requests"
    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(String, nullable=False, index=True)
    user_id = Column(Integer, nullable=False, index=True)
    user_role = Column(String, nullable=False)
    customer_id = Column(String, nullable=False, index=True)
    question = Column(Text, nullable=False)
    question_vector = Column(Text, nullable=False)
    data_fingerprint = Column(String, nullable=False, index=True)
    response = Column(Text, nullable=False)
    source_ids = Column(Text, nullable=False)
    cache_hit = Column(Boolean, default=False, nullable=False)
    llm_called = Column(Boolean, default=False, nullable=False)
    status = Column(String, nullable=False)
    latency_ms = Column(Float, nullable=False)
    estimated_cost = Column(Float, default=0.0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

class DBDemoRequest(Base):
    __tablename__ = "demo_requests"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, index=True, nullable=False)
    status = Column(String, default="PENDING", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class DBAuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, nullable=True, index=True)
    role = Column(String, nullable=True)
    event = Column(String, nullable=False)
    method = Column(String, nullable=True)
    path = Column(String, nullable=True)
    status_code = Column(Integer, nullable=True)
    ip_address = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    tenant_id = Column(String, nullable=True, index=True)
    details = Column(Text, nullable=True)

Base.metadata.create_all(bind=engine)

def migrate_legacy_columns():
    required_columns = {
        "users": {
            "tenant_id": "VARCHAR NOT NULL DEFAULT 'demo'",
            "is_platform_admin": "BOOLEAN NOT NULL DEFAULT 0",
        },
        "customers": {
            "tenant_id": "VARCHAR NOT NULL DEFAULT 'demo'",
            "extra_data": "TEXT NOT NULL DEFAULT '{}'",
        },
        "audit_logs": {
            "tenant_id": "VARCHAR DEFAULT 'demo'",
            "details": "TEXT",
        },
    }
    inspector = inspect(engine)
    with engine.begin() as connection:
        for table, columns in required_columns.items():
            existing = {column["name"] for column in inspector.get_columns(table)}
            for name, definition in columns.items():
                if name not in existing:
                    connection.exec_driver_sql(f"ALTER TABLE {table} ADD COLUMN {name} {definition}")

    if engine.dialect.name == "sqlite":
        indexes = inspect(engine).get_indexes("customers")
        with engine.begin() as connection:
            for index in indexes:
                if index.get("unique") and index.get("column_names") == ["customer_id"]:
                    escaped_name = index["name"].replace('"', '""')
                    connection.exec_driver_sql(f'DROP INDEX "{escaped_name}"')
            indexes = inspect(engine).get_indexes("customers")
            if not any(index["name"] == "ix_customers_customer_id" for index in indexes):
                connection.exec_driver_sql("CREATE INDEX ix_customers_customer_id ON customers (customer_id)")
            if not any(
                index.get("unique") and index.get("column_names") == ["tenant_id", "customer_id"]
                for index in indexes
            ):
                connection.exec_driver_sql(
                    "CREATE UNIQUE INDEX ux_customers_tenant_customer_id ON customers (tenant_id, customer_id)"
                )

migrate_legacy_columns()

# Seed Admin User
def seed_admin():
    db = SessionLocal()
    admin = db.query(DBUser).filter(DBUser.email == ADMIN_EMAIL).first()
    if not admin:
        admin = DBUser(email=ADMIN_EMAIL, tenant_id="demo")
        db.add(admin)
        db.flush()

    for account in db.query(DBUser).all():
        if account.id != admin.id and (account.role.lower() == "admin" or account.is_platform_admin):
            if account.role.lower() == "admin":
                account.role = "support"
            account.is_platform_admin = False

    admin.password_hash = pwd_context.hash(os.getenv("RETAINIQ_ADMIN_PASSWORD", DEFAULT_ADMIN_PASSWORD))
    admin.role = "admin"
    admin.is_platform_admin = True
    db.commit()
    customer = db.query(DBUser).filter(DBUser.email == "customer@retainiq.com").first()
    if not customer:
        db.add(DBUser(
            email="customer@retainiq.com",
            password_hash=pwd_context.hash("customer123"),
            role="customer"
        ))
        db.commit()
    db.close()

seed_admin()

class LoginRequest(BaseModel):
    email: str
    password: str
    role: str = "customer"

class RegisterRequest(BaseModel):
    email: str
    password: str
    role: str = "customer"

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

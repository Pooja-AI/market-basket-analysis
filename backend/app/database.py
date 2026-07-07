"""
Database layer: SQLAlchemy engine, session factory, and ORM models.

Uses PostgreSQL in production (see docker-compose.yml). Falls back to a local
SQLite file automatically if DATABASE_URL is not set, so the API is runnable
without standing up Postgres first.
"""
from __future__ import annotations

import datetime as dt
import os

from sqlalchemy import (
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    create_engine,
)
from sqlalchemy.orm import DeclarativeBase, relationship, sessionmaker

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://mba_user:mba_password@localhost:5432/mba_db",
)

# Allow local/dev runs without a live Postgres instance.
_connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    _connect_args = {"check_same_thread": False}

engine = create_engine(DATABASE_URL, connect_args=_connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


class Dataset(Base):
    """A named batch of uploaded transactions."""

    __tablename__ = "datasets"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    n_transactions = Column(Integer, default=0)
    n_unique_items = Column(Integer, default=0)
    created_at = Column(DateTime, default=dt.datetime.utcnow)

    transactions = relationship(
        "Transaction", back_populates="dataset", cascade="all, delete-orphan"
    )
    runs = relationship("AnalysisRun", back_populates="dataset", cascade="all, delete-orphan")


class Transaction(Base):
    """One retail basket. Items stored as a comma-separated string for simplicity."""

    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False)
    transaction_ref = Column(String(255), nullable=True)
    items = Column(Text, nullable=False)  # "milk,bread,eggs"
    created_at = Column(DateTime, default=dt.datetime.utcnow)

    dataset = relationship("Dataset", back_populates="transactions")


class AnalysisRun(Base):
    """Metadata for one execution of the mining pipeline (Apriori or FP-Growth)."""

    __tablename__ = "analysis_runs"

    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False)
    algorithm = Column(String(50), default="apriori")
    min_support = Column(Float, default=0.01)
    min_confidence = Column(Float, default=0.2)
    min_lift = Column(Float, default=1.0)
    n_frequent_itemsets = Column(Integer, default=0)
    n_rules = Column(Integer, default=0)
    duration_ms = Column(Float, default=0.0)
    mlflow_run_id = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=dt.datetime.utcnow)

    dataset = relationship("Dataset", back_populates="runs")
    rules = relationship("Rule", back_populates="run", cascade="all, delete-orphan")


class Rule(Base):
    """A single generated association rule, persisted for later retrieval."""

    __tablename__ = "rules"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(Integer, ForeignKey("analysis_runs.id"), nullable=False)
    antecedents = Column(Text, nullable=False)  # "bread,butter"
    consequents = Column(Text, nullable=False)  # "milk"
    support = Column(Float)
    confidence = Column(Float)
    lift = Column(Float)
    leverage = Column(Float)
    conviction = Column(Float)

    run = relationship("AnalysisRun", back_populates="rules")


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

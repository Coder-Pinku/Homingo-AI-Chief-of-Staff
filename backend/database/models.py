from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Float, ForeignKey
from .database import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class Email(Base):
    __tablename__ = "emails"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    sender = Column(String)
    subject = Column(String)
    body = Column(Text)
    received_at = Column(DateTime, default=datetime.utcnow)
    summary = Column(Text, nullable=True)
    priority = Column(String, default="unknown")  # high | medium | low | unknown
    action_items = Column(Text, default="[]")      # JSON list of strings
    draft_reply = Column(Text, nullable=True)


class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    title = Column(String, nullable=False)
    due = Column(DateTime, nullable=True)
    priority = Column(String, default="medium")
    status = Column(String, default="todo")       # todo | doing | done
    kind = Column(String, default="task")         # task | bill | refund | form
    amount = Column(Float, nullable=True)
    source = Column(String, default="user")       # user | email
    created_at = Column(DateTime, default=datetime.utcnow)


class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    title = Column(String, nullable=False)
    start = Column(DateTime, nullable=False)
    end = Column(DateTime, nullable=False)
    location = Column(String, nullable=True)


class Reminder(Base):
    __tablename__ = "reminders"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    text = Column(String, nullable=False)
    remind_at = Column(DateTime, nullable=False)
    sent = Column(Boolean, default=False)


class Approval(Base):
    """Human-in-the-loop queue: risky actions wait here until the user approves."""
    __tablename__ = "approvals"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    action = Column(String, nullable=False)       # e.g. pay_bill, send_email
    description = Column(String, nullable=False)
    payload = Column(Text, default="{}")          # JSON
    status = Column(String, default="pending")    # pending | approved | rejected
    result = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Memory(Base):
    """Long-term facts about the user (preferences, family, recurring info)."""
    __tablename__ = "memories"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    fact = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_log"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, index=True)
    agent = Column(String)
    action = Column(String)
    detail = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

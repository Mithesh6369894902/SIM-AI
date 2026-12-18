from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from app.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(254), unique=True, nullable=False, index=True)
    display_name = Column(String(120), nullable=False, default="")
    password_hash = Column(String(256), nullable=True)
    auth_provider = Column(String(32), nullable=False, default="password")
    google_sub = Column(String(128), unique=True, nullable=True, index=True)
    is_active = Column(Boolean, nullable=False, default=True)
    email_verified = Column(Boolean, nullable=False, default=False)
    email_verified_at = Column(DateTime(timezone=True), nullable=True)
    daily_cloud_requests = Column(Integer, nullable=False, default=0)
    quota_reset_date = Column(String(16), nullable=False, default="")
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    sessions = relationship("UserSession", back_populates="user", cascade="all, delete-orphan")
    auth_tokens = relationship("AuthToken", back_populates="user", cascade="all, delete-orphan")


class AuthToken(Base):
    __tablename__ = "auth_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    purpose = Column(String(32), nullable=False, index=True)  # email_verify | password_reset
    token_hash = Column(String(128), unique=True, nullable=False, index=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    used_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    user = relationship("User", back_populates="auth_tokens")


class OAuthState(Base):
    __tablename__ = "oauth_states"

    id = Column(Integer, primary_key=True, index=True)
    provider = Column(String(32), nullable=False, default="google")
    state_hash = Column(String(128), unique=True, nullable=False, index=True)
    nonce = Column(String(128), nullable=False)
    code_verifier = Column(String(256), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    used_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class UserSession(Base):
    __tablename__ = "user_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    token_hash = Column(String(128), unique=True, nullable=False, index=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    revoked_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    user = relationship("User", back_populates="sessions")


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    title = Column(String(200), nullable=False, default="New Conversation")
    is_pinned = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    messages = relationship(
        "Message",
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="Message.created_at",
    )


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(
        Integer, ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    role = Column(String(32), nullable=False)  # user | assistant | system
    content = Column(Text, nullable=False)
    capability_id = Column(String(64), nullable=True)
    metadata_json = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    conversation = relationship("Conversation", back_populates="messages")


class Intention(Base):
    __tablename__ = "intentions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    title = Column(String(200), nullable=False)
    goal = Column(Text, nullable=False)
    constraints_json = Column(Text, nullable=False, default="[]")
    status = Column(String(64), nullable=False, default="created")
    progress = Column(Float, nullable=False, default=0.0)
    completion_evidence = Column(Text, nullable=True)
    is_demo = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    requirements = relationship(
        "Requirement",
        back_populates="intention",
        cascade="all, delete-orphan",
        order_by="Requirement.created_at",
    )
    contents = relationship(
        "SavedContent",
        back_populates="intention",
    )


class Requirement(Base):
    __tablename__ = "requirements"

    id = Column(Integer, primary_key=True, index=True)
    intention_id = Column(
        Integer, ForeignKey("intentions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    description = Column(Text, nullable=False)
    category = Column(String(64), nullable=False, default="missing_step")
    status = Column(String(32), nullable=False, default="unresolved")  # unresolved | resolved
    resolved_by_content_id = Column(
        Integer, ForeignKey("saved_contents.id", ondelete="SET NULL"), nullable=True
    )
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    intention = relationship("Intention", back_populates="requirements")


class SavedContent(Base):
    __tablename__ = "saved_contents"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    title = Column(String(250), nullable=False)
    text = Column(Text, nullable=False)
    source_url = Column(String(1000), nullable=True)
    platform = Column(String(64), nullable=False, default="Manual")
    timestamp = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    user_purpose = Column(Text, nullable=True)
    intention_id = Column(
        Integer, ForeignKey("intentions.id", ondelete="SET NULL"), nullable=True, index=True
    )
    concepts_json = Column(Text, nullable=False, default="[]")
    embedding_json = Column(Text, nullable=True)
    is_demo = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    intention = relationship("Intention", back_populates="contents")


class KnowledgeDeltaRecord(Base):
    __tablename__ = "knowledge_deltas"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    content_id = Column(
        Integer, ForeignKey("saved_contents.id", ondelete="CASCADE"), nullable=False, index=True
    )
    intention_id = Column(
        Integer, ForeignKey("intentions.id", ondelete="SET NULL"), nullable=True
    )
    repeated_concepts_json = Column(Text, nullable=False, default="[]")
    new_concepts_json = Column(Text, nullable=False, default="[]")
    complementary_json = Column(Text, nullable=False, default="[]")
    conflicting_json = Column(Text, nullable=False, default="[]")
    unsupported_json = Column(Text, nullable=False, default="[]")
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class AppSetting(Base):
    __tablename__ = "app_settings"

    key = Column(String(100), primary_key=True)
    value = Column(Text, nullable=False)

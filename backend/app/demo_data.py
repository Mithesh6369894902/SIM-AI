"""Explicitly labelled demonstration dataset covering all 15 INTENTRA capabilities."""

import json
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from app.engines.embeddings import embedding_engine
from app.engines.knowledge_delta import extract_concepts
from app.models import Intention, KnowledgeDeltaRecord, Requirement, SavedContent


def load_demo_dataset(db: Session) -> dict[str, int]:
    """Idempotently load explicitly labelled demo social posts (zero predefined/demo goals)."""
    existing_demo = db.query(SavedContent).filter(SavedContent.is_demo.is_(True)).count()
    if existing_demo > 0:
        return {
            "intentions_created": 0,
            "contents_created": 0,
            "requirements_created": 0,
            "already_loaded": 1,
        }

    now = datetime.now(timezone.utc)

    # Zero predefined or demonstration goals — users define their own goals.
    demo_contents = [
        {
            "title": "[DEMO] FastAPI Deployment Thread (Incomplete Steps 1 & 3)",
            "text": (
                "Step 1: Create a Python 3.11 virtual environment and install fastapi and uvicorn. "
                "Step 3: Run uvicorn app.main:app --host 127.0.0.1 --port 8000. "
                "Part 2 with CORS and database migrations is in my link in bio!"
            ),
            "source_url": "https://example.com/demo/fastapi-thread-1",
            "platform": "X / Twitter",
            "days_ago": 14,
            "user_purpose": "Remember how to deploy my FastAPI backend cleanly.",
            "intention_id": None,
        },
        {
            "title": "[DEMO] Why You Should ALWAYS Use Microservices + NoSQL",
            "text": (
                "Stop using SQLite and monoliths! Every serious developer must use microservices and NoSQL from day one. "
                "Guaranteed 100% scalability with zero downsides. Trust me."
            ),
            "source_url": "https://example.com/demo/microservices-hype",
            "platform": "LinkedIn",
            "days_ago": 10,
            "user_purpose": "Check if my SQLite + FastAPI architecture is okay for an internship demo.",
            "intention_id": None,
        },
        {
            "title": "[DEMO] Why SQLite + Monolith is Ideal for Local-First AI Apps",
            "text": (
                "For single-node and local-first AI tools, avoid microservices overhead. Use SQLite with foreign keys "
                "and parameterized SQLAlchemy queries. Fast, zero-cost, and easy to test."
            ),
            "source_url": "https://example.com/demo/sqlite-monolith-guide",
            "platform": "Reddit",
            "days_ago": 5,
            "user_purpose": "Validate local-first database choice against conflicting LinkedIn advice.",
            "intention_id": None,
        },
        {
            "title": "[DEMO] Duplicate Tip: Python venv & Uvicorn Basics",
            "text": (
                "Step 1: Create a Python virtual environment with python -m venv venv. "
                "Install fastapi and uvicorn, then start the server on localhost."
            ),
            "source_url": "https://example.com/demo/python-venv-repost",
            "platform": "YouTube",
            "days_ago": 3,
            "user_purpose": "Saved again while scrolling without realizing I already had this.",
            "intention_id": None,
        },
        {
            "title": "[DEMO] Asyncio & HTTPX Client Lifespan Notes",
            "text": (
                "Assumes you already understand Python coroutines and await. "
                "How do you avoid opening a new TCP connection on every Ollama streaming call? "
                "Reuse an httpx.AsyncClient or configure explicit timeouts."
            ),
            "source_url": "https://example.com/demo/async-httpx-notes",
            "platform": "Instagram",
            "days_ago": 7,
            "user_purpose": "Learn async HTTP streaming for local LLM apps.",
            "intention_id": None,
        },
        {
            "title": "[DEMO] Shared Link from Teammate: Ambiguous Review DM",
            "text": (
                "Hey, looks interesting I guess, maybe we can circle back after the demo if it scales? "
                "Not sure if we need the graph or just the dashboard."
            ),
            "source_url": None,
            "platform": "Slack / DM",
            "days_ago": 2,
            "user_purpose": "Clarify what my teammate actually wants changed before demo day.",
            "intention_id": None,
        },
    ]

    created_contents: list[SavedContent] = []
    for item in demo_contents:
        concepts = extract_concepts(f"{item['title']} {item['text']}")
        emb = embedding_engine.embed_text(f"{item['title']}\n{item['text']}\n{item['user_purpose']}")
        sc = SavedContent(
            title=item["title"],
            text=item["text"],
            source_url=item["source_url"],
            platform=item["platform"],
            timestamp=now - timedelta(days=item["days_ago"]),
            user_purpose=item["user_purpose"],
            intention_id=item["intention_id"],
            concepts_json=json.dumps(concepts),
            embedding_json=json.dumps(emb),
            is_demo=True,
        )
        db.add(sc)
        db.flush()
        created_contents.append(sc)

    # Record a Knowledge Delta entry for the duplicate/conflicting demo items
    db.add(
        KnowledgeDeltaRecord(
            content_id=created_contents[3].id,
            intention_id=None,
            repeated_concepts_json=json.dumps(["python", "fastapi", "uvicorn", "step"]),
            new_concepts_json=json.dumps(["localhost"]),
            complementary_json=json.dumps(["Reinforces local binding on 127.0.0.1."]),
            conflicting_json=json.dumps([]),
            unsupported_json=json.dumps([]),
        )
    )
    db.add(
        KnowledgeDeltaRecord(
            content_id=created_contents[2].id,
            intention_id=None,
            repeated_concepts_json=json.dumps(["sqlite"]),
            new_concepts_json=json.dumps(["monolith", "sqlalchemy", "local"]),
            complementary_json=json.dumps(["Provides concrete local-first architecture rationale."]),
            conflicting_json=json.dumps(["Conflicts with LinkedIn post advocating mandatory microservices + NoSQL."]),
            unsupported_json=json.dumps([]),
        )
    )

    db.commit()
    return {
        "intentions_created": 0,
        "contents_created": len(created_contents),
        "requirements_created": 0,
        "already_loaded": 0,
    }


def clear_demo_dataset(db: Session) -> dict[str, int]:
    """Remove only explicitly labelled demo records."""
    deleted_contents = db.query(SavedContent).filter(SavedContent.is_demo.is_(True)).delete()
    deleted_intentions = db.query(Intention).filter(Intention.is_demo.is_(True)).delete()
    db.commit()
    return {
        "deleted_contents": deleted_contents,
        "deleted_intentions": deleted_intentions,
    }

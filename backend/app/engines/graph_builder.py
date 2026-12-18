"""NetworkX-based Knowledge Graph builder for Intentions, Saved Content, Concepts, and Requirements."""

import json
import networkx as nx
from sqlalchemy.orm import Session

from app.auth import owner_filter
from app.models import Intention, Requirement, SavedContent


def build_knowledge_graph(db: Session, owner_id: int | None = None) -> dict:
    G = nx.Graph()

    intentions = db.query(Intention).filter(owner_filter(Intention.user_id, owner_id)).all()
    contents = db.query(SavedContent).filter(owner_filter(SavedContent.user_id, owner_id)).all()
    int_ids = [i.id for i in intentions]
    requirements = (
        db.query(Requirement).filter(Requirement.intention_id.in_(int_ids)).all() if int_ids else []
    )

    nodes: list[dict] = []
    edges: list[dict] = []

    for intent in intentions:
        nid = f"intent_{intent.id}"
        G.add_node(nid, label=intent.title, type="intention", status=intent.status)
        nodes.append({
            "id": nid,
            "label": intent.title,
            "type": "intention",
            "status": intent.status,
            "platform": None,
        })

    for req in requirements:
        rid = f"req_{req.id}"
        iid = f"intent_{req.intention_id}"
        G.add_node(rid, label=req.description[:60], type="requirement", status=req.status)
        nodes.append({
            "id": rid,
            "label": req.description[:60] + ("..." if len(req.description) > 60 else ""),
            "type": "requirement",
            "status": req.status,
            "platform": None,
        })
        if G.has_node(iid):
            G.add_edge(iid, rid, relation="requires")
            edges.append({"source": iid, "target": rid, "relation": "requires"})

    concept_counts: dict[str, int] = {}
    content_concepts: list[tuple[str, list[str]]] = []

    for item in contents:
        cid = f"content_{item.id}"
        G.add_node(cid, label=item.title, type="content", platform=item.platform)
        nodes.append({
            "id": cid,
            "label": item.title,
            "type": "content",
            "status": None,
            "platform": item.platform,
        })
        if item.intention_id and G.has_node(f"intent_{item.intention_id}"):
            iid = f"intent_{item.intention_id}"
            G.add_edge(cid, iid, relation="supports")
            edges.append({"source": cid, "target": iid, "relation": "supports"})

        try:
            concepts = json.loads(item.concepts_json or "[]")
        except Exception:
            concepts = []
        content_concepts.append((cid, concepts[:6]))
        for c in concepts[:6]:
            concept_counts[c] = concept_counts.get(c, 0) + 1

    # Add top shared/relevant concept nodes to keep graph readable
    top_concepts = {
        c for c, _ in sorted(concept_counts.items(), key=lambda kv: -kv[1])[:24]
    }
    for c in top_concepts:
        knid = f"concept_{c}"
        G.add_node(knid, label=c, type="concept")
        nodes.append({
            "id": knid,
            "label": c,
            "type": "concept",
            "status": None,
            "platform": None,
        })

    for cid, concepts in content_concepts:
        for c in concepts:
            if c in top_concepts:
                knid = f"concept_{c}"
                G.add_edge(cid, knid, relation="mentions")
                edges.append({"source": cid, "target": knid, "relation": "mentions"})

    return {
        "nodes": nodes,
        "edges": edges,
        "stats": {
            "total_nodes": G.number_of_nodes(),
            "total_edges": G.number_of_edges(),
            "intentions": len(intentions),
            "contents": len(contents),
            "requirements": len(requirements),
            "concepts": len(top_concepts),
        },
    }

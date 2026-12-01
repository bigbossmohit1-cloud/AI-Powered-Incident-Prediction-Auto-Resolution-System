"""Train lightweight text classifiers and recurring-pattern clusters."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

import numpy as np
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from incident_ai.config import INCIDENT_DATA_CSV, RANDOM_SEED, SYNTHETIC_TICKET_COUNT
from incident_ai.data import CATEGORIES, PRIORITY_NAMES, generate_tickets, load_csv


def ticket_text(ticket: dict[str, Any]) -> str:
    return f"{ticket.get('short_description', '')} {ticket.get('description', '')}".strip()


class IncidentModel:
    """Category/priority prediction, routing hints, and TF-IDF clustering."""

    def __init__(self, records: list[dict[str, str]] | None = None, seed: int = RANDOM_SEED):
        self.records = records or (load_csv(INCIDENT_DATA_CSV) if INCIDENT_DATA_CSV else generate_tickets(SYNTHETIC_TICKET_COUNT, seed))
        self.seed = seed
        self._train()

    def _train(self) -> None:
        texts = [ticket_text(row) for row in self.records]
        categories = [row["category"] for row in self.records]
        priorities = [row["priority"] for row in self.records]
        indexes = np.arange(len(texts))
        train_idx, test_idx = train_test_split(indexes, test_size=0.2, random_state=self.seed, stratify=categories)

        self.category_model = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=20_000, sublinear_tf=True)),
            ("classifier", LogisticRegression(max_iter=500, class_weight="balanced", random_state=self.seed)),
        ])
        self.priority_model = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=20_000, sublinear_tf=True)),
            ("classifier", LogisticRegression(max_iter=500, class_weight="balanced", random_state=self.seed)),
        ])
        self.category_model.fit([texts[i] for i in train_idx], [categories[i] for i in train_idx])
        self.priority_model.fit([texts[i] for i in train_idx], [priorities[i] for i in train_idx])

        cat_predictions = self.category_model.predict([texts[i] for i in test_idx])
        priority_predictions = self.priority_model.predict([texts[i] for i in test_idx])
        self.metrics = {"holdout_ticket_count": int(len(test_idx)), "category_accuracy": float(accuracy_score([categories[i] for i in test_idx], cat_predictions)), "priority_accuracy": float(accuracy_score([priorities[i] for i in test_idx], priority_predictions))}

        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=20_000, sublinear_tf=True)
        matrix = self.vectorizer.fit_transform(texts)
        cluster_count = min(8, max(2, len(self.records) // 10))
        self.cluster_model = KMeans(n_clusters=cluster_count, random_state=self.seed, n_init=10)
        labels = self.cluster_model.fit_predict(matrix)

        by_cluster: dict[int, list[dict[str, str]]] = defaultdict(list)
        for label, record in zip(labels, self.records):
            by_cluster[int(label)].append(record)
        self.cluster_summaries = {}
        for label, rows in by_cluster.items():
            category_counts = Counter(row["category"] for row in rows)
            priority_counts = Counter(row["priority"] for row in rows)
            self.cluster_summaries[label] = {"ticket_count": len(rows), "top_category": category_counts.most_common(1)[0][0], "top_priority": priority_counts.most_common(1)[0][0], "common_root_cause": Counter(row.get("root_cause", "unknown") for row in rows).most_common(1)[0][0]}

    def predict(self, ticket: dict[str, Any]) -> dict[str, Any]:
        text = ticket_text(ticket)
        category_probs = self.category_model.predict_proba([text])[0]
        category_classes = self.category_model.named_steps["classifier"].classes_
        category_index = int(np.argmax(category_probs))
        category = str(category_classes[category_index])

        priority_probs = self.priority_model.predict_proba([text])[0]
        priority_classes = self.priority_model.named_steps["classifier"].classes_
        priority_index = int(np.argmax(priority_probs))
        priority = str(priority_classes[priority_index])

        category_info = CATEGORIES.get(category, {})
        matched = [row for row in self.records if row.get("category") == category]
        root_cause = Counter(row.get("root_cause", "Needs investigation") for row in matched).most_common(1)[0][0] if matched else "Needs investigation"
        resolution_hint = category_info.get("fixes", ["Investigate using the team's approved runbook."])[0]
        cluster_id = int(self.cluster_model.predict(self.vectorizer.transform([text]))[0])
        return {"category": category, "category_confidence": round(float(category_probs[category_index]), 4), "priority": priority, "priority_name": PRIORITY_NAMES.get(priority, priority), "priority_confidence": round(float(priority_probs[priority_index]), 4), "assignment_group": category_info.get("group", "Service Desk"), "root_cause_hint": root_cause, "resolution_hint": resolution_hint, "cluster_id": cluster_id, "human_review_required": True}

    def clusters(self) -> list[dict[str, Any]]:
        return [{"cluster_id": key, **value} for key, value in sorted(self.cluster_summaries.items())]

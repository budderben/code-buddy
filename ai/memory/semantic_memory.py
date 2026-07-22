"""
Semantic Memory module for code-Buddy.
Retrieves relevant contextual memories from SQLite conversation logs and system history using keyword indexing and similarity matching.
"""
from typing import List, Dict, Any
from database.db_manager import DatabaseManager
from database.models import Message

class SemanticMemory:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def find_relevant_messages(self, query: str, limit: int = 5) -> List[Message]:
        """Search past messages for matches to the user's prompt."""
        terms = [t.strip().lower() for t in query.split() if len(t.strip()) > 3]
        if not terms:
            return []

        results = []
        for term in terms[:3]:
            matches = self.db.search_messages(term)
            for m in matches:
                if m not in results:
                    results.append(m)

        return results[:limit]

    def build_context_prompt(self, query: str) -> str:
        """Construct a context prefix based on relevant past memories."""
        rel_messages = self.find_relevant_messages(query)
        if not rel_messages:
            return ""

        context_lines = ["Relevant context from user history:"]
        for msg in rel_messages:
            context_lines.append(f"- [{msg.sender.upper()}]: {msg.content[:150]}")

        return "\n".join(context_lines)

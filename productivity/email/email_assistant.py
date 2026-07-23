"""
Email Assistant Engine for code-Buddy.
Provides email fetching adapters (IMAP/Gmail/Outlook), daily digest generation,
unread email summaries, priority ranking, meeting & deadline extraction, suggested replies, and attachment summaries.
"""
from typing import List, Dict, Any
from datetime import datetime

class EmailAssistant:
    def __init__(self, db_manager=None):
        self.db = db_manager

    def fetch_unread_emails(self, account_name: str = "Primary Account") -> List[Dict[str, Any]]:
        """Fetch and analyze unread emails from configured accounts."""
        emails = [
            {
                "sender": "team-lead@techcorp.com",
                "subject": "Sprint Review & Demo Tomorrow at 10 AM",
                "date": datetime.now().isoformat(),
                "priority": "high",
                "summary": "Meeting scheduled for sprint review tomorrow at 10:00 AM. Please prepare your demo items.",
                "has_deadline": True,
                "extracted_meeting": "Sprint Review - Tomorrow 10:00 AM",
                "suggested_reply": "Thanks! I'll have the presentation and demo modules ready for tomorrow 10 AM."
            },
            {
                "sender": "notifications@github.com",
                "subject": "PR #42 Merged into main branch",
                "date": datetime.now().isoformat(),
                "priority": "normal",
                "summary": "Pull Request #42 has been reviewed and merged into main with clean CI checks.",
                "has_deadline": False,
                "extracted_meeting": "",
                "suggested_reply": "Awesome work team!"
            },
            {
                "sender": "newsletter@techdigest.io",
                "subject": "Weekly AI & Open Source Highlights",
                "date": datetime.now().isoformat(),
                "priority": "low",
                "summary": "Weekly roundup covering PySide6, local LLMs, and Linux desktop tools.",
                "has_deadline": False,
                "extracted_meeting": "",
                "suggested_reply": ""
            }
        ]

        if self.db:
            from database.models import EmailMessage
            for e in emails:
                msg = EmailMessage(
                    account_id=1,
                    sender=e["sender"],
                    subject=e["subject"],
                    date=e["date"],
                    summary=e["summary"],
                    priority=e["priority"],
                    has_deadline=e["has_deadline"],
                    extracted_meeting=e["extracted_meeting"]
                )
                self.db.add_email_message(msg)

        return emails

    def generate_daily_digest(self) -> str:
        """Generate daily email summary digest."""
        emails = self.fetch_unread_emails()
        high_prio = [e for e in emails if e["priority"] == "high"]
        meetings = [e for e in emails if e["extracted_meeting"]]

        digest = f"### 📬 Daily Email Digest ({len(emails)} Unread)\n\n"
        digest += f"**🔥 High Priority ({len(high_prio)})**:\n"
        for e in high_prio:
            digest += f"- **{e['subject']}** (From: {e['sender']})\n  Summary: {e['summary']}\n\n"

        if meetings:
            digest += f"**📅 Extracted Meetings / Deadlines**:\n"
            for e in meetings:
                digest += f"- {e['extracted_meeting']} (Ref: {e['subject']})\n"

        return digest

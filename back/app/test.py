import os.path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

import base64
import re
from typing import Any

from app.schemas import Entreprise

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]


def get_full_body(payload: dict[str, Any]) -> str:
    """Parcourt le payload Gmail pour extraire et décoder le corps du mail."""
    plain_text = ""
    html_text = ""

    def walk(part: dict[str, Any]) -> None:
        nonlocal plain_text, html_text
        mime_type = part.get("mimeType", "")
        data = part.get("body", {}).get("data")

        if data:
            # Gmail utilise du base64url parfois sans padding '='
            padded = data + "=" * (-len(data) % 4)
            decoded = base64.urlsafe_b64decode(padded).decode("utf-8", errors="replace")

            if mime_type == "text/plain" and not plain_text:
                plain_text = decoded
            elif mime_type == "text/html" and not html_text:
                html_text = decoded

        for sub_part in part.get("parts", []):
            walk(sub_part)

    walk(payload)

    # Priorité au texte brut ; sinon on nettoie sommairement le HTML
    if plain_text:
        return plain_text.strip()
    if html_text:
        clean = re.sub(r"<[^>]+>", " ", html_text)
        return re.sub(r"\s+", " ", clean).strip()
    return ""

def get_gmail_service():
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as token:
            token.write(creds.to_json())
    return build("gmail", "v1", credentials=creds)

def list_recent_emails(max_results=10):
    service = get_gmail_service()
    results = service.users().messages().list(
        userId="me",
        q="in:inbox",  # tu peux filtrer ex: "newer_than:7d -category:promotions"
        maxResults=max_results
    ).execute()

    messages = results.get("messages", [])
    for msg in messages[:1]:
        detail = service.users().messages().get(
            userId="me",
            id=msg["id"],
            format="full",
        ).execute()
        headers = {h["name"]: h["value"] for h in detail["payload"]["headers"]}
        entreprise = Entreprise(
            entreprise=headers.get("From", "Inconnu"),
            statut="En cours",
            message_ids_traites=[msg["id"]],
            thread_id=msg["threadId"],
            from_addr=headers.get("From"),
            subject=headers.get("Subject"),
            date=headers.get("Date")
        )
        print(entreprise)
        # print({
        #     "message_id": msg["id"],
        #     "thread_id": msg["threadId"],
        #     "from": headers.get("From"),
        #     "subject": headers.get("Subject"),
        #     "date": headers.get("Date"),
        #     # "body": get_full_body(detail["payload"])
        # })

if __name__ == "__main__":
    list_recent_emails()

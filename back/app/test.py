import os.path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from langchain_ollama import ChatOllama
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
            padded = data + "=" * (-len(data) % 4)
            decoded = base64.urlsafe_b64decode(padded).decode("utf-8", errors="replace")

            if mime_type == "text/plain" and not plain_text:
                plain_text = decoded
            elif mime_type == "text/html" and not html_text:
                html_text = decoded

        for sub_part in part.get("parts", []):
            walk(sub_part)

    walk(payload)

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
        q="in:inbox",
        maxResults=max_results
    ).execute()

    messages = results.get("messages", [])
    return messages

def extract_email_body(message_id: str) -> str:
    service = get_gmail_service()
    detail = service.users().messages().get(
        userId="me",
        id=message_id,
        format="full",
    ).execute()
    return get_full_body(detail["payload"])

def is_job_related(email_body: str) -> bool:
    model = ChatOllama(model="qwen3:8b", base_url="http://localhost:11434", temperature=0)
    prompt = f"""
    Détermine si le contenu de ce mail est lié à une candidature ou un processus de recrutement.
    Réponds uniquement par "Oui" ou "Non".

    Mail:
    {email_body}
    """
    response = model.invoke([{"role": "user", "content": prompt}])
    print(response.content.strip().lower())
    return response.content.strip().lower() == "oui"

def analyze_email_with_ollama(email_body: str):
    if not is_job_related(email_body):
        return {}
    model = ChatOllama(model="qwen3:8b", base_url="http://localhost:11434", temperature=0, reasoning=False,
        num_ctx=8192).with_structured_output(
        Entreprise, method="json_mode", include_raw=True
    )
    prompt = f"""
    Analyse le contenu de ce mail et retourne un JSON avec les champs suivants:
    - entreprise: nom de l'entreprise
    - poste: poste recherché
    - contact: contact dans l'entreprise
    - statut: Entretien, Refus, A relancer, Accepté, En cours, À vérifier
    - date_dernier_message: date du dernier message (format YYYY-MM-DD)
    - resume: résumé de la candidature
    - date_prochaine_relance: date de la prochaine relance (format YYYY-MM-DD)
    - date_derniere_notif: date de la dernière notification (format YYYY-MM-DD)

    Voici le mail à analyser:
    {email_body}
    """
    response = model.invoke([{"role": "user", "content": prompt}])
    try:
        return response["parsed"]
    except Exception as e:
        print(f"Erreur lors de l'analyse du mail: {e}")
        return {}

def main():
    messages = list_recent_emails()
    email_body = extract_email_body(messages[0]["id"])
    print(analyze_email_with_ollama(email_body))

if __name__ == "__main__":
    main()

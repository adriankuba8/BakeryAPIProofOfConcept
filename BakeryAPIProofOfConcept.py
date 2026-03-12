# pip install - -upgrade google-api-python-client google-auth-httplib2 google-auth-oauthlib

# IMPORTING LIBRARIES.
import base64
from datetime import datetime
from googleapiclient.discovery import build
import pickle
from google_auth_oauthlib.flow import InstalledAppFlow
from email.mime.text import MIMEText
import os
from google.auth.transport.requests import Request


# DEFINING API PERMISSIONS.
SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets.readonly',
    'https://www.googleapis.com/auth/gmail.send'
]


# LOGIN AND SIGNUP FLOW
def authenticate():
    creds = None
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'client_secretssample.json', SCOPES)
            creds = flow.run_local_server(port=0)

        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)

    return creds


# SPREADSHEET CONFIGURATION
SPREADSHEET_ID = 'SAMPLE_SPREADSHEET_ID'
RANGE_NAME = 'SAMPLE_SHEET_NAME!A2:Z'


# READING SPREADSHEET DATA.
def get_rows(creds):
    service = build('sheets', 'v4', credentials=creds)
    sheet = service.spreadsheets()
    result = sheet.values().get(
        spreadsheetId=SPREADSHEET_ID,
        range=RANGE_NAME
    ).execute()

    return result.get('values', [])


# EMAIL SENDING FUNCTION.
def send_email(creds, to, subject, body):
    service = build('gmail', 'v1', credentials=creds)
    message = MIMEText(body)
    message['to'] = to
    message['subject'] = subject

    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()

    service.users().messages().send(
        userId='me',
        body={'raw': raw}
    ).execute()


# MAIN PROGRAM LOGIC.
def main():
    creds = authenticate()
    rows = get_rows(creds)

    today = datetime.today().date()

    for row in rows:
        if not row:
            continue
        name = row[2] if len(row) > 2 else None
        email = row[4] if len(row) > 4 else None
        date_str = row[6] if len(row) > 6 else None

        if not email:
            print(f"Skipping row with missing email: {row}")
            continue

        if not date_str:
            print(f"Skipping row with missing date: {row}")
            continue
        try:
            trigger_date = datetime.strptime(date_str, "%Y/%m/%d").date()
        except ValueError:
            print(f"Invalid date format in row: {row}")
            continue

        if trigger_date == today:
            body = f"""Dear {name}, 

        This is your automated reminder that today is the final day of your bread subscription. We hope you enjoyed your delicious bread! If you'd like to renew your subscription, please visit or contact us.

        Best wishes, 
        The Bakery team. 
        """
            send_email(
                creds,
                email,
                "Automated Reminder",
                body
            )


if __name__ == "__main__":
    main()

from flask import Flask, request, redirect
from google_auth_oauthlib.flow import Flow
import os
from storage import save_state, get_phone_for_state, save_creds_for_user
from whatsapp_utils import send_whatsapp_text
from drive_utils import build_drive_service, upload_sample_files

OAUTH_REDIRECT = os.getenv("OAUTH_REDIRECT_URI")
BASE_URL = os.getenv("BASE_URL")
SCOPES = ["https://www.googleapis.com/auth/drive"]


def create_authorize_url_for(phone):
    return f"{BASE_URL}/authorize?user={phone}"


def register_routes(app: Flask):
    @app.route("/authorize")
    def authorize():
        user = request.args.get("user")
        if not user:
            return "Missing user", 400

        flow = Flow.from_client_secrets_file(
            "client_secret.json", scopes=SCOPES, redirect_uri=OAUTH_REDIRECT
        )
        auth_url, state = flow.authorization_url(
            access_type="offline", include_granted_scopes="true", prompt="consent"
        )
        save_state(state, user)

        print("=== Google OAuth URL ===")
        print(auth_url)
        print("=======================")

        return redirect(auth_url)

    @app.route("/oauth2callback")
    def oauth2callback():
        state = request.args.get("state")
        phone = get_phone_for_state(state)
        if not phone:
            return "Unknown state", 400

        flow = Flow.from_client_secrets_file(
            "client_secret.json", scopes=SCOPES, redirect_uri=OAUTH_REDIRECT
        )
        flow.fetch_token(authorization_response=request.url)
        creds = flow.credentials

        creds_dict = {
            "token": creds.token,
            "refresh_token": creds.refresh_token,
            "token_uri": creds.token_uri,
            "client_id": creds.client_id,
            "client_secret": creds.client_secret,
            "scopes": creds.scopes,
        }
        save_creds_for_user(phone, creds_dict)

        try:

            service = build_drive_service(creds_dict)

            #  Upload sample files to confirm access and provide test files
            upload_sample_files(service)

            # WhatsApp message confirmation
            send_whatsapp_text(
                phone,
                " Google Drive connected and sample files uploaded.\n"
                "You can now use LIST, DELETE, MOVE, RENAME, SUMMARY operations."
            )
        except Exception as e:
            print("Error uploading sample files or sending message:", e)
            send_whatsapp_text(
                phone, " Google Drive connected, but sample file upload failed."
            )

        return "Authorized. You can close this page."


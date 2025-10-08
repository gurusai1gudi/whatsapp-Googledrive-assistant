from flask import Flask, request
from werkzeug.middleware.proxy_fix import ProxyFix
import os
from dotenv import load_dotenv

from whatsapp_utils import send_whatsapp_text
import storage
from oauth_handlers import register_routes, create_authorize_url_for
from drive_utils import build_drive_service, list_files_in_folder
from drive_utils import (
    build_drive_service,
    list_files_in_folder,
    upload_bytes_to_folder,
    delete_file,
    move_file,
    rename_file,
    summarize_folder,
)


load_dotenv()

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_port=1)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "mysecret123")

register_routes(app)

@app.route("/webhook", methods=["POST"])
@app.route("/webhook", methods=["POST"])
def whatsapp_webhook():
    sender = request.form.get("From")
    msg_body = request.form.get("Body", "").strip()
    print(f"Incoming from {sender}: {msg_body}")

    try:
        creds = storage.get_creds_for_user(sender)
        if not creds:
            send_whatsapp_text(sender, "Please CONNECT first.")
            return "OK", 200

        service = build_drive_service(creds)

        # ------------------------
        # CONNECT
        if msg_body.upper().startswith("CONNECT"):
            send_whatsapp_text(sender, f"Click to connect Google Drive:\n{create_authorize_url_for(sender)}")

        # ------------------------
        # LIST foldername
        elif msg_body.upper().startswith("LIST"):
            folder_name = msg_body[5:].strip()
            files = list_files_in_folder(service, folder_name)
            if not files:
                send_whatsapp_text(sender, f"No files found in '{folder_name}'")
            else:
                msg = "\n".join([f"{f['name']}" for f in files])
                send_whatsapp_text(sender, f"Files in '{folder_name}':\n{msg[:1500]}")

        # ------------------------
        # DELETE folder/filename
        elif msg_body.upper().startswith("DELETE"):
            try:
                _, path = msg_body.split(" ", 1)
                folder_name, filename = path.split("/", 1)
                result = delete_file(service, folder_name.strip(), filename.strip())
                send_whatsapp_text(sender, result)
            except Exception as e:
                send_whatsapp_text(sender, f"⚠️ DELETE error: {e}")

        # ------------------------
        # MOVE srcfolder/filename destfolder
        elif msg_body.upper().startswith("MOVE"):
            try:
                _, path = msg_body.split(" ", 1)
                parts = path.split()
                src_file = parts[0]
                dest_folder = parts[1]
                src_folder, filename = src_file.split("/", 1)
                result = move_file(service, src_folder.strip(), filename.strip(), dest_folder.strip())
                send_whatsapp_text(sender, result)
            except Exception as e:
                send_whatsapp_text(sender, f"⚠️ MOVE error: {e}")

        # ------------------------
        # RENAME oldname newname
        elif msg_body.upper().startswith("RENAME"):
            try:
                _, old_name, new_name = msg_body.split()
                result = rename_file(service, old_name.strip(), new_name.strip())
                send_whatsapp_text(sender, result)
            except Exception as e:
                send_whatsapp_text(sender, f"⚠️ RENAME error: {e}")

        # ------------------------
        # UPLOAD /folder (file should be attached)
        elif msg_body.upper().startswith("UPLOAD"):
            send_whatsapp_text(sender, "✅ Please attach a file and send with message: UPLOAD /foldername")

        # ------------------------
        else:
            send_whatsapp_text(sender, "Hi! Send:\n1️⃣ CONNECT – to link Google Drive\n2️⃣ LIST foldername – to list files\n3️⃣ DELETE folder/file – to delete file\n4️⃣ MOVE folder/file destfolder – move file\n5️⃣ RENAME oldname newname – rename file")

    except Exception as e:
        print("Webhook error:", e)

    return "OK", 200




@app.route("/")
def index():
    return "✅ Flask + ngrok + Google Drive bot is running in TEST_MODE!"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

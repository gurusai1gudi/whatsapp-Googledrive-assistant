from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
from googleapiclient.http import MediaIoBaseUpload
import io
import os
from ai_utils import summarize_text

# ==============================
# 🔹 Build Drive Service
# ==============================
def build_drive_service(creds_dict):
    creds = Credentials(
        token=creds_dict.get("token"),
        refresh_token=creds_dict.get("refresh_token"),
        token_uri=creds_dict.get("token_uri"),
        client_id=creds_dict.get("client_id"),
        client_secret=creds_dict.get("client_secret"),
        scopes=creds_dict.get("scopes"),
    )
    if not creds.valid and creds.refresh_token:
        creds.refresh(Request())
    return build("drive", "v3", credentials=creds)


# ==============================
# 🔹 Folder Utilities
# ==============================
def find_folder_id(service, folder_name, create_if_missing=True):
    """Find folder ID by name or create if missing."""
    q = f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
    res = service.files().list(q=q, fields="files(id,name)").execute()
    files = res.get("files", [])
    if files:
        return files[0]['id']

    if create_if_missing:
        folder = service.files().create(
            body={"name": folder_name, "mimeType": "application/vnd.google-apps.folder"},
            fields="id"
        ).execute()
        print(f"📁 Created folder '{folder_name}'.")
        return folder.get("id")
    return None


# ==============================
# 🔹 List Files
# ==============================
def list_files_in_folder(service, folder_name):
    folder_id = find_folder_id(service, folder_name, create_if_missing=False)
    if not folder_id:
        return []
    res = service.files().list(
        q=f"'{folder_id}' in parents and trashed=false",
        fields="files(id,name,mimeType,modifiedTime,size)"
    ).execute()
    return res.get("files", [])


# ==============================
# 🔹 Upload Files
# ==============================
def upload_bytes_to_folder(service, file_bytes, filename, folder_name, mime_type=None):
    folder_id = find_folder_id(service, folder_name)
    fh = io.BytesIO(file_bytes)
    media = MediaIoBaseUpload(fh, mimetype=mime_type or "application/octet-stream", resumable=False)
    metadata = {"name": filename, "parents": [folder_id]}
    file = service.files().create(body=metadata, media_body=media, fields="id,name").execute()
    print(f"✅ Uploaded '{filename}' to '{folder_name}'.")
    return file


def upload_test_file(service):
    folder_id = find_folder_id(service, "Projects")
    content = b"This is a test file uploaded via WhatsApp bot."
    upload_bytes_to_folder(service, content, "test_upload.txt", "Projects")
    print("✅ Test file uploaded to 'Projects' folder.")


# ==============================
# 🔹 Delete File
# ==============================
def delete_file(service, folder_name, filename):
    folder_id = find_folder_id(service, folder_name, create_if_missing=False)
    if not folder_id:
        return f"Folder '{folder_name}' not found."

    res = service.files().list(
        q=f"name='{filename}' and '{folder_id}' in parents and trashed=false",
        fields="files(id,name)"
    ).execute()
    files = res.get("files", [])
    if not files:
        return f"File '{filename}' not found in '{folder_name}'."

    file_id = files[0]["id"]
    service.files().delete(fileId=file_id).execute()
    return f"🗑️ Deleted '{filename}' from '{folder_name}'."


# ==============================
# 🔹 Move File
# ==============================
def move_file(service, src_folder, filename, dest_folder):
    src_id = find_folder_id(service, src_folder, create_if_missing=False)
    if not src_id:
        return f"Source folder '{src_folder}' not found."

    dest_id = find_folder_id(service, dest_folder)
    if not dest_id:
        return f"Destination folder '{dest_folder}' not found."

    res = service.files().list(
        q=f"name='{filename}' and '{src_id}' in parents and trashed=false",
        fields="files(id,parents)"
    ).execute()
    files = res.get("files", [])

    if not files:
        return f"File '{filename}' not found in '{src_folder}'."

    file_id = files[0]["id"]
    prev_parents = ",".join(files[0]["parents"])
    service.files().update(
        fileId=file_id,
        addParents=dest_id,
        removeParents=prev_parents,
        fields="id,parents"
    ).execute()

    return f"📦 Moved '{filename}' from '{src_folder}' → '{dest_folder}'."

# ==============================
# 🔹 Rename File
# ==============================
def rename_file(service, old_name, new_name):
    res = service.files().list(
        q=f"name='{old_name}' and trashed=false",
        fields="files(id,name)"
    ).execute()
    files = res.get("files", [])
    if not files:
        return f"File '{old_name}' not found."

    file_id = files[0]["id"]
    service.files().update(fileId=file_id, body={"name": new_name}).execute()
    return f"✏️ Renamed '{old_name}' → '{new_name}'."


# ==============================
# 🔹 Summarize Folder Contents
# ==============================
def summarize_folder(service, folder_name):
    files = list_files_in_folder(service, folder_name)
    if not files:
        return f"No files found in '{folder_name}'."

    text = "\n".join([f"{f['name']} ({f.get('mimeType')})" for f in files])
    summary = summarize_text(text)
    return f"📄 Summary of '{folder_name}':\n{summary}"

def upload_sample_files(service):
    sample_files = {
        "Projects": [
            ("project1.txt", b"Content of project 1"),
            ("project2.txt", b"Content of project 2"),
            ("report.pdf", b"%PDF-1.4 Sample PDF content"),
        ],
        "Reports": [
            ("financial_report.pdf", b"%PDF-1.4 Financial report content"),
            ("summary.txt", b"Quarterly summary"),
        ]
    }

    for folder, files in sample_files.items():
        for filename, content in files:
            upload_bytes_to_folder(service, content, filename, folder)
            print(f"✅ Uploaded '{filename}' to '{folder}'")

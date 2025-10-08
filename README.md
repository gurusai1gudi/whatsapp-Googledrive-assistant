# WhatsApp Google Drive Bot
A Flask-based WhatsApp bot that allows users to connect Google Drive and perform file operations directly from WhatsApp. Users can list, upload, delete, move, rename, and summarize files using simple WhatsApp commands.
### Features
- CONNCET: Link your google drive connect
- DELETE: Delete a file from Google Drive.
- MOVE: Move a file to another folder.
- RENAME: Rename a file.
- SUMMARY: AI-powered summary of folder contents.
- UPLOAD: Upload a file by sending it on WhatsApp.

## File Structure and Purpose
| File / Folder      | Description                                                                                                           |
|--------------------|-----------------------------------------------------------------------------------------------------------------------|
| main.py            | Handles /webhook route for WhatsApp commands,calls functions of files.                                                |
| drive_utils.py     | Build google drive service and perform operations like create,upload,delete.                                          |
| oauth_handlers.py  | Generates OAuth URL & saves state,Receives OAuth callback.                                                            |
| whatsapp_utils.py  | send WhatsApp messages,Download media files.                                                                          |
| SQLite(storage.py) | Initialize SQLite database, Save & retrieve user credentials                                                                                          |
| ai_utils.py        | generalise summaries using openAi api                                                                                 |
| .env               | stores FLASK_SECRET_KEY, TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, OAUTH_REDIRECT_URI, BASE_URL, OPENAI_API_KEY, DB_FILE |
| client_secret.json | google oauth credentials to Authenicate google drive access                                                           |

## How to Run
### Ngrok - Make url to local machines server
- Run: ngrok http 5000
### main.py
- python main.py: runs locally on port 5000
from oauth2client.service_account import ServiceAccountCredentials
from pydrive.auth import GoogleAuth
from pydrive.drive import GoogleDrive

DRIVE_UPLOADER_SUBJECT = ""

SCOPES = ["https://www.googleapis.com/auth/drive.file"]

def upload_item(credentials_file, file_path, file_name, destination_folder):

    google_auth = GoogleAuth()
    google_auth.credentials = ServiceAccountCredentials.from_json_keyfile_name(
        credentials_file, SCOPES
    ).create_delegated(DRIVE_UPLOADER_SUBJECT)

    drive = GoogleDrive(google_auth)

    file = drive.CreateFile(
        {"title": file_name, "parents": [{"id": destination_folder}]}
    )
    file.SetContentFile(file_path)
    file.Upload()


if __name__ == "__main__":
    upload_item(
        "./credentials.json",
        "./sample_file.jpeg",
        "sample_upload.jpeg",
        "DESTINATION_FOLDER_ID",
    )

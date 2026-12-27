from app.integrations.google_drive.client import get_drive_client

FILE_ID = "1RslhOxJUZLHdaVZfhPoheZtAY-mB-lV9"

def main():
    drive = get_drive_client()

    result = drive.files().get(
        fileId=FILE_ID,
        fields="id,name,mimeType,createdTime,modifiedTime,webViewLink"
    ).execute()

    print("\nTASK 4 SOURCE INFORMATION")
    print("=" * 50)

    print("Document title:", result.get("name"))
    print("Document ID:", result.get("id"))
    print("Document type:", result.get("mimeType"))
    print("Created date:", result.get("createdTime"))
    print("Modified date:", result.get("modifiedTime"))
    print("Original document link:", result.get("webViewLink"))

    print("\nSOURCE CHECK COMPLETED")

if __name__ == "__main__":
    main()
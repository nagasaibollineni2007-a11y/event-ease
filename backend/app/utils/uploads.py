import os
import uuid
from flask import current_app
from werkzeug.utils import secure_filename


def save_uploaded_file(file_storage, subfolder="general", allow_pdf=False):
    if not file_storage or not file_storage.filename:
        return None, "No file provided."

    filename = secure_filename(file_storage.filename)
    if "." not in filename:
        return None, "Invalid file name."

    ext = filename.rsplit(".", 1)[1].lower()
    allowed = (
        current_app.config["ALLOWED_DOC_EXTENSIONS"]
        if allow_pdf
        else current_app.config["ALLOWED_IMAGE_EXTENSIONS"]
    )
    if ext not in allowed:
        return None, f"File type '.{ext}' is not allowed. Allowed: {', '.join(sorted(allowed))}."

    upload_root = current_app.config["UPLOAD_FOLDER"]
    target_dir = os.path.join(upload_root, subfolder)
    os.makedirs(target_dir, exist_ok=True)

    unique_name = f"{uuid.uuid4().hex}_{filename}"
    full_path = os.path.join(target_dir, unique_name)
    file_storage.save(full_path)

    return f"/uploads/{subfolder}/{unique_name}", None

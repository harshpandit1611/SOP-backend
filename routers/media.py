import os
import shutil

from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.orm import Session

from database import SessionLocal
from models import MediaFile

router = APIRouter(prefix="/api/media", tags=["Media"])

UPLOAD_DIR = "uploads"

os.makedirs(UPLOAD_DIR, exist_ok=True)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/upload")
async def upload_files(
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    uploaded = []

    for file in files:

        file_path = os.path.join(UPLOAD_DIR, file.filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        media = MediaFile(
            title=file.filename,
            file_name=file.filename,
            file_path=file_path,
            file_type=file.content_type,
        )

        db.add(media)
        db.commit()
        db.refresh(media)

        uploaded.append(media.id)

    return {
        "success": True,
        "ids": uploaded
    }


@router.get("/list")
def list_files(db: Session = Depends(get_db)):

    files = db.query(MediaFile).order_by(
        MediaFile.sequence_no
    ).all()

    return files


@router.delete("/{file_id}")
def delete_file(
    file_id: int,
    db: Session = Depends(get_db)
):

    media = db.query(MediaFile).filter(
        MediaFile.id == file_id
    ).first()

    if not media:
        return {"error": "Not found"}

    if os.path.exists(media.file_path):
        os.remove(media.file_path)

    db.delete(media)
    db.commit()

    return {"success": True}


@router.put("/replace/{file_id}")
async def replace_file(
    file_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    media = db.query(MediaFile).filter(
        MediaFile.id == file_id
    ).first()

    if not media:
        return {"error": "Not found"}

    if os.path.exists(media.file_path):
        os.remove(media.file_path)

    new_path = os.path.join(
        UPLOAD_DIR,
        file.filename
    )

    with open(new_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    media.file_name = file.filename
    media.file_path = new_path
    media.file_type = file.content_type

    db.commit()

    return {"success": True}

from pydantic import BaseModel

class MediaUpdate(BaseModel):
    sequence_no: int
    display_time: int


@router.put("/update/{file_id}")
def update_media(
    file_id: int,
    payload: MediaUpdate,
    db: Session = Depends(get_db)
):

    media = db.query(MediaFile).filter(
        MediaFile.id == file_id
    ).first()

    if not media:
        return {"success": False}

    media.sequence_no = payload.sequence_no

    media.display_time = payload.display_time

    db.commit()

    return {"success": True}

@router.delete("/delete/{file_id}")
def delete_file(file_id: int, db: Session = Depends(get_db)):

    media = db.query(MediaFile).filter(
        MediaFile.id == file_id
    ).first()

    if not media:
        return {"success": False}

    if os.path.exists(media.file_path):
        os.remove(media.file_path)

    db.delete(media)
    db.commit()

    return {"success": True}
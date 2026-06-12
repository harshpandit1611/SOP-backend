from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from database import Base

class MediaFile(Base):
    __tablename__ = "media_files"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(255))

    file_name = Column(String(255))

    file_path = Column(Text)

    file_type = Column(String(255))

    display_time = Column(Integer, default=10)

    sequence_no = Column(Integer, default=1)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
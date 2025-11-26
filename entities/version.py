from entities.auditable import Auditable
from entities.database import Base
from sqlalchemy import Column, Integer


class Version(Auditable, Base):
    __tablename__ = "version"

    global_version = Column(Integer, primary_key=True, autoincrement=False, default=0)

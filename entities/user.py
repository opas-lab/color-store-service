from sqlalchemy import Column, String
from entities.auditable import Auditable
from entities.database import Base


class User(Auditable, Base):
    __tablename__ = "user"

    id = Column(String(255), primary_key=True)
    name = Column(String(255), primary_key=False)

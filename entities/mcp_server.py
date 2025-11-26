from sqlalchemy import Boolean, Column, DateTime, Integer, JSON, String, func
from entities.auditable import Auditable
from entities.database import Base


class MCPServer(Auditable, Base):
    __tablename__ = "mcp_server"

    id = Column(Integer, primary_key=True, autoincrement=True)  # 自增主键
    name = Column(String(255), nullable=False)
    description = Column(String(255))
    schema = Column(JSON(4096))
    url = Column(String(255), nullable=False)
    server_version = Column(String(255), nullable=False)
    enabled = Column(Boolean, default=True)
    update_time = Column(DateTime, default=func.now(), onupdate=func.now())

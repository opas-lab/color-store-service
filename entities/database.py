import json
from config import CFG
from entities.history_meta import versioned_session
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base


Base = declarative_base()


class Database:
    _instance = None

    @staticmethod
    def get_instance():
        """Static access method."""
        if Database._instance is not None:
            return Database._instance

        return Database()

    def __init__(self):
        """Virtually private constructor."""
        if Database._instance is not None:
            raise Exception("This class is a singleton!")

        self.engine = create_engine(
            CFG.db.uri,
            json_serializer=lambda x: json.dumps(x, ensure_ascii=False, indent=2),
            pool_pre_ping=True,
            pool_recycle=3600,
        )
        self.SessionLocal = sessionmaker(
            bind=self.engine,
            autocommit=False,
            autoflush=False,
            expire_on_commit=False  # commit 后不失效实例，便于接口返回后转 dict
        )
        
        Database._instance = self

    def get_session(self):
        session = self.create_session()
        try:
            yield session
        finally:
            session.close()

    def create_session(self):
        """供非接口场景手动获取 Session（返回 Session 实例）"""
        session = self.SessionLocal()
        versioned_session(session)
        return session


database = Database.get_instance()

# create in local db, then export DDL for server use
if CFG.db.create_all:
    # DO NOT delete below import statements because create_all creates tables according to them
    from entities.agent import Agent
    from entities.mcp_server import MCPServer
    from entities.version import Version

    print("Creating database...")
    Base.metadata.create_all(database.engine)
    print("Creating database done!")

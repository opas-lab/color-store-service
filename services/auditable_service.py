from contextlib import contextmanager
from core import Singleton
from entities import Version, database
from sqlalchemy.orm import Session


class AuditableService(metaclass=Singleton):
    @contextmanager
    def _get_session(self, session: Session = None):
        """
        上下文管理器：自动处理 Session 的创建和关闭
        - 若传入 session，则直接使用（如接口层注入的）
        - 若未传入，则创建新 session，并在结束后关闭
        """
        if session:
            yield session  # 使用外部传入的 Session（无需关闭）
        else:
            # 手动创建 Session，用完自动关闭
            create_session = database.create_session()
            try:
                yield create_session
            finally:
                create_session.close()

    def _update_global_version(self, session: Session = None):
        with self._get_session(session) as session:
            version = session.query(Version).first()
            if version:
                version.global_version += 1
                session.merge(version)
            else:
                version = Version(global_version=1)
                session.add(version)

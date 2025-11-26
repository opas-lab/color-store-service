from entities import User
from entities.pagination import Pagination
from services.auditable_service import AuditableService


class UserService(AuditableService):
    def add_user(self, id, name, session=None) -> User:
        with self._get_session(session) as session:
            try:
                user = session.query(User).filter_by(id=id).first()
                if user is not None:
                    raise ValueError("User already exists")
                user = User(id=id, name=name)
                session.add(user)
                session.commit()
                return user
            except Exception as e:
                session.rollback()
                raise e

    def get_users(
        self,
        user_ids,
        page_num: int = 1,
        page_size: int = 10,
        session=None
    ) -> Pagination:
        """分页获取Users"""
        with self._get_session(session) as session:
            try:
                users = session.query(User)
                if user_ids:
                    users = users.filter(User.id.in_(user_ids))
                users = users.order_by(User.id)
                return Pagination(users, page_num, page_size)
            except Exception as e:
                session.rollback()
                raise e

    def get_user(self, id, session=None) -> User:
        with self._get_session(session) as session:
            try:
                user = session.query(User).filter_by(id=id).first()
                if user is None:
                    raise ValueError("User not found")
                return user
            except Exception as e:
                session.rollback()
                raise e

    def update_user(self, id, name, session=None,) -> User:
        with self._get_session(session) as session:
            try:
                user = session.query(User).filter_by(id=id).first()
                if user is None:
                    raise ValueError("User not found")
                user.name = name
                session.merge(user)
                session.commit()
                return user
            except Exception as e:
                session.rollback()
                raise e

    def delete_user(self, id, session=None):
        with self._get_session(session) as session:
            try:
                user = session.query(User).filter_by(id=id).first()
                if user is None:
                    raise ValueError("User not found")
                session.delete(user)
                session.commit()
                return user
            except Exception as e:
                session.rollback()
                raise e


user_service = UserService()

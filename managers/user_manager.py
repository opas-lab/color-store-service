from http import HTTPStatus
from core import Response, Singleton
from services import user_service


class UserManager(metaclass=Singleton):
    # Singleton class to manage users
    def add_user(self, user_id, name, session):
        """Add a new user"""
        try:
            user = user_service.add_user(user_id, name, session)
            return Response(data=user.to_dict())
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))

    def get_user(self, user_id, session):
        """Retrieve a user"""
        try:
            user = user_service.get_user(user_id, session)
            return Response(data=user.to_dict())
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))

    def get_users(self, user_ids, page_num: int, page_size: int, session):
        """Retrieve all users"""
        try:
            return Response(data=user_service.get_users(user_ids, page_num, page_size, session))
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))

    def update_user(self, id, name, session):
        try:
            user = user_service.update_user(id, name, session)
            return Response(data=user.to_dict())
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))


user_manager = UserManager()

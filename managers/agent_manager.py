from http import HTTPStatus
from typing import List
from core import Response, Singleton
from services import agent_service


class AgentManager(metaclass=Singleton):
    # Singleton class to manage agents
    def add_agent(self, name: str, description: str, url: str, server_version: str, session):
        try:
            agent = agent_service.add_agent(name, description, url, server_version, session)
            return Response(data=agent.to_dict())
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))

    def get_agent(self, agent_id: int, session):
        """Retrieve a specific agent by id"""
        try:
            agent = agent_service.get_agent(agent_id, session)
            return Response(data=agent.to_dict())
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))

    def get_agents(self, query: str, agent_ids: List[int], page_num: int, page_size: int, session):
        try:
            """Retrieve all agents"""
            return Response(data=agent_service.get_agents(query, agent_ids, page_num, page_size, session))
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))

    def update_agent(self, agent_id: int, name: str, description: str, url: str, server_version: str, session):
        """Update an existing agent"""
        try:
            data = {
                "name": name,
                "description": description,
                "url": url,
                "server_version": server_version
            }
            agent = agent_service.update_agent(agent_id, session, **data)
            return Response(data=agent.to_dict())
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))

    def delete_agent(self, agent_id: int, session):
        """Delete an agent by id"""
        try:
            agent = agent_service.delete_agent(agent_id, session)
            return Response(data=agent.to_dict())
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))

    def enable_agent(self, agent_id: int, enabled: bool, session):
        try:
            agent = agent_service.enable_agent(agent_id, enabled, session)
            return Response(data=agent.to_dict())
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))


agent_manager = AgentManager()

from http import HTTPStatus
from typing import List
from fastapi import File, UploadFile
from core import Response, Singleton
from services import mcp_server_service


class MCPServerManager(metaclass=Singleton):
    # Singleton class to manage mcp servers
    async def add_mcp_server(
        self, 
        name: str, 
        description: str, 
        url: str,
        server_version: str, 
        schema: UploadFile = File(None),
        apk_file: UploadFile = File(None),
        session=None
    ):
        """Add a new MCP server"""
        try:
            mcp_server = await mcp_server_service.add_mcp_server(
                name=name,
                description=description,
                url=url,
                server_version=server_version,
                schema=schema,
                apk_file=apk_file,
                session=session
            )
            return Response(data=mcp_server.to_dict())
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))

    def get_mcp_server(self, mcp_server_id: int, session):
        """Retrieve a specific MCP server by id"""
        try:
            mcp_server = mcp_server_service.get_mcp_server(mcp_server_id, session)
            return Response(data=mcp_server.to_dict())
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))

    def get_mcp_servers(self, query: str, mcp_server_ids: List[int], page_num: int, page_size: int, session):
        """Retrieve all MCP servers"""
        try:
            return Response(data=mcp_server_service.get_mcp_servers(query, mcp_server_ids, page_num, page_size, session))
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))

    async def update_mcp_server(
        self, 
        mcp_server_id: int, 
        name: str, 
        description: str, 
        url: str,
        server_version: str, 
        schema: UploadFile = File(None),
        apk_file: UploadFile = File(None),
        session=None
    ):
        """Update an existing MCP server"""
        try:
            update_server = await mcp_server_service.update_mcp_server(
                mcp_server_id,
                name=name,
                description=description,
                url=url,
                server_version=server_version,
                schema=schema,
                apk_file=apk_file,
                session=session
            )
            return Response(data=update_server.to_dict())
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))

    def delete_mcp_server(self, mcp_server_id: int, session):
        """Delete an MCP server by id"""
        try:
            mcp_server = mcp_server_service.delete_mcp_server(mcp_server_id, session)
            return Response(data=mcp_server.to_dict())
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))

    def enable_mcp_server(self, mcp_server_id: int, enabled: bool, session):
        try:
            mcp_server = mcp_server_service.enable_mcp_server(mcp_server_id, enabled, session)
            return Response(data=mcp_server.to_dict())
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))

    def get_mcp_server_apk(self, mcp_server_id: int, session):
        try:
            url = mcp_server_service.get_mcp_server_apk(mcp_server_id, session)
            return Response(data=url)
        except ValueError as e:
            return Response(code=HTTPStatus.BAD_REQUEST, message=str(e))
        except Exception as e:
            return Response(code=HTTPStatus.INTERNAL_SERVER_ERROR, message=str(e))


mcp_server_manager = MCPServerManager()

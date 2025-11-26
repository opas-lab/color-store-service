import os
import re
import tempfile
import json
from typing import Dict, List
from core.s3 import s3
from entities import Agent, MCPServer
from entities.pagination import Pagination
from services.auditable_service import AuditableService
from urllib.parse import urlparse


class MCPServerService(AuditableService):
    async def add_mcp_server(
        self, name, description, url, server_version, schema, apk_file, session=None
    ) -> MCPServer:
        with self._get_session(session) as session:
            try:
                self._validate_name(name, None, session)
                self._validate_description(description)
                if schema:
                    schema = await self._validate_schema(schema)
                if apk_file:
                    self._validate_apk_file(apk_file)
                    await s3.upload(apk_file, MCPServerService.get_remote_file_path(name))
                self._validate_url(url, None, session)
                mcp_server = MCPServer(
                    name=name,
                    description=description,
                    schema=schema,
                    url=url,
                    server_version=server_version,
                )
                session.add(mcp_server)
                session.commit()
                return mcp_server
            except Exception as e:
                session.rollback()
                s3.delete_objects(MCPServerService.get_remote_file_path(name))
                raise e

    def _validate_name(self, name, id, session):
        if (
            session.query(MCPServer)
            .filter(MCPServer.name == name, MCPServer.id != id)
            .first()
        ):
            raise ValueError("相同name的MCP Server已存在")
        if session.query(Agent).filter(Agent.name == name).first():
            raise ValueError("相同name的Agent已存在")

    async def _validate_schema(self, file) -> dict:
        if not MCPServerService._match_ext(file, "json"):
            raise ValueError("文件扩展名必须以 .json 结尾")

        try:
            content = await file.read()
            data = json.loads(content)
        except json.JSONDecodeError:
            raise ValueError("文件内容必须是有效的JSON格式")
        finally:
            await file.seek(0)

        if not isinstance(data, list):
            raise ValueError("JSON内容必须是一个数组")

        tool_names = []
        for index, item in enumerate(data):
            for required_field in ["name", "description", "inputSchema"]:
                if required_field not in item:
                    raise ValueError(f"数组元素 {index} 缺少必需的字段: {required_field}")

            if not item.get("name") or not item.get("name").strip():
                raise ValueError(f"数组元素 {index} 的name字段不能为空")
            if item["name"] in tool_names:
                raise ValueError(
                    f"数组元素中存在重复的name: {item['name']}，位置: {tool_names.index(item['name'])} 和 {index}"
                )
            tool_names.append(item["name"])
        return data

    def _validate_description(self, description):
        if (not description) or description.isspace():
            raise ValueError("MCP server description cannot be blank")

    def _validate_apk_file(self, apk_file):
        if not apk_file:
            raise ValueError("MCP server file cannot be none")
        if not MCPServerService._match_ext(apk_file, "apk"):
            raise ValueError(f"MCP server file should be an apk file")

    def _validate_url(self, url, id, session):
        if (
            session.query(MCPServer)
            .filter(MCPServer.url == url, MCPServer.id != id)
            .first()
        ):
            raise ValueError("相同URL的MCP Server已存在")
        result = urlparse(url)
        if not all([result.scheme, result.netloc]):
            raise ValueError("URL必须包含协议和域名（例如 http://example.com）")
        url_pattern = re.compile(
            r"^(?:http|device)s?://"
            r"(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+(?:[A-Z]{2,6}\.?|[A-Z0-9-]{2,}\.?)|"
            r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})"
            r"(?::\d+)?"
            r"(?:/?|[/?]\S+)$",
            re.IGNORECASE,
        )
        if not url_pattern.match(url):
            raise ValueError(f"URL格式不合法")

    @classmethod
    def _match_ext(cls, apk_file, target_ext):
        filename = apk_file.filename.lower()
        if filename.endswith(target_ext):
            return True

    def get_mcp_server_apk(self, id, session=None) -> Dict:
        with self._get_session(session) as session:
            mcp_server = self.get_mcp_server(id, session)
            url = s3.get_presigned_url(
                MCPServerService.get_remote_file_path(mcp_server.name)
            )
            return {"url": url}

    def get_mcp_server(self, id, session=None) -> MCPServer:
        with self._get_session(session) as session:
            try:
                mcp_server = session.query(MCPServer).filter_by(id=id).first()
                if mcp_server is None:
                    raise ValueError("MCPServer Not Found")
                return mcp_server
            except Exception as e:
                session.rollback()
                raise e

    def get_mcp_servers(
        self,
        query: str = None,
        mcp_server_ids: List[int] = None,
        page_num: int = 1,
        page_size: int = 10,
        session=None
    ) -> Pagination:
        """分页获取MCP服务器列表，支持按名称或描述模糊搜索"""
        with self._get_session(session) as session:
            try:
                mcp_servers = session.query(MCPServer)
                if mcp_server_ids:
                    mcp_servers = mcp_servers.filter(MCPServer.id.in_(mcp_server_ids))
                if query:
                    mcp_servers = mcp_servers.filter(
                        (MCPServer.name.like(f"%{query}%"))
                        | (MCPServer.description.like(f"%{query}%"))
                    ).order_by(MCPServer.name)
                mcp_servers = mcp_servers.order_by(MCPServer.update_time.desc())
                return Pagination(mcp_servers, page_num, page_size)
            except Exception as e:
                session.rollback()
                raise e

    async def update_mcp_server(
        self, id, name, description, url, server_version, schema, apk_file, session=None
    ) -> MCPServer:
        with self._get_session(session) as session:
            try:
                has_changes = False
                mcp_server = session.get(MCPServer, id)
                if mcp_server is None:
                    raise ValueError("MCPServer Not Found")
                if not name:
                    name = mcp_server.name
                if name != mcp_server.name:
                    has_changes = True
                    self._validate_name(name, id, session)
                    mcp_server.name = name

                if description and (description != mcp_server.description):
                    has_changes = True
                    self._validate_description(description)
                    mcp_server.description = description

                if url and (url != mcp_server.url):
                    has_changes = True
                    self._validate_url(url, id, session)
                    mcp_server.url = url

                if server_version and (server_version != mcp_server.server_version):
                    has_changes = True
                    mcp_server.server_version = server_version

                if schema:
                    has_changes = True
                    schema = await self._validate_schema(schema)
                    mcp_server.schema = schema

                if apk_file:
                    has_changes = True
                    self._validate_apk_file(apk_file)
                    await s3.upload(
                        apk_file,
                        MCPServerService.get_remote_file_path(name),
                    )

                if not has_changes:
                    raise ValueError("At least one of the fields must be changed")

                session.merge(mcp_server)
                session.commit()

                # Rename remote file if name changed successfully
                if name != mcp_server.name:
                    s3.rename(
                        MCPServerService.get_remote_file_path(mcp_server.name),
                        MCPServerService.get_remote_file_path(name),
                    )

                return mcp_server
            except Exception as e:
                session.rollback()
                raise e

    def delete_mcp_server(self, id, session=None):
        with self._get_session(session) as session:
            try:
                mcp_server = session.get(MCPServer, id)
                if mcp_server is None:
                    raise ValueError("MCPServer Not Found")
                session.delete(mcp_server)
                session.commit()
                s3.delete_objects(MCPServerService.get_remote_file_path(mcp_server.name))
                return mcp_server
            except Exception as e:
                session.rollback()
                raise e

    def enable_mcp_server(self, mcp_server_id, enabled, session=None) -> MCPServer:
        with self._get_session(session) as session:
            try:
                mcp_server = session.get(MCPServer, mcp_server_id)
                if mcp_server is None:
                    raise ValueError("MCPServer Not Found")
                if mcp_server.enabled != enabled:
                    mcp_server.enabled = enabled
                    session.merge(mcp_server)
                    session.commit()
                return mcp_server
            except Exception as e:
                session.rollback()
                raise e

    @classmethod
    def get_remote_file_path(cls, name):
        return f"{name}.apk"

    def download_mcp_server(self, name):
        dir = tempfile.mkdtemp()
        filename = f"mcp_server_{name}.apk"
        path = os.path.join(dir, filename)

        # Add mcp_server file to the zip file
        remote_file_path = MCPServerService.get_remote_file_path(name)
        s3.download(remote_file_path, path)

        return path, filename


mcp_server_service = MCPServerService()

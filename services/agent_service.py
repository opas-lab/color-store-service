import logging
import re
from typing import List
from entities import Agent, MCPServer
from entities.pagination import Pagination
from services.auditable_service import AuditableService
from urllib.parse import urlparse


# 配置日志
logger = logging.getLogger(__name__)


class AgentService(AuditableService):
    def add_agent(self, name, description, url, server_version, session=None) -> Agent:
        with self._get_session(session) as session:
            try:
                self._validate_name(name, None, session)
                self._validate_url(url, None, session)
                agent = Agent(
                    name=name,
                    description=description,
                    url=url,
                    server_version=server_version,
                )
                session.add(agent)
                session.commit()
                return agent
            except Exception as e:
                session.rollback()
                raise e

    def get_agents(
        self,
        query: str = None,
        agent_ids: List[int] = None,
        page_num: int = 1,
        page_size: int = 10,
        session=None
    ) -> Pagination:
        """分页获取Agents"""
        with self._get_session(session) as session:
            try:
                agents = session.query(Agent)
                if agent_ids:
                    agents = agents.filter(Agent.id.in_(agent_ids))
                if query:
                    agents = agents.filter(
                        (Agent.name.like(f"%{query}%"))
                        | (Agent.description.like(f"%{query}%"))
                    ).order_by(Agent.name, Agent.id)
                agents = agents.order_by(Agent.update_time.desc())
                return Pagination(agents, page_num, page_size)
            except Exception as e:
                session.rollback()
                raise e

    def get_agent(self, id, session=None) -> Agent:
        with self._get_session(session) as session:
            try:
                agent = session.query(Agent).filter_by(id=id).first()
                if agent is None:
                    raise ValueError("Agent Not Found")
                return agent
            except Exception as e:
                session.rollback()
                raise e

    def update_agent(self, id, session=None, **kwargs) -> Agent:
        with self._get_session(session) as session:
            try:
                changes = {k: v for k, v in kwargs.items() if v is not None}
                has_changes = False
                agent = session.get(Agent, id)
                if agent is None:
                    raise ValueError("Agent Not Found")
                if "name" in changes:
                    self._validate_name(changes["name"], id, session)
                if "url" in changes:
                    self._validate_url(changes["url"], id, session)
                for key, value in changes.items():
                    if value != agent.__dict__[key]:
                        has_changes = True
                        break
                if not has_changes:
                    raise ValueError("At least one of the fields must be changed")

                for key, value in changes.items():
                    if value != agent.__dict__[key]:
                        setattr(agent, key, value)
                session.merge(agent)
                session.commit()
                return agent
            except Exception as e:
                session.rollback()
                raise e

    def delete_agent(self, id, session=None):
        with self._get_session(session) as session:
            try:
                agent = session.get(Agent, id)
                if agent is None:
                    raise ValueError("Agent Not Found")
                session.delete(agent)
                session.commit()
                return agent
            except Exception as e:
                session.rollback()
                raise e

    def enable_agent(self, id, enabled, session=None) -> Agent:
        with self._get_session(session) as session:
            try:
                agent = session.get(Agent, id)
                if agent is None:
                    raise ValueError("Agent Not Found")
                if agent.enabled != enabled:
                    agent.enabled = enabled
                    session.merge(agent)
                    session.commit()
                return agent
            except Exception as e:
                session.rollback()
                raise e

    def _validate_name(self, name, id, session):
        if session.query(Agent).filter(Agent.name == name, Agent.id != id).first():
            raise ValueError("相同name的Agent已存在")
        if session.query(MCPServer).filter(MCPServer.name == name).first():
            raise ValueError("相同name的MCP Server已存在")

    def _validate_url(self, url, id, session):
        if session.query(Agent).filter(Agent.url == url, Agent.id != id).first():
            raise ValueError("相同URL的Agent已存在")
        result = urlparse(url)
        if not all([result.scheme, result.netloc]):
            raise ValueError("URL必须包含协议和域名（例如 http://example.com）")
        url_pattern = re.compile(
            r"^(?:http)s?://"
            r"(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+(?:[A-Z]{2,6}\.?|[A-Z0-9-]{2,}\.?)|"
            r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})"
            r"(?::\d+)?"
            r"(?:/?|[/?]\S+)$",
            re.IGNORECASE,
        )
        if not url_pattern.match(url):
            raise ValueError(f"URL格式不合法")


agent_service = AgentService()

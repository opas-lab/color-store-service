import logging
from typing import Optional
from fastapi import FastAPI, File, Form, Query, Request, UploadFile, Depends
from config import CFG
from entities import database
from managers import agent_manager, mcp_server_manager, user_manager
from sqlalchemy.orm import Session

# 配置日志
level = CFG.log.level.upper() if isinstance(CFG.log.level, str) else CFG.log.level
logging.basicConfig(level=level)
logging.getLogger().setLevel(level=level)
logger = logging.getLogger(__name__)

# 创建FastAPI应用实例
app = FastAPI(
    title="Agent Store API",
    openapi_prefix=CFG.api.root_path,
    docs_url=CFG.api.docs_url,
    redoc_url=CFG.api.redoc_url,
)


###
# MCP Server管理
###
@app.post(
    "/api/v1/mcp_servers", summary="【开发者】添加MCP Server", tags=["MCP Server管理"]
)
async def add_mcp_server(
    request: Request,
    name: str = Form(...),
    description: str = Form(...),
    schema: UploadFile = File(None),
    url: str = Form(...),
    server_version: str = Form(...),
    apk_file: UploadFile = File(None),
    session: Session = Depends(database.get_session)
):
    return await mcp_server_manager.add_mcp_server(
        name, description, url, server_version, schema, apk_file, session
    )


@app.delete(
    "/api/v1/mcp_servers/{mcp_server_id}",
    summary="【开发者】删除MCP Server",
    tags=["MCP Server管理"],
)
async def delete_mcp_server(request: Request, mcp_server_id: int, session: Session = Depends(database.get_session)):
    return mcp_server_manager.delete_mcp_server(mcp_server_id, session)


@app.put(
    "/api/v1/mcp_servers/{mcp_server_id}",
    summary="【开发者】更新MCP Server",
    tags=["MCP Server管理"],
)
async def update_mcp_server(
    request: Request,
    mcp_server_id: int,
    name: str = Form(...),
    description: str = Form(...),
    schema: UploadFile = File(None),
    url: str = Form(...),
    server_version: str = Form(...),
    apk_file: UploadFile = File(None),
    session: Session = Depends(database.get_session)
):
    return await mcp_server_manager.update_mcp_server(
        mcp_server_id, name, description, url, server_version, schema, apk_file, session
    )


@app.get(
    "/api/v1/mcp_servers/{mcp_server_id}",
    summary="获取MCP Server信息",
    tags=["MCP Server管理"],
)
async def get_mcp_server(request: Request, mcp_server_id: int, session: Session = Depends(database.get_session)):
    return mcp_server_manager.get_mcp_server(mcp_server_id, session)


@app.put(
    "/api/v1/mcp_servers/{mcp_server_id}/enable",
    summary="【开发者】上架MCP Server",
    tags=["MCP Server管理"],
)
async def enable_mcp_server(request: Request, mcp_server_id: int, session: Session = Depends(database.get_session)):
    return mcp_server_manager.enable_mcp_server(mcp_server_id, enabled=True, session=session)


@app.put(
    "/api/v1/mcp_servers/{mcp_server_id}/disable",
    summary="【开发者】下架MCP Server",
    tags=["MCP Server管理"],
)
async def disable_mcp_server(request: Request, mcp_server_id: int, session: Session = Depends(database.get_session)):
    return mcp_server_manager.enable_mcp_server(mcp_server_id, enabled=False, session=session)


@app.get("/api/v1/mcp_servers", summary="获取MCP Server列表", tags=["MCP Server管理"])
async def get_mcp_servers(
    request: Request,
    query: Optional[str] = Query(None, description="mcp匹配关键词，可选"),
    mcp_server_ids: list[int] = Query(None, description="MCP Server ID列表"),
    page_num: int = Query(1, description="页码，默认值为1"),
    page_size: int = Query(10, description="每页数量，默认值为10", ge=1, le=100),
    session: Session = Depends(database.get_session)
):
    return mcp_server_manager.get_mcp_servers(
        query, mcp_server_ids, page_num, page_size, session
    )


@app.get(
    "/api/v1/mcp_servers/{mcp_server_id}/apk",
    summary="获取MCP Server Apk Url",
    tags=["MCP Server管理"],
)
async def get_mcp_server_apk(request: Request, mcp_server_id: int, session: Session = Depends(database.get_session)):
    return mcp_server_manager.get_mcp_server_apk(mcp_server_id, session)


###
# Agent管理
###
@app.post("/api/v1/agents", summary="【开发者】添加Agent", tags=["Agent管理"])
async def add_agent(
    request: Request,
    name: str = Form(...),
    description: str = Form(...),
    url: str = Form(...),
    server_version: str = Form(...),
    session: Session = Depends(database.get_session)
):
    return agent_manager.add_agent(name, description, url, server_version, session)


@app.delete(
    "/api/v1/agents/{agent_id}", summary="【开发者】删除Agent", tags=["Agent管理"]
)
async def delete_agent(request: Request, agent_id: int, session: Session = Depends(database.get_session)):
    return agent_manager.delete_agent(agent_id, session)


@app.put("/api/v1/agents/{agent_id}", summary="【开发者】更新Agent", tags=["Agent管理"])
async def update_agent(
    request: Request,
    agent_id: int,
    name: str = Form(...),
    description: str = Form(...),
    url: str = Form(...),
    server_version: str = Form(...),
    session: Session = Depends(database.get_session)
):
    return agent_manager.update_agent(agent_id, name, description, url, server_version, session)


@app.get("/api/v1/agents/{agent_id}", summary="获取Agent信息", tags=["Agent管理"])
async def get_agent(request: Request, agent_id: int, session: Session = Depends(database.get_session)):
    return agent_manager.get_agent(agent_id, session)


@app.put(
    "/api/v1/agents/{agent_id}/enable",
    summary="【开发者】上架Agent",
    tags=["Agent管理"],
)
async def enabled_agent(request: Request, agent_id: int, session: Session = Depends(database.get_session)):
    return agent_manager.enable_agent(agent_id, enabled=True, session=session)


@app.put(
    "/api/v1/agents/{agent_id}/disable",
    summary="【开发者】下架Agent",
    tags=["Agent管理"],
)
async def disable_agent(request: Request, agent_id: int, session: Session = Depends(database.get_session)):
    return agent_manager.enable_agent(agent_id, enabled=False, session=session)


@app.get("/api/v1/agents", summary="获取Agent列表", tags=["Agent管理"])
async def get_agents(
    request: Request,
    query: Optional[str] = Query(None, description="Agent匹配关键词，可选"),
    agent_ids: list[int] = Query(None, description="Agent ID列表"),
    page_num: int = Query(1, description="页码，默认值为1"),
    page_size: int = Query(10, description="每页数量，默认值为10", ge=1, le=100),
    session: Session = Depends(database.get_session)
):
    return agent_manager.get_agents(query, agent_ids, page_num, page_size, session)


###
# 用户管理：简化为启动后定时调用getUser用户上线发送心跳，未注册过则先注册
# 删除用户：优先级低暂不实现
###
@app.post("/api/v1/users/{user_id}", summary="新增用户", tags=["用户管理"])
async def add_user(request: Request, user_id: str, name: Optional[str] = Form(None), session: Session = Depends(database.get_session)):
    return user_manager.add_user(user_id, name, session)


@app.get("/api/v1/users", summary="查询所有用户列表", tags=["用户管理"])
async def get_users(
    request: Request,
    user_ids: list[str] = Query(None, description="user ID列表"),
    page_num: int = Query(1, description="页码，默认值为1"),
    page_size: int = Query(10, description="每页数量，默认值为10", ge=1, le=100),
    session: Session = Depends(database.get_session)
):
    return user_manager.get_users(user_ids, page_num, page_size, session)


@app.get("/api/v1/users/{user_id}", summary="查询用户信息", tags=["用户管理"])
async def get_user(request: Request, user_id: str, session: Session = Depends(database.get_session)):
    return user_manager.get_user(user_id, session)


@app.put("/api/v1/users/{user_id}", summary="修改用户信息", tags=["用户管理"])
async def update_user(request: Request, user_id: str, name: str = Form(...), session: Session = Depends(database.get_session)):
    return user_manager.update_user(user_id, name, session)


# 启动FastAPI应用
if __name__ == "__main__":
    import uvicorn

    config = uvicorn.Config(app, host="0.0.0.0", port=5000, log_level=CFG.log.level)
    server = uvicorn.Server(config)
    server.run()

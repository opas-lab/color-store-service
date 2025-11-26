import os
import tempfile
import zipfile
from core.s3 import s3
from entities import MCPServer, Version
from services.auditable_service import AuditableService
from services.mcp_server_service import MCPServerService


class VersionService(AuditableService):
    def get_versions(self, session=None):
        with self._get_session(session) as session:
            try:
                versions = dict(
                    global_version=self._get_global_version(session), mcp_server_version=[]
                )

                mcp_servers = session.query(MCPServer).all()
                for mcp_server in mcp_servers:
                    versions["mcp_server_version"].append(
                        dict(
                            mcp_server=mcp_server.name,
                            version=mcp_server.version,
                            enabled=mcp_server.enabled,
                        )
                    )

                return versions
            except Exception as e:
                session.rollback()
                raise e

    def _get_global_version(self, session=None):
        with self._get_session(session) as session:
            version = session.query(Version).first()

            # if no version, create one with version 0
            if not version:
                version = Version(global_version=0)
                session.add(version)
                session.commit()
                version = session.query(Version).first()

            return version.global_version

    def check_updates(self, session=None, **kwargs):
        with self._get_session(session) as session:
            try:
                local_global_version = kwargs.get("global_version", 0)
                local_mcp_server_version = kwargs.get("mcp_server_version", [])

                global_version = self._get_global_version(session)

                updates = dict(
                    has_update=(local_global_version != global_version),
                    local_global_version=local_global_version,
                    latest_global_version=global_version,
                    mcp_server_update=[],
                )

                mcp_servers = session.query(MCPServer).all()
                for mcp_server in mcp_servers:
                    local_version = [
                        pv["version"]
                        for pv in local_mcp_server_version
                        if pv["mcp_server"] == mcp_server.name
                    ]
                    if local_version:
                        local_version = local_version[0]
                    else:
                        local_version = None

                    updates["mcp_server_update"].append(
                        dict(
                            mcp_server=mcp_server.name,
                            local_version=local_version,
                            latest_version=mcp_server.version,
                            enabled=mcp_server.enabled,
                        )
                    )

                return updates
            except Exception as e:
                session.rollback()
                raise e

    def download_updates(self, session=None, **kwargs):
        updates = self.check_updates(session, **kwargs)
        if not updates["has_update"]:
            return None, None

        dir = tempfile.mkdtemp()
        filename = "mcp_servers.zip"
        path = os.path.join(dir, filename)

        # Create a zip file
        zipf = zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED)

        # Add files to the zip file
        for mcp_server_update in updates["mcp_server_update"]:
            if mcp_server_update["enabled"] and (
                mcp_server_update["local_version"] != mcp_server_update["latest_version"]
            ):
                remote_file_path = MCPServerService.get_remote_file_path(
                    mcp_server_update["mcp_server"]
                )
                local_file_path = os.path.join(dir, remote_file_path)
                s3.download(remote_file_path, local_file_path)
                zipf.write(local_file_path, arcname=os.path.basename(local_file_path))
                os.remove(local_file_path)

        zipf.close()

        return path, filename

import io
import os
from fastapi.responses import FileResponse

def send_file_and_remove_dir(path, filename):
    """发送文件并删除该文件所在的临时目录"""
    return_data = io.BytesIO()
    with open(path, 'rb') as fo:
        return_data.write(fo.read())
    # (after writing, cursor will be at last byte, so move it to start)
    return_data.seek(0)

    os.remove(path)
    os.rmdir(os.path.dirname(path))

    return FileResponse(
        return_data,
        media_type="application/octet-stream",
        filename=filename,
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )

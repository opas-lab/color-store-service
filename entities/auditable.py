from sqlalchemy import inspect
from entities.history_meta import Versioned


class Auditable(Versioned):
    def to_dict(self, exclude: list[str] = None) -> dict:
        columns = inspect(self.__class__).columns.keys()
        result = {
            col: getattr(self, col)
            for col in columns
            if not col.startswith('_')  # 排除内部字段
        }

        # 处理时间字段（假设有created_at/updated_at）
        for time_col in ['created_at', 'updated_at']:
            if hasattr(self, time_col) and getattr(self, time_col) is not None:
                result[time_col] = getattr(self, time_col).isoformat()

        # 排除指定字段
        if exclude:
            for field in exclude:
                result.pop(field, None)

        return result

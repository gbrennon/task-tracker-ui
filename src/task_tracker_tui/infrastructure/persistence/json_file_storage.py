import json
from pathlib import Path


class JsonFileStorage:
    def __init__(self, file_path: Path) -> None:
        self._file_path = file_path

    async def load(self) -> dict[str, dict]:
        """Load all records from file."""
        try:
            return json.loads(self._file_path.read_text())
        except (json.JSONDecodeError, FileNotFoundError):
            return {}

    async def persist(self, data: dict) -> None:
        """Upsert a record by 'id'."""
        records = await self.load()
        records[data["id"]] = data

        await self._write(records)

    async def remove(self, data_id: str) -> None:
        """Remove a record by id. No-op if not found."""
        records = await self.load()

        if records.pop(data_id, None) is not None:
            await self._write(records)

    async def _write(self, records: dict[str, dict]) -> None:
        self._file_path.write_text(json.dumps(records, indent=2))

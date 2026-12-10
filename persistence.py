import json
from pathlib import Path
from typing import Any, Self

from exceptions import StorageError


class JsonStorage:
    def __init__(self, file_path: Path) -> None:
        self.__file_path = Path(file_path)

    @property
    def file_path(self) -> Path:
        return self.__file_path

    @classmethod
    def from_base_dir(cls, base_dir: Path) -> Self:
        return cls(Path(base_dir) / "data" / "app_data.json")

    def exists(self) -> bool:
        return self.__file_path.is_file()

    def load(self) -> dict[str, Any]:
        try:
            raw_text = self.__file_path.read_text(encoding="utf-8")
            data = json.loads(raw_text)
        except FileNotFoundError as error:
            raise StorageError(f"Berkas data tidak ditemukan: {self.__file_path}") from error
        except json.JSONDecodeError as error:
            raise StorageError(f"Isi berkas JSON tidak valid: {error}") from error
        except OSError as error:
            raise StorageError(f"Gagal membaca berkas data: {error}") from error
        else:
            if not isinstance(data, dict):
                raise StorageError("Struktur berkas data harus berupa objek JSON")
            return data

    def save(self, data: dict[str, Any]) -> None:
        temp_path = self.__file_path.with_suffix(".tmp")
        try:
            self.__file_path.parent.mkdir(parents=True, exist_ok=True)
            serialized = json.dumps(data, indent=2, ensure_ascii=False)
            temp_path.write_text(serialized + "\n", encoding="utf-8")
            temp_path.replace(self.__file_path)
        except (OSError, TypeError, ValueError) as error:
            raise StorageError(f"Gagal menyimpan berkas data: {error}") from error
        finally:
            temp_path.unlink(missing_ok=True)

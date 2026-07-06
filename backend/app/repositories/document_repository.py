import json
from typing import Any

from app.db.sqlite import get_db_connection
from app.schemas.document import (
    DocumentCreate,
    DocumentRecord,
    DocumentSearchResult,
    DocumentUpdate,
)


class DocumentRepository:
    """SQLite-backed persistence for document metadata."""

    @staticmethod
    def _normalize_pagination(*, limit: int, offset: int) -> tuple[int, int]:
        normalized_limit = max(1, min(limit, 100))
        normalized_offset = max(0, offset)
        return normalized_limit, normalized_offset

    def create(self, payload: DocumentCreate) -> DocumentRecord:
        with get_db_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO documents (
                    filename,
                    content_type,
                    blob_name,
                    blob_url,
                    extracted_text,
                    entities_json,
                    status,
                    error_message
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    payload.filename,
                    payload.content_type,
                    payload.blob_name,
                    payload.blob_url,
                    payload.extracted_text,
                    json.dumps(payload.entities) if payload.entities is not None else None,
                    payload.status,
                    payload.error_message,
                ),
            )
            document_id = cursor.lastrowid

        record = self.get_by_id(document_id)
        if record is None:
            raise RuntimeError("Document insert succeeded but record could not be retrieved.")
        return record

    def get_by_id(self, document_id: int) -> DocumentRecord | None:
        with get_db_connection() as connection:
            row = connection.execute(
                """
                SELECT
                    id,
                    filename,
                    content_type,
                    blob_name,
                    blob_url,
                    extracted_text,
                    entities_json,
                    status,
                    error_message,
                    created_at,
                    updated_at
                FROM documents
                WHERE id = ?
                """,
                (document_id,),
            ).fetchone()

        return self._map_row(row) if row else None

    def list_documents(self, *, limit: int = 50, offset: int = 0) -> list[DocumentRecord]:
        limit, offset = self._normalize_pagination(limit=limit, offset=offset)
        with get_db_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    id,
                    filename,
                    content_type,
                    blob_name,
                    blob_url,
                    extracted_text,
                    entities_json,
                    status,
                    error_message,
                    created_at,
                    updated_at
                FROM documents
                ORDER BY created_at DESC, id DESC
                LIMIT ? OFFSET ?
                """,
                (limit, offset),
            ).fetchall()

        return [self._map_row(row) for row in rows]

    def count_documents(self) -> int:
        with get_db_connection() as connection:
            row = connection.execute("SELECT COUNT(*) AS count FROM documents").fetchone()

        return int(row["count"]) if row else 0

    def search(self, query: str, *, limit: int = 50, offset: int = 0) -> list[DocumentSearchResult]:
        limit, offset = self._normalize_pagination(limit=limit, offset=offset)
        search_value = f"%{query.strip()}%"
        with get_db_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    id,
                    filename,
                    content_type,
                    blob_name,
                    blob_url,
                    extracted_text,
                    entities_json,
                    status,
                    error_message,
                    created_at,
                    updated_at
                FROM documents
                WHERE filename LIKE ? OR COALESCE(extracted_text, '') LIKE ?
                ORDER BY updated_at DESC, id DESC
                LIMIT ? OFFSET ?
                """,
                (search_value, search_value, limit, offset),
            ).fetchall()

        return [DocumentSearchResult(**self._map_row(row).model_dump()) for row in rows]

    def count_search_results(self, query: str) -> int:
        search_value = f"%{query.strip()}%"
        with get_db_connection() as connection:
            row = connection.execute(
                """
                SELECT COUNT(*) AS count
                FROM documents
                WHERE filename LIKE ? OR COALESCE(extracted_text, '') LIKE ?
                """,
                (search_value, search_value),
            ).fetchone()

        return int(row["count"]) if row else 0

    def update(self, document_id: int, payload: DocumentUpdate) -> DocumentRecord | None:
        updates: dict[str, Any] = payload.model_dump(exclude_unset=True)
        if not updates:
            return self.get_by_id(document_id)

        if "entities" in updates:
            updates["entities_json"] = (
                json.dumps(updates.pop("entities")) if updates["entities"] is not None else None
            )

        columns = [f"{column} = ?" for column in updates]
        values = list(updates.values())
        values.append(document_id)

        query = f"""
            UPDATE documents
            SET {", ".join(columns)}, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """

        with get_db_connection() as connection:
            cursor = connection.execute(query, tuple(values))

        if cursor.rowcount == 0:
            return None
        return self.get_by_id(document_id)

    @staticmethod
    def _map_row(row: Any) -> DocumentRecord:
        entities = json.loads(row["entities_json"]) if row["entities_json"] else None
        return DocumentRecord(
            id=row["id"],
            filename=row["filename"],
            content_type=row["content_type"],
            blob_name=row["blob_name"],
            blob_url=row["blob_url"],
            extracted_text=row["extracted_text"],
            entities=entities,
            status=row["status"],
            error_message=row["error_message"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

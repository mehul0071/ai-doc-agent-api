from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from app.config import Settings

class DatabaseService:
    def __init__(self, db_path: str = str(Settings.DB_Path)):
        self.db_path = db_path
        self.__init__db()

    # def _connect(self):
    #     we will add db connection here and it will depend on which db we wil use

    def __init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    category TEXT DEFAULT 'general',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )

    def create_record(self, title: str, content: str, category: str = "general") -> Dict[str, Any]:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO records (title, content, category, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (title, content, category, now, now),
            )
            record_id = cursor.lastrowid
            row = conn.execute("SELECT * FROM records WHERE id = ?", (record_id,)).fetchone()
            return dict(row)

    def get_records(
        self,
        record_id: Optional[int] = None,
        category: Optional[str] = None,
        search_term: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        query = "SELECT * FROM records WHERE 1=1"
        params: List[Any] = []

        if record_id is not None:
            query += " AND id = ?"
            params.append(record_id)
        if category:
            query += " AND category = ?"
            params.append(category)
        if search_term:
            query += " AND (title LIKE ? OR content LIKE ?)"
            like = f"%{search_term}%"
            params.extend([like, like])

        query += " ORDER BY id DESC LIMIT 50"

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]

    def update_record(
        self,
        record_id: int,
        title: Optional[str] = None,
        content: Optional[str] = None,
        category: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        updates: List[str] = []
        params: List[Any] = []

        if title is not None:
            updates.append("title = ?")
            params.append(title)
        if content is not None:
            updates.append("content = ?")
            params.append(content)
        if category is not None:
            updates.append("category = ?")
            params.append(category)

        if not updates:
            existing = self.get_records(record_id=record_id)
            return existing[0] if existing else None

        updates.append("updated_at = ?")
        params.append(datetime.now(timezone.utc).isoformat())
        params.append(record_id)

        with self._connect() as conn:
            cursor = conn.execute(
                f"UPDATE records SET {', '.join(updates)} WHERE id = ?",
                params,
            )
            if cursor.rowcount == 0:
                return None
            row = conn.execute("SELECT * FROM records WHERE id = ?", (record_id,)).fetchone()
            return dict(row)

    def delete_record(self, record_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM records WHERE id = ?", (record_id,))
            return cursor.rowcount > 0

    

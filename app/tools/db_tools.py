# Database Operations • Create, retrieve, update, and delete records. •
# Validate inputs and use safe database queries.

import json
from typing import Optional
from pydantic import BaseModel, Field, ValidationError

from app.services.database import DatabaseService


class CreateRecordInput(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1, max_length=5000)
    category: str = Field(default="general", min_length=1, max_length=100)


class UpdateRecordInput(BaseModel):
    record_id: int = Field(..., ge=1)
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    content: Optional[str] = Field(default=None, min_length=1, max_length=5000)
    category: Optional[str] = Field(default=None, min_length=1, max_length=100)


def make_db_tools(db: DatabaseService):
    def create_record(title: str, content: str, category: str = "general") -> str:
        try:
            data = CreateRecordInput(title=title, content=content, category=category)
            record = db.create_record(data.title, data.content, data.category)
            return json.dumps({"status": "created", "record": record})
        except ValidationError as exc:
            return json.dumps({"error": str(exc)})

    def get_records(
        record_id: Optional[int] = None,
        category: Optional[str] = None,
        search_term: Optional[str] = None,
    ) -> str:
        if record_id is not None and record_id < 1:
            return json.dumps({"error": "record_id must be a positive integer."})
        records = db.get_records(record_id=record_id, category=category, search_term=search_term)
        return json.dumps({"count": len(records), "records": records})

    def update_record(
        record_id: int,
        title: Optional[str] = None,
        content: Optional[str] = None,
        category: Optional[str] = None,
    ) -> str:
        try:
            data = UpdateRecordInput(
                record_id=record_id, title=title, content=content, category=category
            )
            updated = db.update_record(
                data.record_id, title=data.title, content=data.content, category=data.category
            )
            if not updated:
                return json.dumps({"error": f"Record {record_id} not found."})
            return json.dumps({"status": "updated", "record": updated})
        except ValidationError as exc:
            return json.dumps({"error": str(exc)})

    def delete_record(record_id: int) -> str:
        if record_id < 1:
            return json.dumps({"error": "record_id must be a positive integer."})
        deleted = db.delete_record(record_id)
        if not deleted:
            return json.dumps({"error": f"Record {record_id} not found."})
        return json.dumps({"status": "deleted", "record_id": record_id})

    return {
        "create_record": create_record,
        "get_records": get_records,
        "update_record": update_record,
        "delete_record": delete_record,
    }
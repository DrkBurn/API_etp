from datetime import datetime

from sqlalchemy.dialects.postgresql import JSONB

from .extensions import db


class AthenaRecord(db.Model):
    __tablename__ = "athena_records"

    id = db.Column(db.Integer, primary_key=True)
    source_database = db.Column(db.String(128), nullable=False)
    source_query = db.Column(db.Text, nullable=False)
    athena_execution_id = db.Column(db.String(128), nullable=False, index=True)
    payload = db.Column(JSONB, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "source_database": self.source_database,
            "source_query": self.source_query,
            "athena_execution_id": self.athena_execution_id,
            "payload": self.payload,
            "created_at": self.created_at.isoformat() + "Z",
        }

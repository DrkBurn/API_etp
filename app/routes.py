from flask import Blueprint, current_app, jsonify, request

from .auth import require_api_credentials
from .extensions import db
from .models import AthenaRecord
from .services.athena_service import AthenaQueryError, AthenaService

api_bp = Blueprint("api", __name__, url_prefix="/api/v1")


@api_bp.get("/health")
def health_check():
    return jsonify({"status": "ok"})


@api_bp.post("/ingest/athena")
@require_api_credentials
def ingest_athena_query():
    payload = request.get_json(silent=True) or {}
    database = payload.get("database")
    query = payload.get("query")
    output_location = payload.get("output_location") or current_app.config.get("ATHENA_OUTPUT_LOCATION")

    if not database or not query:
        return jsonify({"error": "database and query are required"}), 400

    if not output_location:
        return jsonify({"error": "output_location is required (body or ATHENA_OUTPUT_LOCATION env var)"}), 400

    athena_service = AthenaService(region_name=current_app.config["ATHENA_REGION"])

    try:
        execution_id, rows = athena_service.execute_query(database=database, query=query, output_location=output_location)
    except AthenaQueryError as exc:
        return jsonify({"error": str(exc)}), 502

    created_records = []
    for row in rows:
        record = AthenaRecord(
            source_database=database,
            source_query=query,
            athena_execution_id=execution_id,
            payload=row,
        )
        db.session.add(record)
        created_records.append(record)

    db.session.commit()

    return jsonify(
        {
            "execution_id": execution_id,
            "saved_records": len(created_records),
            "records": [record.to_dict() for record in created_records],
        }
    ), 201


@api_bp.get("/records")
@require_api_credentials
def list_records():
    limit = min(request.args.get("limit", default=50, type=int), 200)
    offset = max(request.args.get("offset", default=0, type=int), 0)

    records = (
        AthenaRecord.query.order_by(AthenaRecord.created_at.desc()).offset(offset).limit(limit).all()
    )

    return jsonify(
        {
            "count": len(records),
            "limit": limit,
            "offset": offset,
            "records": [record.to_dict() for record in records],
        }
    )


@api_bp.get("/records/<int:record_id>")
@require_api_credentials
def get_record(record_id: int):
    record = AthenaRecord.query.get_or_404(record_id)
    return jsonify(record.to_dict())

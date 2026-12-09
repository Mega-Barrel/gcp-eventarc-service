
import json
import logging
import os
import sys
from flask import Flask, request # type: ignore

app = Flask(__name__)


class CloudLoggingFormatter(logging.Formatter):
    """Formats logs as single-line JSON for Google Cloud Logging."""

    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "severity": record.levelname,
            "message": record.getMessage(),
        }
        extra_fields = getattr(record, "extra_fields", None)
        if isinstance(extra_fields, dict):
            log_entry.update(extra_fields)
        return json.dumps(log_entry)


def _configure_logger() -> logging.Logger:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(CloudLoggingFormatter())
    root_logger = logging.getLogger("gcs_event_listener")
    root_logger.setLevel(logging.INFO)
    root_logger.handlers = [handler]
    root_logger.propagate = False
    return root_logger


logger = _configure_logger()


@app.route("/healthz", methods=["GET"])
def healthz():
    return "ok", 200


@app.route("/", methods=["POST"])
def handle_gcs_event():
    payload = request.get_json(silent=True) or {}
    bucket = payload.get("bucket")
    file_name = payload.get("name")

    if not bucket or not file_name:
        logger.warning(
            "Ignoring malformed event: missing bucket or file name",
            extra={
                "extra_fields": {
                    "event_id": request.headers.get("ce-id"),
                    "event_type": request.headers.get("ce-type"),
                }
            },
        )
        return "ignored", 200

    metadata = {
        "event_id": request.headers.get("ce-id"),
        "event_type": request.headers.get("ce-type"),
        "event_time": request.headers.get("ce-time"),
        "bucket": bucket,
        "file_name": file_name,
        "size_bytes": int(payload["size"]) if payload.get("size") is not None else None,
        "content_type": payload.get("contentType"),
        "generation": payload.get("generation"),
        "storage_class": payload.get("storageClass"),
        "time_created": payload.get("timeCreated"),
        "updated": payload.get("updated"),
        "md5_hash": payload.get("md5Hash"),
        "crc32c": payload.get("crc32c"),
    }

    logger.info(f"File received: {file_name}", extra={"extra_fields": metadata})
    return "ok", 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    app.run(host="0.0.0.0", port=port)

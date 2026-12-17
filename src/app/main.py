

import os
import sys
import json
import logging

from fastapi import FastAPI, Request # type: ignore
from fastapi.responses import PlainTextResponse # type: ignore

app = FastAPI(
    title = "GDW File Watcher",
    docs_url = None,
    redoc_url = None,
    openapi_url = None
)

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
    root_logger = logging.getLogger("abac_gdw_file_watcher")
    root_logger.setLevel(logging.INFO)
    root_logger.handlers = [handler]
    root_logger.propagate = False
    return root_logger

logger = _configure_logger()


def _to_int(value):
    try:
        return int(value) if value is not None else None
    except (TypeError, ValueError):
        return None

@app.get("/healthz", response_class=PlainTextResponse)
async def healthz() -> str:
    return "ok"

@app.post("/", response_class=PlainTextResponse)
async def handle_gcs_event(request: Request) -> PlainTextResponse:
    try:
        payload = await request.json()
    except Exception:
        payload = {}
    if not isinstance(payload, dict):
        payload = {}

    headers = request.headers
    bucket = payload.get("bucket")
    file_name = payload.get("name")

    if not bucket or not file_name:
        logger.warning(
            "Ignoring malformed event: missing bucket or file name",
            extra={
                "extra_fields": {
                    "event_id": headers.get("ce-id"),
                    "event_type": headers.get("ce-type"),
                }
            },
        )
        return PlainTextResponse("ignored", status_code=200)

    metadata = {
        "event_id": headers.get("ce-id"),
        "event_type": headers.get("ce-type"),
        "event_time": headers.get("ce-time"),
        "bucket": bucket,
        "file_name": file_name,
        "size_bytes": _to_int(payload.get("size")),
        "content_type": payload.get("contentType"),
        "generation": payload.get("generation"),
        "storage_class": payload.get("storageClass"),
        "time_created": payload.get("timeCreated"),
        "updated": payload.get("updated"),
        "md5_hash": payload.get("md5Hash"),
        "crc32c": payload.get("crc32c"),
    }

    logger.info("File received: %s", file_name, extra={"extra_fields": metadata})
    return PlainTextResponse("ok", status_code=200)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host = "0.0.0.0",
        port = int(os.environ.get("PORT", "8080"))
    )

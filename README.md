# GDW File Watcher

A small event-driven service on Google Cloud. When a file is uploaded to the landing bucket, it logs the file's metadata.

## How it works

1. A file is uploaded to the **landing bucket** (Cloud Storage).
2. **Eventarc** detects the `object.finalized` event and sends it to Cloud Run.
3. The **Cloud Run** service (`gdw-file-watcher`, Python/Flask) reads the file's metadata: name, size, content type, generation, storage class, timestamps and checksums.
4. It writes one structured JSON log line per file to **Cloud Logging**.

This is step 1 of a larger ingestion pipeline. It does not yet process, move or validate files.

## Repo layout

- `src/app/` is the Flask service and its Dockerfile.
- `.github/workflows/` holds the CI/CD workflows, `ci/cd-cloud-run.yml`.


## Quick test

Upload any file to the landing bucket, then check Cloud Logging for the "File received" entry from `gdw-file-watcher`.


## Roadmap

Move processed files to a work bucket, route bad files to a reject bucket by date, copy to an archive bucket, add a unique key, and make file handling config-driven.

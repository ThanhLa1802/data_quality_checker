from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from uuid import uuid4
import datetime
from app.utils.s3 import upload_fileobj
from app.config import S3_BUCKET

app = FastAPI(title="AI Data Quality - Upload API")

@app.post("/upload")
async def upload_csv(file: UploadFile = File(...)):
    # Basic validations
    if not file.filename.lower().endswith((".csv", ".parquet")):
        raise HTTPException(status_code=400, detail="Only CSV or Parquet allowed")

    # generate file_id and key
    file_id = f"{datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%S')}-{uuid4().hex[:8]}-{file.filename}"
    key = f"uploads/{datetime.datetime.utcnow().strftime('%Y/%m/%d')}/{file_id}"

    # rewind file pointer
    file.file.seek(0)

    # upload file (file.file là file-like)
    result = upload_fileobj(file.file, key, content_type=file.content_type)

    if not result["success"]:
        raise HTTPException(status_code=500, detail=f"Upload failed: {result['error']}")

    return JSONResponse({"file_id": file_id, "s3_key": key, "s3_url": result["url"]})

    
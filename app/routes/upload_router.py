import os
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Body
from app.auth.jwt_middleware import verify_jwt
from app.config import UPLOAD_FOLDER
from app.services.audio_chunker import chunk_audio
from app.services.transcriber import transcribe_chunk
from groq import Groq

router = APIRouter(prefix="/audio")

# Load Groq API Key from environment variable
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise Exception("GROQ_API_KEY is not set in environment variables")

# Initialize Groq Client
client = Groq(api_key=GROQ_API_KEY)


@router.post("/upload")
async def upload_audio(
    file: UploadFile = File(...),
    user=Depends(verify_jwt)
):
    if not file.filename.endswith((".mp3", ".wav", ".m4a")):
        raise HTTPException(status_code=400, detail="Invalid audio format")

    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)

    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    return {
        "message": "File uploaded successfully",
        "file_path": file_path,
        "uploaded_by": user["email"]
    }


@router.get("/chunk")
def test_chunk(file_path: str):
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")

    chunks = chunk_audio(file_path)

    return {
        "total_chunks": len(chunks),
        "chunks": chunks
    }


@router.post("/transcribe")
async def transcribe_audio(file_path: str = Body(..., embed=True)):

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")

    chunks = chunk_audio(file_path)

    results = []
    for chunk in chunks:
        text = transcribe_chunk(chunk)

        if not text or text.strip() == "":
            continue

        results.append({
            "chunk": chunk,
            "text": text
        })

    return {
        "total_chunks": len(results),
        "transcriptions": results
    }


@router.post("/summarize")
async def summarize_text(payload: dict = Body(...)):
    text = payload.get("text", "")
    
    if not text.strip():
        raise HTTPException(status_code=400, detail="No text provided")

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
    "role": "system",
    "content": """
Summarize the text ONLY in clean bullet points.

STRICT RULES:
- NO bold text
- NO **asterisks** anywhere
- NO Markdown formatting
- Only plain text bullets
- Bullet symbol: •
- Put one bullet per line with a blank line after each

Example:

• Confidence – nothing is impossible for me

• Focus – ability to regain control

• Quick Learning – adapt rapidly
"""
},

                {"role": "user", "content": text}
            ],
        )

        summary = response.choices[0].message.content
        return {"summary": summary}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

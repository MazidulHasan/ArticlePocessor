from fastapi import FastAPI
from pydantic import BaseModel
import uuid
import httpx
import os
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

app = FastAPI()

# Your n8n webhook URL from environment variable
N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # Allow all for testing. Replace with Lovable domain later.
    allow_credentials=True,
    allow_methods=["*"],   # Allow POST + OPTIONS
    allow_headers=["*"],   # Allow JSON headers
)


# Index Route
@app.get("/")
def read_root():
    return {"message": "Hello world"}


# Define what FastAPI expects from Lovable
class LovableData(BaseModel):
    email: str
    article: str

@app.post("/lovable-hook")
async def receive_from_lovable(data: LovableData):
    # Generate session ID
    session_id = str(uuid.uuid4())

    # Prepare payload for n8n
    payload = {
        "session_id": session_id,
        "email": data.email,
        "article": data.article
    }

    # Send to n8n webhook
    async with httpx.AsyncClient() as client:
        try:
            await client.post(N8N_WEBHOOK_URL, json=payload)
        except Exception as e:
            return {"status": "error", "message": str(e)}

    # Respond to Lovable
    return {
        "status": "received",
        "session_id": session_id
    }

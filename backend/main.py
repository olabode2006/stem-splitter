from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, File, UploadFile
from fastapi.staticfiles import StaticFiles
from separator import separate
import os

# create the fastapi app instance
app = FastAPI()

#allows frontend to call backend without getting blocked by browser
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# serve the outputs folder so stems are downloadable
app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")

# GET endpoint — confirms the server is running
@app.get("/")
def read_root():
    return {"message": "Stem Splitter API is running!"}

# POST endpoint — accepts an audio file upload
@app.post("/upload")
async def upload(file: UploadFile):
    # read the raw bytes of the uploaded file
    contents = await file.read()

    # open a new file in the uploads folder and write the bytes to it
    with open(f"uploads/{file.filename}", "wb") as f:
        f.write(contents)

    print(f"Starting separation for {file.filename}")
    output_path = separate(file.filename)
    print(f"Separation complete: {output_path}")

    # return download URLs for each stem
    song_name = os.path.splitext(file.filename)[0]
    return {
        "filename": file.filename,
        "vocals": f"/outputs/htdemucs/{song_name}/vocals.wav",
        "drums": f"/outputs/htdemucs/{song_name}/drums.wav",
        "bass": f"/outputs/htdemucs/{song_name}/bass.wav",
        "other": f"/outputs/htdemucs/{song_name}/other.wav",
    }
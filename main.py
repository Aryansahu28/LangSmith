import os
import shutil
import tempfile
from fastapi import FastAPI, File, UploadFile, Form, BackgroundTasks
from rag_agent import setup_pipeline_and_query

app = FastAPI()

def cleanup_temporary_file(filepath: str):
    """Utility function to delete the file."""
    if os.path.exists(filepath):
        os.remove(filepath)
        print(f"Cleaned up temporary file: {filepath}")

@app.post("/process-file/")
async def process_file(
    background_tasks: BackgroundTasks, 
    file: UploadFile = File(...),
    query: str = Form(...)
):
    """
    Saves an uploaded file to a temporary location, 
    processes it, and schedules it for deletion.
    """
    # 1. Create a temporary file that does NOT delete itself immediately.
    # We set delete=False so we can safely read/process it in our code.
    tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=f"_{file.filename}")
    tmp_file_path = tmp_file.name

    try:
        # 2. Save the uploaded file to the temporary location
        with open(tmp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # 3. --- DO YOUR WORK HERE ---
        print("PDF RAG ready. Ask a question (or Ctrl+C to exit).")
        print("Your query is ",query)
        ans = setup_pipeline_and_query(tmp_file_path, query)
        print("\nA:", ans)
        file_size = os.path.getsize(tmp_file_path)
        
        # 4. Schedule the cleanup task. 
        # This executes AFTER the return statement sends the response.
        background_tasks.add_task(cleanup_temporary_file, tmp_file_path)

        # 5. Return your results
        return {
            "message": "File processed successfully.",
            "filename": file.filename,
            "temporary_location": tmp_file_path,
            "size_in_bytes": file_size,
            "query":query,
            "ans":ans,
            "status": "Scheduled for deletion"
        }

    except Exception as e:
        # If an error occurs during processing, ensure the file is still deleted
        cleanup_temporary_file(tmp_file_path)
        return {"error for not processing": str(e)}
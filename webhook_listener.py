# # import os
# # import shutil
# # import requests
# # from fastapi import FastAPI, BackgroundTasks

# # app = FastAPI()

# # # 📝 RETAIN THIS: Just change the variables inside
# # GOOGLE_FILE_URL = "https://docs.google.com/uc?export=download&id="
# # MODEL_ID = "1wawdkce5jeTy73dpcMnf-0S-opSgRP0I"  # We will fill this in Phase 3
# # LOCAL_MODEL_PATH = "./models/active_model.onnx"
# # TEMP_MODEL_PATH = "./models/downloading_model.tmp"
# import os
# import shutil
# import requests
# from fastapi import FastAPI, BackgroundTasks
# from pydantic import BaseModel

# app = FastAPI()

# GOOGLE_FILE_URL = "https://docs.google.com/uc?export=download&id="
# MODEL_ID = "1wawdkce5jeTy73dpcMnf-0S-opSgRP0I"  
# TARGET_DIR = "./models/"

# # We define a schema so Google can send us the filename
# class WebhookPayload(BaseModel):
#     filename: str

# def download_and_overwrite(filename: str):
#     local_model_path = os.path.join(TARGET_DIR, filename)
#     temp_model_path = os.path.join(TARGET_DIR, "downloading_model.tmp")
    
#     print(f"⚠️ Change detected on Drive! Preparing to update {filename}...")
#     url = f"{GOOGLE_FILE_URL}{MODEL_ID}"
    
#     # 1. Download to temporary file
#     with requests.get(url, stream=True) as r:
#         r.raise_for_status()
#         with open(temp_model_path, 'wb') as f:
#             for chunk in r.iter_content(chunk_size=8192):
#                 f.write(chunk)
                
#     # 2. CHECK IF EXISTS AND REPLACE
#     if os.path.exists(local_model_path):
#         os.remove(local_model_path)
#         print(f"🗑️ Found existing {filename}. Erased it completely.")
        
#     # Move the new file into place
#     shutil.move(temp_model_path, local_model_path)
#     print(f"✨ SUCCESS: {filename} has been replaced and is ready!")

# @app.post("/webhook/model-updated")
# async def trigger_endpoint(payload: WebhookPayload, background_tasks: BackgroundTasks):
#     # Receives the filename from Google Apps Script and processes it
#     background_tasks.add_task(download_and_overwrite, payload.filename)
#     return {"status": "processing"}

# if __name__ == "__main__":
#     import uvicorn
#     os.makedirs(TARGET_DIR, exist_ok=True)
#     uvicorn.run(app, host="0.0.0.0", port=8000)
import os
import shutil
import requests
from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel

app = FastAPI()

TARGET_DIR = "./models/"

class NewModelPayload(BaseModel):
    file_id: str
    filename: str

def download_and_purge_old(file_id: str, filename: str):
    local_model_path = os.path.join(TARGET_DIR, filename)
    temp_model_path = os.path.join(TARGET_DIR, "downloading_model.tmp")
    
    print(f"⚠️ Preparing environment for incoming model: {filename}")
    
    # Using the direct web download link. Added '&confirm=t' to bypass Google's large-file virus warning screen automatically.
    url = f"https://docs.google.com/uc?export=download&id={file_id}&confirm=t"
    
    try:
        # Step 1: Download the new model safely first to a temp file.
        # (Your inference script can still read your old model completely uninterrupted right now)
        with requests.get(url, stream=True) as r:
            r.raise_for_status()
            with open(temp_model_path, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)
        
        print(f"📥 Download complete. Initiating local directory purge...")
                    
        # Step 2: LOCAL PURGE (Only happens AFTER a 100% successful download)
        # We look inside the folder and erase absolutely everything that is NOT our new temp file
        for existing_file in os.listdir(TARGET_DIR):
            existing_file_path = os.path.join(TARGET_DIR, existing_file)
            if existing_file != "downloading_model.tmp": 
                try:
                    if os.path.isfile(existing_file_path) or os.path.islink(existing_file_path):
                        os.unlink(existing_file_path)
                    elif os.path.isdir(existing_file_path):
                        shutil.rmtree(existing_file_path)
                    print(f"🗑️ Cleaned up old local model file: {existing_file}")
                except Exception as e:
                    print(f"Could not delete {existing_file}: {e}")
        
        # Step 3: ATOMIC SWAP (Instantly makes the temp file the active model in milliseconds)
        shutil.move(temp_model_path, local_model_path)
        print(f"✨ DEPLOYED: Local system is wiped clean. Only '{filename}' exists now.")
        
    except Exception as e:
        print(f"❌ Error during update phase: {e}")
        if os.path.exists(temp_model_path):
            os.remove(temp_model_path)

@app.post("/webhook/model-updated")
async def trigger_endpoint(payload: NewModelPayload, background_tasks: BackgroundTasks):
    background_tasks.add_task(download_and_purge_old, payload.file_id, payload.filename)
    return {"status": "accepted"}

if __name__ == "__main__":
    import uvicorn
    os.makedirs(TARGET_DIR, exist_ok=True)
    uvicorn.run(app, host="0.0.0.0", port=8000)


# try:

# ```
# while True:

#     for frame in preprocess(video_path):

#         results = inference(
#             frame,
#             model
#         )

#         output_frame = metadata.postprocess(
#             frame,
#             results
#         )

#         cv2.imshow(
#             "YOLO + SORT Tracking",
#             output_frame
#         )

#         if cv2.waitKey(1) & 0xFF == ord("q"):
#             raise KeyboardInterrupt
# ```

# finally:

# ```
# metadata.close()

# cv2.destroyAllWindows()
# ```

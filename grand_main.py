import subprocess
from fastapi import FastAPI, HTTPException
import uvicorn
import os

app = FastAPI()

@app.post("/launch")
async def launch_app():
    """
    Launch the HSARN Electron application by executing the launch.bat script.
    """
    try:
        # Construct path to the batch file relative to this script
        base_dir = os.path.dirname(os.path.abspath(__file__))
        bat_path = os.path.join(base_dir, "launch.bat")
        
        # Execute the batch file
        subprocess.Popen([bat_path], shell=True)
        return {"message": "HSARN application launch initiated."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to launch application: {e}")

if __name__ == "__main__":
    print("Starting HSARN Launcher API...")
    uvicorn.run(app, host="127.0.0.1", port=8001)

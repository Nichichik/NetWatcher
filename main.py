from fastapi import FastAPI
import database
import models

app = FastAPI(title="NetWatcher API")

models.Base.metadata.create_all(bind=database.engine)

@app.get("/")
def read_root():
    return {"status": "NetWatcher is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
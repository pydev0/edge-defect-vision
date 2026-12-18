from fastapi import FastAPI

app=FastAPI()

@app.get("/")
def home():
    return {"message":"Defect inspection api is running"}

@app.get("/health")
def check_server():
    return {"status":"ok"}
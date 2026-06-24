from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def oi():
    return{
        "msg": "oi :)"
    }

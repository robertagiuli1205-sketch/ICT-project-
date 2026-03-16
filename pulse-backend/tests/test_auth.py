from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.security.auth import create_access_token, get_current_user


app = FastAPI()


@app.get("/protected")
async def protected(user: str = Depends(get_current_user)):
    return {"user": user}


client = TestClient(app)


def test_jwt_auth_success():
    token = create_access_token("tester", expires_minutes=5)
    resp = client.get("/protected", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json() == {"user": "tester"}


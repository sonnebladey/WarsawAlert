from fastapi import APIRouter

router = APIRouter(tags=["System"]) 

@router.get("/health")
def get_health():
    return {"status": "ok"}


@router.get("/version")
def get_version():
    return {"version": "0.1.0"}

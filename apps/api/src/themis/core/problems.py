from fastapi import Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel


class Problem(BaseModel):
    type: str
    title: str
    status: int
    detail: str
    instance: str
    request_id: str


def problem(request: Request, status: int, code: str, title: str) -> JSONResponse:
    request_id = str(request.state.request_id)
    payload = Problem(
        type=f"urn:themis:problem:{code}",
        title=title,
        status=status,
        detail=title,
        instance=f"urn:uuid:{request_id}",
        request_id=request_id,
    )
    return JSONResponse(
        payload.model_dump(), status_code=status, media_type="application/problem+json"
    )

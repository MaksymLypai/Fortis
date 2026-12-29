from fastapi import APIRouter, HTTPException
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel

from .. import store, triage

router = APIRouter(prefix="/triage", tags=["triage"])


class DecisionRequest(BaseModel):
    message_id: int
    decision: str
    analyst: str
    reason: str = ""


def _require_engagement(engagement_id: str) -> None:
    if not store.get_engagement(engagement_id):
        raise HTTPException(404, "Engagement not found.")


@router.get("/{engagement_id}")
async def list_items(engagement_id: str):
    _require_engagement(engagement_id)
    keep = ("message_id", "suggested", "warning")
    shown = ("decision", "analyst", "reason", "created_at")
    return {"items": [{**{k: i[k] for k in keep},
                       "decision": {k: i["decision"][k] for k in shown} if i["decision"] else None}
                      for i in triage.items(engagement_id)]}


@router.post("/{engagement_id}")
async def decide(engagement_id: str, req: DecisionRequest):
    _require_engagement(engagement_id)
    try:
        return triage.decide(engagement_id, req.message_id, req.decision, req.analyst, req.reason)
    except KeyError as e:
        raise HTTPException(404, e.args[0])
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("/{engagement_id}/log")
async def log(engagement_id: str):
    _require_engagement(engagement_id)
    return triage.log(engagement_id)


@router.get("/{engagement_id}/{message_id}/handover", response_class=PlainTextResponse)
async def handover(engagement_id: str, message_id: int):
    _require_engagement(engagement_id)
    try:
        return triage.handover(engagement_id, message_id)
    except PermissionError as e:
        raise HTTPException(409, str(e))

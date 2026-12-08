
from fastapi import APIRouter, HTTPException, Query
from database.prediction_history import get_prediction_history

router = APIRouter(prefix="/api", tags=["Prediction History"])


@router.get("/prediction-history")
def prediction_history(user_id: int = Query(..., ge=1)):
    try:
        rows = get_prediction_history(user_id)

        history = [
            {
                "prediction_id": row[0],
                "user_id": row[1],
                "image_path": row[2],
                "crop": row[3],
                "disease": row[4],
                "confidence": float(row[5]) if row[5] is not None else None,
                "created_at": row[6].isoformat() if row[6] else None,
            }
            for row in rows
        ]

        return {
            "success": True,
            "user_id": user_id,
            "history": history,
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Could not load prediction history: {exc}",
        ) from exc

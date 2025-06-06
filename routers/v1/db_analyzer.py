from fastapi import APIRouter, Request
from pydantic import BaseModel
from utils.response_handler import success_response
from services.db_analyze_service import (
    analyze_database_with_summary,
    analyze_database_with_insights,
)

# Initialize router
router = APIRouter(prefix="/sql", tags=["SQL Analyzer v1"])


class SQLAnalyzerRequest(BaseModel):
    connection_url: str


@router.post("/summery-analyzer")
async def summery_analyzer(req: SQLAnalyzerRequest, request: Request):
    client_ip = request.client.host  # Can be used for logging if needed
    result = analyze_database_with_summary(req.connection_url)
    return success_response(data=result)


# {
#   "connection_url": "mysql+pymysql://root:syborg2290@localhost:3306/aquafresh_db"
# }


@router.post("/insights-analyzer")
async def insights_analyzer(req: SQLAnalyzerRequest, request: Request):
    client_ip = request.client.host  # Can be used for logging if needed
    result = analyze_database_with_insights(req.connection_url)
    return success_response(data=result)

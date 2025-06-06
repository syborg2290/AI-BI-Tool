import json
from fastapi import APIRouter, Request
from pydantic import BaseModel
from typing import List, Any, Dict
from utils.response_handler import success_response
from services.sql_generator_service_deepseek_r1 import generate_sql_service_dsr1
from services.sql_generator_service_sqlcoder import generate_sql_service_sc
from services.multi_agent_db_analyzer_service_crewai import (
    generate_sql_from_prompts_crewai,
)
from services.multi_agent_db_analyzer_service_langgraph import (
    generate_sql_from_prompts_langchain,
)

# Initialize router
router = APIRouter(prefix="/sql", tags=["SQL Generator v1"])


class SQLGeneratorRequest(BaseModel):
    query: str
    db_url: str


class SQLQueryRequest(BaseModel):
    db_schema: Dict[str, Any]
    db_feedback: Dict[str, Any]
    prompts: List[str]


@router.post("/generate-deepseek-r1")
async def generate_sql(req: SQLGeneratorRequest, request: Request):
    client_ip = request.client.host  # Can be used for logging if needed
    result = generate_sql_service_dsr1(req.query, req.db_url)
    return success_response(data=result)


@router.post("/generate-sqlcoder")
async def generate_sql(req: SQLGeneratorRequest, request: Request):
    client_ip = request.client.host  # Can be used for logging if needed
    result = generate_sql_service_sc(req.query, req.db_url)
    return success_response(data=result)


@router.post("/langchain/generate-from-prompts")
def generate_sql(req: SQLQueryRequest, request: Request):
    client_ip = request.client.host  # Can be used for logging if needed
    # Convert dict to string
    schema_str = json.dumps(req.db_schema, indent=2)
    feedback_str = json.dumps(req.db_feedback, indent=2)
    result = generate_sql_from_prompts_langchain(
        schema_str,
        feedback_str,
        req.prompts,
    )
    return success_response(data=result)


@router.post("/crewai/generate-from-prompts")
def generate_sql(req: SQLQueryRequest, request: Request):
    client_ip = request.client.host  # Can be used for logging if needed
    # Convert dict to string
    schema_str = json.dumps(req.db_schema, indent=2)
    result = generate_sql_from_prompts_crewai(schema_str, req.prompts)
    return success_response(data=result)

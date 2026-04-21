import asyncio
import os
import shutil
from pathlib import Path
from typing import List

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.agents.finance_agent import run_equity_copilot
from app.models.equity import (
    AskRequest,
    EquityGrant,
    ReportRequest,
    ScenarioRequest,
    TaxProfileRequest,
    UpsertGrantsRequest,
    UploadDocumentResponse,
)
from fastapi.responses import FileResponse, JSONResponse
from app.services.document_service import (
    DocumentExtractionError,
    equity_document_service,
)
from app.services.equity_service import equity_workspace_service
from app.services.rag_service import RAGDependencyError, rag_service
from app.services.report_service import report_service


app = FastAPI(title="Equity Intelligence Platform")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class LegacyPortfolioRequest(BaseModel):
    user_id: str
    stocks: List[str]
    investment: List[float]


@app.get("/health")
async def health():
    return {"status": "ok", "product": "equity-intelligence-platform"}


@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return FileResponse("frontend/favicon.ico") if os.path.exists("frontend/favicon.ico") else JSONResponse({})


@app.post("/ask")
async def ask_query(request: AskRequest):
    try:
        response = await run_equity_copilot(request.query, request.user_id)
        return {
            "query": request.query,
            "user_id": request.user_id,
            "response": response,
            "data_sources": [
                "equity_workspace",
                "recommendation_engine",
                "tax_engine",
                "market_data",
                "rag",
            ],
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/equity/grants")
async def upsert_grants(request: UpsertGrantsRequest):
    workspace = equity_workspace_service.replace_grants(request.user_id, request.grants)
    return {
        "user_id": request.user_id,
        "grant_count": len(workspace.grants),
        "dashboard": equity_workspace_service.build_dashboard(request.user_id),
    }


@app.post("/equity/tax-profile")
async def update_tax_profile(request: TaxProfileRequest):
    workspace = equity_workspace_service.upsert_tax_profile(request.user_id, request.profile)
    return {"user_id": request.user_id, "tax_profile": workspace.tax_profile}


@app.get("/equity/dashboard/{user_id}")
async def get_dashboard(user_id: str):
    return equity_workspace_service.build_dashboard(user_id)


@app.get("/equity/recommendation/{user_id}")
async def get_recommendation(user_id: str):
    return equity_workspace_service.get_recommendation(user_id)


@app.post("/equity/scenarios/compare")
async def compare_scenario(request: ScenarioRequest):
    return equity_workspace_service.compare_scenario(
        user_id=request.user_id,
        scenario_name=request.scenario_name,
        sale_price=request.sale_price,
        shares_to_sell=request.shares_to_sell,
        target_grant_ids=request.target_grant_ids,
    )


@app.get("/equity/alerts/{user_id}")
async def get_alerts(user_id: str):
    return equity_workspace_service.build_dashboard(user_id).alerts


@app.post("/equity/report")
async def create_report(request: ReportRequest):
    report_path = report_service.generate_workspace_report(request.user_id, request.report_name)
    return {"user_id": request.user_id, "report_path": str(report_path)}


@app.post("/documents/upload", response_model=UploadDocumentResponse)
async def upload_document(
    user_id: str = Form("default_user"),
    file: UploadFile = File(...),
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    data_dir = Path("data/uploads")
    data_dir.mkdir(parents=True, exist_ok=True)
    temp_path = data_dir / file.filename

    with temp_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        parsed_document = equity_document_service.parse_pdf(str(temp_path))
        chunks_ingested = 0
        try:
            chunks_ingested = await asyncio.wait_for(
                rag_service.ingest_pdf(str(temp_path)),
                timeout=4,
            )
        except (RAGDependencyError, asyncio.TimeoutError, Exception):
            chunks_ingested = 0

        equity_workspace_service.attach_document(user_id, parsed_document)
        return UploadDocumentResponse(
            user_id=user_id,
            filename=file.filename,
            chunks_ingested=chunks_ingested,
            parsed_document=parsed_document,
            imported_grants=len(parsed_document.extracted_grants),
        )
    except DocumentExtractionError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


@app.post("/ingest-docs", response_model=UploadDocumentResponse)
async def ingest_docs_legacy(
    user_id: str = Form("default_user"),
    file: UploadFile = File(...),
):
    return await upload_document(user_id=user_id, file=file)


@app.post("/portfolio/analyze")
async def analyze_legacy_portfolio(request: LegacyPortfolioRequest):
    if len(request.stocks) != len(request.investment):
        raise HTTPException(
            status_code=400,
            detail="Stocks and investment lists must be of the same length.",
        )

    grants = []
    for index, (symbol, investment) in enumerate(zip(request.stocks, request.investment), start=1):
        synthetic_price = max(investment / 100, 1.0)
        grants.append(
            EquityGrant(
                grant_id=f"{symbol.upper()}-LEGACY-{index}",
                company_name=symbol.upper(),
                ticker=symbol.upper(),
                grant_type="RSU",
                granted_shares=100,
                vested_shares=100,
                unvested_shares=0,
                strike_price=0.0,
                current_share_price=synthetic_price,
                fair_market_value_at_vest=synthetic_price,
                notes="Synthetic grant generated from legacy portfolio input.",
            )
        )

    workspace = equity_workspace_service.replace_grants(request.user_id, grants)
    return equity_workspace_service.build_dashboard(request.user_id)


app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")


# Catch-all for frontend routing (if needed) or simple error handling
@app.exception_handler(404)
async def custom_404_handler(request, __):
    if not request.url.path.startswith("/equity") and not request.url.path.startswith("/ask"):
        return FileResponse("frontend/index.html")
    return JSONResponse({"detail": "Not Found"}, status_code=404)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)

import asyncio
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from app.services.document_service import equity_document_service
from app.services.equity_service import equity_workspace_service
from app.services.rag_service import rag_service
from app.services.report_service import report_service

async def run_e2e_test():
    user_id = "test_user_e2e"
    pdf_path = "data/sample_financial_report_q1_2026.pdf"
    
    print(f"--- Starting E2E Test for User: {user_id} ---")
    
    # 1. Parse PDF
    print(f"[1/5] Parsing PDF: {pdf_path}")
    parsed_doc = equity_document_service.parse_pdf(pdf_path)
    print(f"      Parsed Type: {parsed_doc.document_type}")
    print(f"      Metrics Found: {list(parsed_doc.extracted_metrics.keys())}")
    print(f"      Grants Extracted: {len(parsed_doc.extracted_grants)}")
    
    # 2. Ingest into RAG
    print("[2/5] Ingesting into RAG...")
    chunks = await rag_service.ingest_pdf(pdf_path)
    print(f"      Chunks ingested: {chunks}")
    
    # 3. Attach to Workspace
    print("[3/5] Attaching document to workspace...")
    workspace = equity_workspace_service.attach_document(user_id, parsed_doc)
    print(f"      Workspace Document Count: {len(workspace.documents)}")
    
    # 4. Validate Dashboard
    print("[4/5] Building Dashboard...")
    dashboard = equity_workspace_service.build_dashboard(user_id)
    print(f"      Total Holdings: ${dashboard.total_holdings_value:,.2f}")
    print(f"      Alerts Generated: {len(dashboard.alerts)}")
    
    # 5. Generate Strategy Report
    print("[5/5] Generating PDF Report...")
    report_path = report_service.generate_workspace_report(user_id, "e2e_test_report")
    print(f"      Report generated at: {report_path}")
    
    # 6. Cleanup (optional, but good for enterprise tests)
    workspace_path = Path(f"data/workspaces/{user_id}.json")
    if workspace_path.exists():
        workspace_path.unlink()
        print(f"--- Cleanup: Deleted workspace {workspace_path} ---")

    print("\n--- E2E Test Completed Successfully! ---")

if __name__ == "__main__":
    asyncio.run(run_e2e_test())

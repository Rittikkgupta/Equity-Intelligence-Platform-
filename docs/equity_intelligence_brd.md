# Equity Intelligence Platform BRD

## 1. Product Summary

The Equity Intelligence Platform is an AI-powered decision support system for employees, executives, advisors, and wealth managers who need help understanding and optimizing equity compensation.

The platform turns complex equity and tax data into simple, actionable guidance such as:
- Hold
- Sell
- Exercise
- Wait until a specific vesting or tax event

This is not just a dashboard. It is a decision intelligence platform for money, focused on equity compensation outcomes.

## 2. Problem Statement

Users with RSUs, stock options, ESOPs, and concentrated company-stock exposure often struggle to answer questions such as:
- How much of my equity is vested vs unvested?
- When should I exercise my options?
- What tax will I owe if I sell now?
- Am I too concentrated in company stock?
- What is the best strategy under different price and tax scenarios?

Poor decisions can lead to:
- Unnecessary tax costs
- Overexposure to a single stock
- Missed exercise windows
- Missed vesting or liquidity opportunities

## 3. Product Goal

Build an AI-powered SaaS platform that helps users ingest equity documents, understand holdings, simulate outcomes, and receive personalized decision support for equity compensation.

## 4. Target Users

### Primary Users
- Employees with RSUs, stock options, and ESOPs
- Startup employees with illiquid or partially liquid equity
- Senior executives and CXOs with concentrated stock exposure

### Secondary Users
- Financial advisors
- Wealth managers
- Tax planners

## 5. Business Objectives

- Increase wealth optimization for users
- Reduce tax leakage from poor timing decisions
- Simplify complex equity planning workflows
- Create a subscription SaaS for individuals and advisors
- Differentiate with AI-driven decision support, not just reporting

## 6. Core Value Proposition

Users upload statements and ask questions in plain language. The platform extracts equity data, calculates risks and tax implications, and recommends actions.

Core transformation:

Complex financial data -> structured holdings + scenario analysis -> clear next-best action

## 7. Core Features To Replicate

### 7.1 AI Document Reader

Users can upload:
- Equity statements
- Grant notices
- Vesting schedules
- Brokerage PDFs
- Cap table exports

The system extracts:
- Grant type
- Grant date
- Strike price
- Number of shares
- Vesting schedule
- Expiration date
- Current holdings summary

### 7.2 Equity Dashboard

The dashboard should show:
- Total equity value
- Vested vs unvested holdings
- Exercisable options
- Unrealized gain
- Company-stock concentration
- Upcoming vesting milestones

### 7.3 Priority Score / Decision Engine

The platform should recommend:
- Sell now
- Hold
- Exercise now
- Exercise later

Inputs:
- Market price
- Strike price
- Tax impact
- Vesting timeline
- Expiration window
- Portfolio concentration
- Liquidity needs

### 7.4 Strategy Builder

Users can compare scenarios such as:
- Exercise now vs later
- Sell vested RSUs now vs hold
- Partial sale vs full sale
- High-price vs low-price future cases

Outputs:
- Estimated taxes
- Net proceeds
- Concentration changes
- Risk tradeoffs

### 7.5 AI Copilot

Users can ask:
- Should I exercise my options now?
- What happens if I sell half my RSUs?
- How much tax would I owe?
- What is my largest concentration risk?

### 7.6 Smart Alerts

The platform should notify users about:
- Vesting events
- Option expirations
- Price thresholds
- Tax filing deadlines
- Portfolio concentration warnings

### 7.7 Reports

Generate downloadable reports such as:
- Equity summary report
- Strategy comparison report
- Tax projection summary
- Advisor-ready client briefing

### 7.8 Tax Planning Engine

The system should estimate:
- Ordinary income tax
- Capital gains tax
- AMT exposure for option exercises
- Net proceeds after tax

## 8. Key Use Cases

### Use Case 1: Upload Equity Statement
- Input: PDF or CSV
- Output: structured equity records

### Use Case 2: View Dashboard
- Output: holdings, vesting, value, risk, concentration

### Use Case 3: Get Decision Guidance
- Output: sell, hold, or exercise recommendation

### Use Case 4: Run Tax Simulation
- Input: salary, tax assumptions, stock price, sale/exercise action
- Output: estimated tax liability and net outcome

### Use Case 5: Compare Strategies
- Input: multiple scenarios
- Output: side-by-side projected outcomes

### Use Case 6: Ask AI Questions
- Input: natural language
- Output: grounded, contextual financial guidance

## 9. Functional Requirements

### 9.1 User Management
- Signup and login
- JWT-based authentication
- Role-based access for individual users and advisors

### 9.2 Document Ingestion
- Upload PDF and CSV files
- Parse equity documents into structured holdings
- Save raw files and extracted entities
- Support reprocessing and manual correction

### 9.3 Equity Data Model
- Grant records
- Vesting events
- Holdings snapshots
- Transactions
- User tax profile

### 9.4 Valuation Engine
- Current value
- Gain/loss calculation
- Intrinsic value for options
- Vested/unvested split

### 9.5 Risk Engine
- Company-stock concentration
- Position concentration score
- Liquidity risk flags
- Time-to-expiry risk

### 9.6 Tax Engine
- Ordinary income estimates
- Capital gains estimates
- AMT simulation
- Net proceeds calculation

### 9.7 Recommendation Engine
- Rule-based MVP
- Later ML/AI-enhanced ranking
- Explainability for each recommendation

### 9.8 AI Layer
- LLM-based question answering
- RAG over uploaded statements and generated reports
- Scenario explanation
- Structured reasoning support for recommendations

### 9.9 Dashboard and Reports
- Portfolio summary
- Grant-level drill-down
- Vesting timeline
- Downloadable PDF reports

### 9.10 Alerts Engine
- Scheduled vesting reminders
- Threshold-based price alerts
- Deadline reminders

## 10. Non-Functional Requirements

- High accuracy for financial calculations
- Strong security for PII and financial data
- Multi-user scalability
- Fast query response times
- Auditable recommendation logic
- Clear separation of user data

## 11. Suggested Architecture

### Backend
- FastAPI for APIs
- Python for business logic
- LangGraph for agent orchestration

### AI Layer
- Mistral and Groq-backed chat orchestration
- RAG for uploaded documents and generated insights

### Document Parsing
- PyMuPDF or similar for PDF extraction in MVP
- Grobid or specialized financial parsers later

### Databases
- PostgreSQL for users, grants, vesting, and tax inputs
- MongoDB or document store for reports and logs if needed
- FAISS or Qdrant for embeddings and retrieval

### Frontend
- React or Next.js
- Dashboard, scenario builder, AI copilot, alert center

### Infrastructure
- Cloud Run or containerized deployment
- Scheduled jobs for alerts and refreshes

## 12. MVP Scope

The MVP should include only the essentials needed to prove value.

### In Scope
- PDF upload and parsing
- Basic equity holdings extraction
- Basic dashboard
- Simple tax calculator
- AI Q&A using RAG
- Basic rule-based recommendation engine

### Out of Scope
- Full AMT precision engine
- Multi-country tax support
- Real-time brokerage integrations
- Advisor collaboration workflows
- Deep portfolio optimization

## 13. Recommended MVP User Flow

1. User signs up
2. User uploads equity statement PDF
3. System extracts grants and vesting data
4. User sees a dashboard with current exposure
5. User runs a simple scenario
6. AI copilot answers questions grounded in uploaded documents and calculations
7. System generates a recommendation and a short report

## 14. Repo Mapping To Current Codebase

### What Already Exists
- FastAPI app and endpoints
- Basic AI Q&A flow
- PDF ingestion endpoint
- RAG pipeline with local FAISS
- Market/news tool integrations

### What Needs To Be Added
- Equity-specific document extraction
- Grant, vesting, and transaction data models
- Tax calculation engine
- Recommendation engine
- Dashboard APIs tailored to equity compensation
- Alerts and scheduled jobs
- Report generation
- Authentication and multi-user support

## 15. Proposed Build Phases

### Phase 1: Equity Data Foundation
- Define grant and vesting schemas
- Build PDF-to-structured-equity extraction
- Save extracted data persistently

### Phase 2: Decision Support MVP
- Add tax calculator
- Add concentration and exposure scoring
- Add sell/hold/exercise recommendation rules

### Phase 3: Product Experience
- Build equity dashboard
- Add strategy comparison flows
- Add generated report output

### Phase 4: Advisor and Automation Layer
- Add advisor workflows
- Add notifications and scheduled alerts
- Add collaboration and audit trails

## 16. Success Metrics

- Time to onboard a new user from statement upload
- Accuracy of extracted grant data
- Frequency of strategy simulations
- User engagement with AI copilot
- Percentage of users acting on recommendations
- Retention and subscription conversion

## 17. Positioning Statement

This product should be positioned as:

AI-powered decision intelligence for equity compensation

Not just:

Financial dashboard

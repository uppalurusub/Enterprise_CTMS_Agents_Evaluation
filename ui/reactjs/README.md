# Enterprise CTMS Copilot – React TypeScript UI

A modern **React.js + TypeScript frontend application** for interacting with an **Enterprise Clinical Trial Management System (CTMS) Copilot API**.

The application provides a user-friendly interface for Clinical Research and CTMS users to submit natural-language questions across multiple clinical trial management modules.

The frontend integrates with the following REST API endpoint:

```text
POST http://127.0.0.1:8000/api/v1/ctms/copilot
```

The CTMS Copilot can combine:

* SQL Agent execution
* Retrieval-Augmented Generation (RAG)
* CTMS module-specific agents
* Clinical trial contextual information
* Protocol and document retrieval
* AI-generated recommendations

---

## Table of Contents

1. Overview
2. Key Features
3. Technology Stack
4. Project Architecture
5. Project Structure
6. Application Workflow
7. Supported CTMS Modules
8. API Integration
9. Request Model
10. Response Model
11. Installation
12. Environment Configuration
13. Running the Application
14. Component Overview
15. Custom React Hook
16. Error Handling
17. UI and Responsive Design
18. Development Guidelines
19. Production Build
20. Future Enhancements

---

## 1. Overview

The **CTMS Copilot UI** is an enterprise React application designed to provide an intelligent conversational interface for Clinical Trial Management System operations.

Users can select a CTMS functional module and submit questions related to:

* Clinical trial planning
* Study design
* Protocol information
* Clinical trial budgets
* Investigator payments
* Monitoring visits
* CAPA recommendations
* Clinical site performance
* Patient recruitment
* Enrollment performance
* Cross-module CTMS analysis

The application sends structured JSON requests to the CTMS Copilot backend and displays:

* AI-generated Copilot answers
* SQL Agent execution status
* SQL queries
* SQL result data
* RAG execution metrics
* Retrieved document sources
* Agent execution information
* Execution metadata

---

## 2. Key Features

### CTMS Module Selection

Users can select a specific CTMS functional module.

Supported modules include:

* Trial Planning
* Budget Management
* Monitoring
* Site Management
* Patient Recruitment
* Auto / Supervisor

### Predefined Clinical Trial Questions

Each CTMS module contains predefined example questions.

Selecting a module automatically loads a relevant example question.

Example:

```text
Summarize the study design and inclusion criteria for Trial TRL-1001.
```

### Custom Natural-Language Questions

Users can modify the example question or enter a completely custom CTMS question.

### SQL Agent Control

Users can enable or disable SQL Agent execution.

When enabled, the backend can query structured CTMS data.

### RAG Control

Users can enable or disable Retrieval-Augmented Generation.

RAG can retrieve information from clinical trial knowledge documents such as:

* Protocol
* Investigator Brochure

### CTMS Context

The application supports contextual identifiers including:

* Session ID
* User ID
* User Role
* Trial ID
* Protocol ID
* Budget ID
* Site ID
* Monitoring Visit ID
* Patient ID

### Agent Execution Metrics

The response interface displays:

* SQL execution status
* SQL rows returned
* RAG execution status
* Retrieved RAG chunks
* Agent execution status
* Agent execution time

### SQL Query Visualization

When the backend returns an SQL query, the generated query is displayed in a formatted code block.

### SQL Data Visualization

SQL result records are displayed as formatted JSON.

### RAG Source Visualization

Retrieved RAG sources are displayed for transparency and traceability.

### Responsive Design

The application includes responsive CSS layouts for desktop and smaller screen sizes.

---

## 3. Technology Stack

| Technology  | Purpose                          |
| ----------- | -------------------------------- |
| React       | Frontend UI framework            |
| TypeScript  | Static typing                    |
| Vite        | Development and build tooling    |
| Axios       | HTTP API communication           |
| React Hooks | State and application logic      |
| CSS         | UI styling and responsive layout |
| FastAPI     | Expected backend REST API        |

---

## 4. Project Architecture

The frontend follows a modular React architecture.

```text
User
  |
  v
CopilotPage
  |
  +-------------------------+
  |                         |
  v                         v
CopilotForm             ResponseView
  |
  v
useCTMSCopilot
  |
  v
askCTMSCopilot
  |
  v
Axios HTTP Client
  |
  v
FastAPI CTMS Copilot API
  |
  v
POST /api/v1/ctms/copilot
```

The architecture separates:

* API communication
* React components
* Application constants
* Custom hooks
* Pages
* TypeScript models
* Styling

---

## 5. Project Structure

```text
src/
│
├── api/
│   ├── ctmsApi.ts
│   └── httpClient.ts
│
├── components/
│   ├── CopilotForm.tsx
│   └── ResponseView.tsx
│
├── constants/
│   └── modules.ts
│
├── hooks/
│   └── useCTMSCopilot.ts
│
├── pages/
│   └── CopilotPage.tsx
│
├── styles/
│   └── index.css
│
├── types/
│   └── ctms.ts
│
├── App.tsx
└── main.tsx
```

### Folder Responsibilities

| Folder       | Responsibility                             |
| ------------ | ------------------------------------------ |
| `api`        | REST API communication                     |
| `components` | Reusable React UI components               |
| `constants`  | CTMS modules and predefined questions      |
| `hooks`      | Custom React application logic             |
| `pages`      | Page-level React components                |
| `styles`     | Global application styling                 |
| `types`      | TypeScript interfaces and type definitions |

---

## 6. Application Workflow

The application follows the workflow below.

```text
1. User opens CTMS Copilot
        |
        v
2. User selects CTMS module
        |
        v
3. Example question is loaded
        |
        v
4. User modifies or enters a question
        |
        v
5. User enables SQL Agent and/or RAG
        |
        v
6. User clicks "Ask CTMS Copilot"
        |
        v
7. React validates form submission
        |
        v
8. useCTMSCopilot hook executes request
        |
        v
9. ctmsApi sends POST request
        |
        v
10. FastAPI CTMS Copilot processes request
        |
        v
11. CTMS Agent executes
        |
        +-------------------+
        |                   |
        v                   v
    SQL Agent             RAG Engine
        |                   |
        +---------+---------+
                  |
                  v
          Copilot Response
                  |
                  v
           ResponseView
```

---

## 7. Supported CTMS Modules

The application defines CTMS modules using the `CTMSModule` TypeScript union type.

```typescript
export type CTMSModule =
  | "trial_planning"
  | "budget_management"
  | "monitoring"
  | "site_management"
  | "patient_recruitment"
  | "auto";
```

### Trial Planning

Used for:

* Study design analysis
* Inclusion criteria
* Clinical trial endpoints
* Protocol-related questions

Example questions:

```text
Summarize the study design and inclusion criteria for Trial TRL-1001.

Create a Phase III oncology study design.

Explain the primary and secondary endpoints.
```

### Budget Management

Used for:

* Trial budget utilization
* Remaining budget analysis
* Investigator payments
* Budget variance analysis

Example questions:

```text
Show budget utilization and remaining budget for Trial TRL-1001.

List pending investigator payments.

Generate budget variance analysis.
```

### Monitoring

Used for:

* Monitoring visit tracking
* Overdue monitoring visits
* CAPA recommendations

Example questions:

```text
Show active monitoring visits for Trial TRL-1001.

Show overdue monitoring visits.

Generate CAPA recommendations.
```

### Site Management

Used for:

* Clinical site risk analysis
* Site status
* Site performance

Example questions:

```text
Identify high-risk clinical sites with overdue monitoring visits.

Show active clinical sites.

Generate site performance report.
```

### Patient Recruitment

Used for:

* Enrollment progress
* Screening failures
* Recruitment forecasting

Example questions:

```text
Show recruitment progress and identify sites with low enrollment.

List screening failures.

Generate recruitment forecast.
```

### Auto / Supervisor

The Auto module supports cross-functional CTMS questions.

Example:

```text
Which sites have low recruitment and overdue monitoring visits, and what corrective actions do you recommend?
```

The backend Supervisor Agent can determine the appropriate CTMS agent or combination of agents.

---

## 8. API Integration

API communication is implemented using Axios.

### HTTP Client

File:

```text
src/api/httpClient.ts
```

The Axios client defines:

```typescript
baseURL:
  import.meta.env.VITE_API_BASE_URL ??
  "http://127.0.0.1:8000"
```

Default headers:

```json
{
  "Content-Type": "application/json"
}
```

Request timeout:

```text
120000 milliseconds
```

Equivalent to:

```text
120 seconds
```

### CTMS API Service

File:

```text
src/api/ctmsApi.ts
```

The API function is:

```typescript
askCTMSCopilot(payload: CTMSRequest)
```

The request is sent to:

```text
POST /api/v1/ctms/copilot
```

Example:

```typescript
const { data } = await httpClient.post<CTMSResponse>(
  "/api/v1/ctms/copilot",
  payload
);
```

---

## 9. Request Model

The request model is defined using the `CTMSRequest` interface.

```typescript
export interface CTMSRequest {
  question: string;
  session_id: string;
  user_id: string;
  role: string;

  trial_id?: string;
  protocol_id?: string;
  budget_id?: string;
  site_id?: string;
  monitoring_visit_id?: string;
  patient_id?: string;

  module: CTMSModule;

  enable_sql_agent: boolean;
  enable_rag: boolean;

  top_k: number;

  document_types: string[];

  filters: Record<string, string>;

  temperature: number;

  max_tokens: number;

  chat_history: ChatHistoryItem[];

  metadata: Record<string, unknown>;
}
```

### Example Request

```json
{
  "question": "Summarize the study design and inclusion criteria for Trial TRL-1001.",
  "session_id": "SESSION-001",
  "user_id": "CRA100",
  "role": "CRA",
  "trial_id": "TRL-1001",
  "protocol_id": "PROT-1001",
  "module": "trial_planning",
  "enable_sql_agent": true,
  "enable_rag": true,
  "top_k": 5,
  "document_types": [
    "Protocol",
    "Investigator Brochure"
  ],
  "filters": {
    "country": "India",
    "status": "Active"
  },
  "temperature": 0.2,
  "max_tokens": 1500,
  "chat_history": [],
  "metadata": {
    "application": "Enterprise CTMS Copilot"
  }
}
```

---

## 10. Response Model

The backend response is represented by the `CTMSResponse` interface.

```typescript
export interface CTMSResponse {
  status: string;
  message: string;
  answer: string;
  module: string;
  agent: string;

  sql_execution: SQLExecution;

  rag_execution: RAGExecution;

  agent_execution: AgentExecution;

  recommendations: unknown[];

  follow_up_questions: unknown[];

  charts: unknown[];

  tables: unknown[];

  metadata: Record<string, unknown>;

  timestamp: string;
}
```

### SQL Execution

```typescript
export interface SQLExecution {
  executed: boolean;
  query: string;
  rows_returned: number;
  data: Record<string, unknown>[];
}
```

Example:

```json
{
  "executed": true,
  "query": "SELECT * FROM trial WHERE trial_id = 'TRL-1001'",
  "rows_returned": 1,
  "data": []
}
```

### RAG Execution

```typescript
export interface RAGExecution {
  executed: boolean;
  retrieved_chunks: number;
  top_k: number;
  sources: unknown[];
}
```

Example:

```json
{
  "executed": true,
  "retrieved_chunks": 5,
  "top_k": 5,
  "sources": []
}
```

### Agent Execution

```typescript
export interface AgentExecution {
  agent_name: string;
  module: string;
  execution_time: number;
  status: string;
}
```

Example:

```json
{
  "agent_name": "TrialPlanningAgent",
  "module": "trial_planning",
  "execution_time": 2.35,
  "status": "completed"
}
```

---

## 11. Installation

### Prerequisites

Install the following software:

* Node.js 18 or later
* npm
* React-compatible development environment
* Running CTMS FastAPI backend

Verify Node.js:

```bash
node --version
```

Verify npm:

```bash
npm --version
```

### Install Dependencies

Navigate to the React project directory.

```bash
cd ctms-copilot-ui
```

Install dependencies:

```bash
npm install
```

If dependencies are not yet defined, install the core packages:

```bash
npm install react react-dom axios
```

Install development dependencies:

```bash
npm install -D typescript vite @vitejs/plugin-react
```

---

## 12. Environment Configuration

Create a `.env` file in the project root.

```text
.env
```

Add:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

The application reads the environment variable using:

```typescript
import.meta.env.VITE_API_BASE_URL
```

If the variable is not configured, the application defaults to:

```text
http://127.0.0.1:8000
```

### Production Example

```env
VITE_API_BASE_URL=https://ctms-api.example.com
```

Do not include the endpoint path in `VITE_API_BASE_URL`.

Correct:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Incorrect:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1/ctms/copilot
```

The endpoint path is already defined in `ctmsApi.ts`.

---

## 13. Running the Application

### Start the Backend API

Ensure the FastAPI CTMS backend is running.

Example:

```bash
uvicorn main:app --reload
```

The API should be available at:

```text
http://127.0.0.1:8000
```

CTMS Copilot endpoint:

```text
POST http://127.0.0.1:8000/api/v1/ctms/copilot
```

### Start the React Application

Run:

```bash
npm run dev
```

Vite typically starts the application at:

```text
http://localhost:5173
```

Open the application in a browser.

---

## 14. Component Overview

### `App.tsx`

The root React component.

```typescript
import { CopilotPage } from "./pages/CopilotPage";

export default function App() {
  return <CopilotPage />;
}
```

The application currently contains a single CTMS Copilot page.

---

### `CopilotPage.tsx`

The main page component.

Responsibilities:

* Initialize the CTMS Copilot hook
* Render the page header
* Render `CopilotForm`
* Display API errors
* Render `ResponseView`
* Display an empty state

Application state is obtained from:

```typescript
const {
  data,
  loading,
  error,
  ask
} = useCTMSCopilot();
```

---

### `CopilotForm.tsx`

Responsible for collecting CTMS Copilot request information.

The form supports:

* Module selection
* User role
* Session ID
* User ID
* Trial ID
* Protocol ID
* Example question selection
* Custom question input
* SQL Agent control
* RAG control

The component maintains local request state using:

```typescript
useState(defaults)
```

The generic setter function provides type-safe state updates:

```typescript
const set = <K extends keyof CTMSRequest>(
  key: K,
  value: CTMSRequest[K]
) =>
  setForm((previous) => ({
    ...previous,
    [key]: value
  }));
```

### Module Change Handling

Changing the CTMS module automatically loads the first predefined question.

```typescript
const moduleChange = (module: CTMSModule) =>
  setForm((previous) => ({
    ...previous,
    module,
    question: QUESTIONS[module][0]
  }));
```

---

### `ResponseView.tsx`

Responsible for rendering the CTMS Copilot response.

The component displays:

* Response status
* Agent name
* CTMS module
* Copilot answer
* SQL execution metrics
* RAG execution metrics
* Agent execution metrics
* SQL query
* SQL result data
* RAG sources
* Execution metadata

Conditional rendering prevents empty sections from being displayed.

Example:

```typescript
{data.sql_execution.query && (
  <Section title="SQL Query">
    <pre>{data.sql_execution.query}</pre>
  </Section>
)}
```

SQL data is displayed only when records exist.

```typescript
{data.sql_execution.data.length > 0 && (
  <Section title="SQL Data">
    <pre>
      {JSON.stringify(
        data.sql_execution.data,
        null,
        2
      )}
    </pre>
  </Section>
)}
```

---

## 15. Custom React Hook

The application uses a custom React hook:

```text
src/hooks/useCTMSCopilot.ts
```

The hook manages:

* API response state
* Loading state
* Error state
* CTMS API execution

State variables:

```typescript
const [data, setData] =
  useState<CTMSResponse | null>(null);

const [loading, setLoading] =
  useState(false);

const [error, setError] =
  useState("");
```

### API Execution Flow

```text
ask(payload)
    |
    v
Set loading = true
    |
    v
Clear previous error
    |
    v
Call askCTMSCopilot()
    |
    +----------------+
    |                |
 SUCCESS           ERROR
    |                |
    v                v
setData()        setError()
    |                |
    +--------+-------+
             |
             v
      Set loading = false
```

---

## 16. Error Handling

Axios errors are detected using:

```typescript
axios.isAxiosError(error)
```

The application attempts to display the FastAPI error detail.

```typescript
error.response?.data?.detail
```

If the backend does not provide an error detail, the Axios error message is displayed.

For unexpected JavaScript errors:

```text
Unexpected error
```

Example FastAPI error response:

```json
{
  "detail": "Trial TRL-1001 was not found"
}
```

The UI displays the error inside a dedicated error panel.

---

## 17. UI and Responsive Design

The application uses custom CSS.

File:

```text
src/styles/index.css
```

### Desktop Layout

The primary application layout uses CSS Grid.

```css
.layout {
  display: grid;
  grid-template-columns:
    minmax(360px, 520px)
    1fr;
}
```

The left panel contains the CTMS request form.

The right panel contains the Copilot response.

### Metric Cards

Execution metrics are displayed in three columns.

```text
SQL          RAG          Agent
```

Each card displays:

* Execution status
* Execution-specific metric

### Responsive Layout

For screens below `900px`:

```css
@media(max-width: 900px)
```

The layout changes to a single column.

```css
.layout {
  grid-template-columns: 1fr;
}
```

Form fields also change from two columns to one column.

Execution metrics are stacked vertically.

---

## 18. Development Guidelines

### TypeScript

Define all API contracts inside:

```text
src/types
```

Avoid using `any`.

Prefer:

```typescript
unknown
```

for backend structures that are not yet fully modeled.

### API Services

All REST API calls should be implemented inside:

```text
src/api
```

React components should not directly call Axios.

Recommended:

```text
Component
   |
   v
Custom Hook
   |
   v
API Service
   |
   v
HTTP Client
```

### Components

Reusable UI components should be stored inside:

```text
src/components
```

### Hooks

Application and API state management should be implemented using custom hooks.

```text
src/hooks
```

### Constants

Static CTMS configuration should be stored inside:

```text
src/constants
```

Examples:

* CTMS modules
* Example questions
* UI configuration

---

## 19. Production Build

Create a production build:

```bash
npm run build
```

The optimized application is generated inside:

```text
dist/
```

Preview the production build:

```bash
npm run preview
```

The `dist` directory can be deployed using:

* Nginx
* Apache
* Docker
* Kubernetes
* Azure Static Web Apps
* Azure App Service
* AWS S3 and CloudFront
* Google Cloud Storage

---

## 20. Future Enhancements

Recommended enterprise enhancements include:

### Conversational Chat Interface

Maintain CTMS conversation history using:

```typescript
chat_history
```

Display conversations as:

```text
User
  |
  v
Copilot
  |
  v
User
  |
  v
Copilot
```

### Dynamic Request Forms

Display module-specific context fields.

Example:

```text
Trial Planning
    Trial ID
    Protocol ID

Budget Management
    Trial ID
    Budget ID

Monitoring
    Trial ID
    Monitoring Visit ID

Site Management
    Site ID

Patient Recruitment
    Trial ID
    Site ID
```

### Recommendation Cards

Render:

```typescript
recommendations
```

as interactive recommendation cards.

### Follow-Up Questions

Render:

```typescript
follow_up_questions
```

as clickable suggested questions.

Clicking a question could automatically submit a new Copilot request.

### Dynamic Charts

Render the backend:

```typescript
charts
```

using chart libraries such as:

* Recharts
* Apache ECharts
* Plotly.js

### Dynamic Tables

Render:

```typescript
tables
```

using enterprise table libraries such as:

* TanStack Table
* AG Grid

### SQL Result Table

Replace raw JSON SQL output with an interactive table supporting:

* Sorting
* Filtering
* Pagination
* CSV export

### RAG Source Cards

Display retrieved sources with:

* Document name
* Document type
* Page number
* Similarity score
* Retrieved content

### Authentication

Integrate enterprise authentication using:

* Microsoft Entra ID
* OAuth 2.0
* OpenID Connect
* JWT

### Role-Based Access Control

Support CTMS roles such as:

* Clinical Research Associate
* Clinical Trial Manager
* Project Manager
* Data Manager
* Medical Monitor
* Investigator
* Site Coordinator
* Finance Manager
* System Administrator

### Observability

Integrate application monitoring using:

* OpenTelemetry
* Application Insights
* LangSmith
* MLflow

---

## CTMS Copilot Architecture Summary

```text
React TypeScript UI
        |
        v
Copilot Request Form
        |
        v
useCTMSCopilot Hook
        |
        v
CTMS API Service
        |
        v
Axios HTTP Client
        |
        v
FastAPI CTMS Copilot
        |
        v
Supervisor / Module Agent
        |
        +-----------------------+
        |                       |
        v                       v
    SQL Agent                RAG Engine
        |                       |
        v                       v
   CTMS Database         Clinical Documents
        |                       |
        +-----------+-----------+
                    |
                    v
              LLM / Copilot
                    |
                    v
            Structured Response
                    |
                    v
              ResponseView
```

---

## Conclusion

The **Enterprise CTMS Copilot React TypeScript UI** provides a modular and extensible frontend architecture for AI-assisted Clinical Trial Management System operations.

The current implementation provides strong separation between:

* UI components
* API services
* HTTP configuration
* React state management
* CTMS configuration
* TypeScript API contracts

The application is designed to integrate specifically with:

```text
POST /api/v1/ctms/copilot
```

Its modular architecture provides a strong foundation for extending the CTMS Copilot into a full enterprise conversational platform supporting SQL Agents, Retrieval-Augmented Generation, specialized CTMS agents, recommendations, clinical trial analytics, and intelligent decision support.

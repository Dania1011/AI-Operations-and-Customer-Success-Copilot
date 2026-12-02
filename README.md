:::writing{variant="document" id="62841"}

\# AI Operations \& Customer Success Copilot



An AI-powered operations and customer success application designed to help teams investigate support tickets, retrieve relevant knowledge, understand operational performance, and prepare customer responses with human review.



\## Project Overview



The AI Operations \& Customer Success Copilot combines operational analytics, knowledge retrieval, and AI-assisted response generation in a single Streamlit application.



It is designed around a practical customer success workflow: understand a customer issue, investigate relevant information, retrieve supporting knowledge, generate a suggested response, and submit that response for human review.



\## Key Features



\### 1. Operations Overview

\- Monitor ticket volume and operational KPIs.

\- Track SLA performance and backlog.

\- Visualize ticket trends and operational metrics.

\- Explore ticket and customer information through dashboards.



\### 2. AI-Powered Ticket Investigation

\- Investigate customer support tickets.

\- Retrieve relevant customer and ticket context.

\- Search the internal knowledge base using TF-IDF and cosine similarity.

\- Display supporting knowledge sources and relevance scores.

\- Generate AI-assisted operational insights and response drafts.



\### 3. Customer Response Generation

\- Generate contextual customer response drafts using Google Gemini.

\- Use retrieved knowledge and ticket information to support response generation.

\- Provide internal risk notes and investigation context.



\### 4. Human-in-the-Loop Approval

\- Review AI-generated response drafts.

\- Edit suggested responses before approval.

\- Approve or reject responses.

\- Add reviewer notes.

\- Maintain approval history using SQLite.



\*\*Important:\*\* Approval decisions are recorded in the application's database. The current implementation does not send emails or automatically submit responses to an external ticketing platform.



\## Technology Stack



| Area | Technologies |

|---|---|

| Programming Language | Python |

| Frontend | Streamlit |

| Generative AI | Google Gemini API |

| Knowledge Retrieval | TF-IDF, Cosine Similarity |

| Data Processing | Pandas, NumPy |

| Database | SQLite |

| Visualization | Plotly |

| Configuration | Python-dotenv |

| Testing | Pytest |



\## Architecture



The application is organized into modular components:



\- \*\*Streamlit Frontend:\*\* Provides the operations dashboard, AI Copilot, and approval interface.

\- \*\*Agents:\*\* Handle knowledge retrieval, ticket investigation, response generation, and supervisory workflow coordination.

\- \*\*Services:\*\* Manage Gemini integration, document processing, retrieval, and operational analytics.

\- \*\*Tools:\*\* Provide ticket-related operations.

\- \*\*Database:\*\* Stores approval records and supports database queries.

\- \*\*Knowledge Base:\*\* Contains Markdown documents used for retrieving relevant support information.



The workflow follows this general sequence:



1\. A user selects or investigates a support ticket.

2\. The application retrieves relevant ticket and customer information.

3\. The knowledge retrieval component searches the internal knowledge base.

4\. The AI components generate operational insights and a suggested response.

5\. A human reviewer edits, approves, or rejects the response.

6\. The review decision is recorded in SQLite.



\## Project Structure



```text

AI-OperationsCopilot/

│

├── agents/

│   ├── knowledge\_agent.py

│   ├── operations\_agent.py

│   ├── response\_agent.py

│   └── supervisor\_agent.py

│

├── data/

│   ├── customers.csv

│   ├── tickets.csv

│   ├── generate\_data.py

│   └── validate\_data.py

│

├── database/

│   ├── approval\_queries.py

│   ├── init\_db.py

│   ├── queries.py

│   └── verify\_db.py

│

├── docs/

│   └── Project\_specification.md

│

├── knowledge\_base/

│   └── \[Markdown knowledge documents]

│

├── services/

│   ├── document\_processor.py

│   ├── gemini\_service.py

│   ├── operations\_analytics.py

│   └── retrieval\_service.py

│

├── tests/

│   └── \[Project test modules]

│

├── tools/

│   └── ticket\_tools.py

│

├── app.py

├── requirements.txt

└── .gitignore

```



\## Installation and Setup



\### Prerequisites



\- Python 3.11 or later

\- Git

\- Google Gemini API key



\### 1. Clone the repository



```bash

git clone https://github.com/Dania1011/AI-Operations-and-Customer-Success-Copilot.git

cd AI-Operations-and-Customer-Success-Copilot

```



\### 2. Create and activate a virtual environment



\*\*Windows:\*\*



```cmd

py -m venv venv

venv\\Scripts\\activate

```



\### 3. Install dependencies



```bash

pip install -r requirements.txt

```



\### 4. Configure the Gemini API key



Create a `.env` file in the project root directory:



```env

GEMINI\_API\_KEY=your\_gemini\_api\_key

```



Replace the placeholder with your own API key.



\*\*Security:\*\* Never commit your `.env` file or expose your API key publicly.



\### 5. Initialize the database



On a fresh project setup, initialize the SQLite database:



```bash

python -m database.init\_db

```



Run this once for a fresh database. Do not rerun the initialization against an already populated database.



\### 6. Launch the application



```bash

streamlit run app.py

```



The application will open in your browser.



\## Testing



The project includes test modules covering key application components, including:



\- Gemini API connectivity

\- Knowledge retrieval

\- Document processing

\- Ticket operations

\- Operations agent

\- Response agent

\- Supervisor agent

\- Approval system



Individual tests can be executed using:



```bash

python -m tests.test\_gemini\_connection

```



Replace the module name with the relevant test module to run another test.



\## Sample Data



The application uses a fictional dataset containing sample customer and support-ticket records to demonstrate operational workflows and analytics.



The SLA targets and operational metrics are illustrative and intended for demonstration purposes, not as real organizational performance data.



\## Current Scope and Limitations



\- Uses a locally maintained knowledge base.

\- Uses sample customer and ticket data.

\- Uses SQLite for local approval-record storage.

\- Human approval is supported within the application.

\- No live integration with external ticketing platforms or email systems is currently implemented.

\- Approval records do not trigger automatic customer communication.



\## Project Objective



The objective of this project is to demonstrate how generative AI, knowledge retrieval, operational analytics, and human-in-the-loop review can work together to support customer success and business operations workflows.



\## Author



\*\*Dania Boban\*\*



\- GitHub: \[Dania1011](https://github.com/Dania1011)

\- Project Repository: \[AI Operations \& Customer Success Copilot](https://github.com/Dania1011/AI-Operations-and-Customer-Success-Copilot)



:::


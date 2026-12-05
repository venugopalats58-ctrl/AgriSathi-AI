\# AgriSathi AI

\### Multilingual AI Agricultural Assistant for Farmers



AgriSathi AI is an AI-powered agricultural assistance platform designed to help farmers access practical farming information through a simple, multilingual interface.



\## Key Features



\- AI-powered agricultural question answering using Google Gemini.

\- Support for Kannada, English, Telugu, Tamil and Hindi.

\- Voice-enabled farmer interaction.

\- Crop and pest advisory.

\- Soil management guidance.

\- Weather information.

\- Agricultural market price information.

\- Government scheme guidance.

\- Farmer registration and login.

\- Farm details and land-photo verification.

\- Admin verification system.

\- AI safety evaluation.

\- LLMOps monitoring, logging, token tracking and tracing.

\- Intelligent agricultural task routing.



\## Technology Stack



\*\*Frontend\*\*

\- Python

\- Streamlit



\*\*Backend\*\*

\- Python

\- FastAPI

\- SQLAlchemy

\- SQLite



\*\*AI\*\*

\- Google Gemini

\- Task understanding and routing

\- Agent response evaluation



\*\*Monitoring and Evaluation\*\*

\- LLMOps logging

\- Token usage tracking

\- Performance metrics

\- AI safety checks

\- Request tracing



\## Supported Languages



1\. Kannada

2\. English

3\. Telugu

4\. Tamil

5\. Hindi



\## Project Structure



```text

agrisathi-ai/

├── backend/

│   ├── agriculture/

│   ├── ai\_engine/

│   ├── authentication/

│   ├── database/

│   ├── evaluation/

│   ├── knowledge\_base/

│   ├── llmops/

│   ├── multilingual/

│   └── verification/

├── frontend/

├── logs/

├── uploads/

├── tests/

├── .env

├── .gitignore

└── README.md

```



\## Installation



Clone or download the project and enter its directory.



Create and activate a virtual environment:



```bash

python -m venv .venv

```



Windows PowerShell:



```powershell

.\\.venv\\Scripts\\Activate.ps1

```



Install project dependencies:



```bash

pip install -r requirements.txt

```



Configure the required environment variables in `.env`. Never publish API keys or secret keys.



\## Run the Backend



```bash

python -m uvicorn backend.main:app --reload --env-file .env

```



Backend:



http://127.0.0.1:8000



API documentation:



http://127.0.0.1:8000/docs



\## Run the Frontend



Open another terminal:



```bash

python -m streamlit run frontend/app.py

```



Frontend:



http://localhost:8501



\## Run Tests



```bash

python -m pytest backend -v

```



Latest verified result: \*\*31 tests passed\*\*.



\## AI Safety



AgriSathi AI includes automated checks to identify potentially unsafe agricultural responses. Unverified or flagged responses can be withheld and referred for human review.



The system is designed to provide agricultural guidance, not replace professional advice from qualified agricultural officers.



\## Project Objective



To make useful agricultural information more accessible to farmers through multilingual AI assistance, voice interaction, agricultural services and responsible AI evaluation.



\## Future Scope



\- Improve agricultural knowledge retrieval.

\- Expand crop-specific advisory services.

\- Improve agent evaluation using real farmer scenarios.

\- Add deployment and production monitoring.



\---

\*\*Project:\*\* AgriSathi AI  

\*\*Version:\*\* 1.0.0  

\*\*Category:\*\* Artificial Intelligence and Machine Learning




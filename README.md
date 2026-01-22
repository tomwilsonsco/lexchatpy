# LexChatPy

A python implementation of [lexchat](https://github.com/delphium226/lexchat) for running tests and evaluations. Python-based agentic chatbot for UK legal research, powered by the [i.ai LEX API](https://lex.lab.i.ai.gov.uk/) and [Ollama](https://ollama.com/). 

## Setup

### Option 1: Docker Dev Container (Recommended)

This project includes a `.devcontainer` configuration for easy setup:

1. **Open in VS Code**
   - Install the "Dev Containers" extension
   - Open the project folder
   - Click "Reopen in Container" when prompted (or use Command Palette: "Dev Containers: Reopen in Container")

2. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` with your Ollama Cloud credentials (see below)

### Option 2: Local Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd lexchatpy
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   
   Copy the example environment file:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` based on your setup:
      
   **Ollama Cloud (only at the moment):**
   ```env
   OLLAMA_HOST=https://ollama.com
   OLLAMA_API_KEY=your-api-key-here
   LEX_API_URL=https://lex-api.victoriousdesert-f8e685e0.uksouth.azurecontainerapps.io/
   ```
## Testing and tracing chat interactions

The LLM, LEX API, and agentic interactions have been set up for tracing using [MLflow](https://mlflow.org/).

### Running Tests

The `process.py` script runs systematic tests on LLMs with pre-defined queries:

```bash
# Run with default model (gpt-oss:120b-cloud)
python process.py

# Run with a specific model
python process.py --model deepseek-v3.1:671b-cloud

# Run with all available models
python process.py --model all
```

To see all available models:
```bash
python process.py -h
```

Edit `TEST_QUERIES` in `process.py` to change the user queries.

### Viewing Traces in MLflow
All interactions are logged to MLflow. Traces are stored in `data/mlflow.db`.

To open the MLflow UI to explore the traces:

```bash
mlflow ui --backend-store-uri sqlite:///data/mlflow.db
```
Once the UI opens, find the traces under:

Experiments > Legal_Chatbot_Dev

### Exporting Traces

 To export traces (for further analysis, or separate LLM review):

```bash
python scripts/export_trace.py
```

## Running the App

Start the Streamlit application:

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## Usage

1. Select your preferred model from the sidebar
2. Type your UK legal research question in the chat input
3. The manager agent will delegate research tasks to the worker agent
4. View research results with source citations
5. Use the "Clear Chat" button to start a new conversation

## Architecture

- **Manager Agent**: Handles user interaction and decides when to delegate research
- **Worker Agent**: Executes research using LEX API tools (legislation search, case law lookup)
- **LEX API Tools**: Provides access to UK legal databases

## Directory Structure

```
lexchatpy/
├── src/                          # Main source code
│   ├── __init__.py
│   ├── agents/                   # Agent modules
│   │   ├── __init__.py
│   │   ├── client.py            # Ollama client setup
│   │   └── worker.py            # Worker agent logic
│   ├── tools/                   # Tool definitions and execution
│   │   ├── __init__.py
│   │   ├── definitions.py       # Tool schemas (MANAGER_TOOLS, WORKER_TOOLS)
│   │   └── executor.py          # Tool execution (execute_lex_tool)
│   ├── config/                  # Configuration
│   │   ├── __init__.py
│   │   └── settings.py          # All settings including MLFLOW_TRACKING_URI
│   ├── ui/                      # User interface
│   │   ├── __init__.py
│   │   └── streamlit_app.py    # Streamlit web UI
│   └── utils/                   # Utility functions
│       └── __init__.py
├── scripts/                     # Utility scripts
│   └── export_trace.py         # Export MLflow traces to JSON
├── tests/                       # Test modules
│   └── __init__.py
├── data/                        # Data files (gitignored)
│   ├── .gitkeep
│   ├── mlflow.db               # SQLite database for MLflow
│   └── trace_dump.json         # Exported trace data
├── app.py                       # Main entry point for Streamlit UI
├── process.py                   # Development/testing script
├── requirements.txt
├── README.md
└── .gitignore
```

## Credits

Inspired by [delphium226/lexchat](https://github.com/delphium226/lexchat)

## License

See [LICENSE](LICENSE) file for details.
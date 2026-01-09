# LexChatPy

A test python implementation of [lexchat](https://github.com/delphium226/lexchat). Python-based agentic chatbot for UK legal research, powered by the [i.ai LEX API](https://lex.lab.i.ai.gov.uk/) and [Ollama](https://ollama.com/). 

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

## Credits

Inspired by [delphium226/lexchat](https://github.com/delphium226/lexchat)

## License

See [LICENSE](LICENSE) file for details.
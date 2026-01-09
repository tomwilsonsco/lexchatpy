# LexChatPy

A Python-based agentic chatbot for UK legal research, powered by the i.ai LEX API and Ollama. This project is a python test implementation of [lexchat](https://github.com/delphium226/lexchat).

## Features

- **Agentic Architecture**: Uses a manager-worker pattern where a manager agent delegates research tasks to a specialized worker agent
- **UK Legal Research**: Access to UK legislation and case law via the LEX API
- **Flexible LLM Support**: Works with both local Ollama models and Ollama Cloud
- **Interactive UI**: Built with Streamlit for an intuitive chat interface
- **Tool-Augmented**: Worker agent uses specialized tools to query legislation and case law

## Prerequisites

- Python 3.8+
- [Ollama](https://ollama.ai) installed locally, OR an Ollama Cloud account
- Internet connection for LEX API access

## Setup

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
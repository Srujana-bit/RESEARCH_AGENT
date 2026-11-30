# Research Assistant Agent

An AI agent that answers research questions by searching the web, reading pages, and citing its sources.
Built with Python, the Gemini API (function calling), DuckDuckGo search, BeautifulSoup, and Streamlit.

![Screenshot](screenshot.png)

## What it does
Ask a question and the agent decides on its own whether to search the web, read a page, or answer.
It shows each tool step live and ends with a list of sources. It remembers the conversation, so follow-up questions work.

## How it works
1. The user asks a question.
2. The LLM decides which tool to call: `web_search` or `read_page`.
3. My code runs the tool and sends the result back to the LLM (think -> act -> observe).
4. This repeats until the LLM answers, or the step limit (6) is reached.
5. On the last step, tool calling is disabled so the model must give an answer.

## Reliability features
- **Step limit** stops infinite tool loops.
- **Forced final answer** on the last step. I added this after the agent kept searching without ever answering.
- **Retries with exponential backoff** for 503 (busy) and 429 (rate limit) errors.
- **Tool error handling:** failed searches and unreadable pages return a message the model can react to, so the agent says it could not find an answer instead of inventing sources.
- **Clean memory:** a failed turn is removed from the history so it cannot corrupt later answers.

## Project structure
```
agent.py          # agent loop, memory, retries
tools.py          # web_search and read_page
app.py            # Streamlit chat interface
test_agent.py     # runs test questions and saves results.csv
results.csv       # test results
requirements.txt
```

## Setup
```bash
python -m venv venv
venv\Scripts\activate          # Windows (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
```
Create a `.env` file in the project folder (never commit it):
```
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```
Get a free API key at aistudio.google.com. Then run:
```bash
streamlit run app.py        # chat interface
python agent.py             # terminal version
python test_agent.py 0 5    # run test questions 1-5 (results saved to results.csv)
```

## Testing
I ran 20 research questions on technology, science, and current events (see `results.csv`) and
opened a cited source for each answer to check its main claims.

| Metric | Result |
|---|---|
| Questions tested | 20 |
| Answered with cited sources | 20 / 20 |
| Checked correct against their sources | 20 / 20 |
| Failed (model error or step limit) | 0 / 20 |
| Average tool steps per question | 2.95 |
| Average time per question | 12.9 seconds |

## Limitations
- Answers depend on DuckDuckGo search quality, and DuckDuckGo can rate-limit repeated searches.
- Some websites block scraping, so a page may not load.
- The free Gemini API tier has daily request limits.
- My test questions were mostly well-documented topics, so results may be weaker on obscure or fast-changing ones.
- The agent can still miss details or misread a source, so check the cited links.

## Future work
- Multi-agent version (planner + researcher)
- RAG over uploaded PDFs
- Source ranking and a fact-checking step
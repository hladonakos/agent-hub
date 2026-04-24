# ⚡ Agent Hub

A minimal local dashboard to manage and run all your AI agents in one place.

Built with Streamlit. No database, no cloud, no monthly bill.

![Agent Hub screenshot](screenshot.png)

---

## The problem

You build one local RAG script. Then another. Then another.

Suddenly you have five Python scripts in different folders, each with a different command, and you have no idea which one last ran or what state any of them are in.

Agent Hub fixes that.

---

## What it does

- **See all your agents** in one place — name, description, status, last run time
- **Run any agent** with one button — no terminal, no hunting for the right command
- **Live log output** — see what's happening as it runs
- **Clean minimal UI** — light theme, JetBrains Mono, no visual noise

---

## Install

```bash
pip install streamlit
```

---

## Run

```bash
streamlit run app.py
```

Opens at `http://localhost:8501`

---

## Add your own agents

Edit the `AGENTS` dict at the top of `app.py`:

```python
AGENTS = {
    "my_agent": {
        "name": "My Agent",
        "description": "Describe what this agent does.",
        "icon": "🤖",
        "script": "/path/to/your/script.py",   # ← your script here
        "sources": ["tag 1", "tag 2"],          # ← optional labels
    },
}
```

That's it. Each entry needs a `name`, `description`, and `script` path. The `icon` and `sources` are optional.

---

## Built with

- [Streamlit](https://streamlit.io)
- Python stdlib only (`subprocess`, `threading`, `queue`)

---

## Author

Built by [@AkosHladon](https://twitter.com/AkosHladon) — building in public.

Part of a larger local AI stack: ChromaDB · n8n · Claude API · Obsidian.

Read the full story: [I Had Too Many AI Agents. So I Built a Hub to Manage Them All.](#)

#!/usr/bin/env python3
"""
Agent Hub – Starter Template
Add your own agents to the AGENTS dict and you're good to go.
"""

import streamlit as st
import subprocess
import threading
import queue
import os
from datetime import datetime

# ─────────────────────────────────────────────
# YOUR AGENTS — add as many as you want
# ─────────────────────────────────────────────

AGENTS = {
    "my_agent": {
        "name": "My Agent",
        "description": "Describe what this agent does.",
        "icon": "🤖",
        "script": "/path/to/your/script.py",   # ← change this
        "sources": ["source 1", "source 2"],    # ← optional tags shown on the card
    },
    # Add more agents here:
    # "another_agent": {
    #     "name": "Another Agent",
    #     "description": "...",
    #     "icon": "🔍",
    #     "script": "/path/to/script.py",
    #     "sources": [],
    # },
}

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Agent Hub",
    page_icon="⚡",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ─────────────────────────────────────────────
# CSS
# ─────────────────────────────────────────────

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'JetBrains Mono', monospace !important;
    background-color: #fafaf8 !important;
    color: #1a1a18 !important;
}

.stApp { background-color: #fafaf8 !important; }
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }

.block-container {
    max-width: 860px !important;
    padding: 2rem 1.5rem 4rem !important;
}

.hub-title {
    font-size: 17px;
    font-weight: 600;
    color: #1a1a18;
    letter-spacing: -0.01em;
    padding-bottom: 1rem;
    border-bottom: 1px solid #e8e6e0;
    margin-bottom: 0.25rem;
}

.hub-sub {
    font-size: 11px;
    color: #aaa89a;
    letter-spacing: 0.06em;
    margin-bottom: 1.75rem;
}

.stat-box {
    background: #ffffff;
    border: 1px solid #e8e6e0;
    border-radius: 8px;
    padding: 1rem;
}

.stat-number {
    font-size: 24px;
    font-weight: 600;
    color: #1a1a18;
    line-height: 1;
}

.stat-label {
    font-size: 10px;
    color: #aaa89a;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin-top: 6px;
}

.section-label {
    font-size: 10px;
    color: #bbb9ac;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    margin-bottom: 1rem;
    margin-top: 0.25rem;
}

.agent-card {
    background: #ffffff;
    border: 1px solid #e8e6e0;
    border-radius: 10px;
    padding: 1.25rem 1.5rem;
    margin-bottom: 10px;
    transition: border-color 0.15s;
}

.agent-card:hover { border-color: #ccc9be; }

.agent-title {
    font-size: 14px;
    font-weight: 600;
    color: #1a1a18;
    margin-bottom: 4px;
}

.agent-desc {
    font-size: 11px;
    color: #888780;
    line-height: 1.55;
    margin-bottom: 10px;
}

.source-tag {
    display: inline-block;
    background: #f4f3ef;
    border: 1px solid #e8e6e0;
    border-radius: 4px;
    padding: 3px 8px;
    font-size: 10px;
    color: #777570;
    margin: 2px;
}

.badge {
    display: inline-block;
    font-size: 10px;
    padding: 3px 8px;
    border-radius: 4px;
    letter-spacing: 0.04em;
}
.badge-ready   { background: #eaf4ee; color: #2d7a4f; border: 1px solid #c6e8d0; }
.badge-idle    { background: #f4f3ef; color: #aaa89a; border: 1px solid #e0ddd6; }
.badge-running { background: #fef6e4; color: #b07a10; border: 1px solid #f0d98a; }

.log-box {
    background: #f4f3ef;
    border: 1px solid #e8e6e0;
    border-radius: 8px;
    padding: 1rem;
    font-size: 11px;
    color: #2d7a4f;
    max-height: 260px;
    overflow-y: auto;
    white-space: pre-wrap;
    margin-top: 10px;
}

.stButton > button {
    background: #ffffff !important;
    border: 1px solid #d0cdc4 !important;
    color: #1a1a18 !important;
    border-radius: 6px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 11px !important;
    padding: 6px 14px !important;
    letter-spacing: 0.04em !important;
}

.stButton > button:hover {
    background: #f4f3ef !important;
    border-color: #ccc9be !important;
}

.running-indicator {
    display: inline-block;
    width: 7px; height: 7px;
    border-radius: 50%;
    background: #2d7a4f;
    animation: pulse 1s infinite;
    margin-right: 6px;
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.3; }
}

hr { border-color: #e8e6e0 !important; }

::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-track { background: #fafaf8; }
::-webkit-scrollbar-thumb { background: #d0cdc4; border-radius: 2px; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────

if "running"  not in st.session_state: st.session_state.running  = {}
if "logs"     not in st.session_state: st.session_state.logs     = {}
if "last_run" not in st.session_state: st.session_state.last_run = {}

# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def run_agent_subprocess(agent_key, script_path, log_queue):
    try:
        process = subprocess.Popen(
            ["python3", script_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            env=os.environ.copy(),
            bufsize=1
        )
        for line in process.stdout:
            log_queue.put(line.rstrip())
        process.wait()
        log_queue.put(f"✅ Done! (exit code: {process.returncode})")
    except Exception as e:
        log_queue.put(f"❌ Error: {e}")
    finally:
        log_queue.put("__DONE__")

# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────

st.markdown('<div class="hub-title">⚡ Agent Hub</div>', unsafe_allow_html=True)
st.markdown('<div class="hub-sub">local agent control panel // add your own agents in the AGENTS dict</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────
# STATS
# ─────────────────────────────────────────────

total_agents = len(AGENTS)
running_count = sum(1 for v in st.session_state.running.values() if v)
last_run_any = max(st.session_state.last_run.values(), default="—")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div class="stat-box">
        <div class="stat-number">{total_agents}</div>
        <div class="stat-label">Total agents</div>
    </div>""", unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="stat-box">
        <div class="stat-number">{running_count}</div>
        <div class="stat-label">Running now</div>
    </div>""", unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="stat-box">
        <div class="stat-number" style="font-size:14px;padding-top:4px">{last_run_any}</div>
        <div class="stat-label">Last run</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# AGENTS
# ─────────────────────────────────────────────

st.markdown('<div class="section-label">// agents</div>', unsafe_allow_html=True)

for agent_key, agent in AGENTS.items():
    is_running = st.session_state.running.get(agent_key, False)

    status_badge = (
        '<span class="badge badge-running">running</span>' if is_running
        else '<span class="badge badge-ready">ready</span>'
    )
    tags_html = ''.join(f'<span class="source-tag">{s}</span>' for s in agent.get('sources', []))

    st.markdown(f"""
    <div class="agent-card">
        <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:12px;margin-bottom:8px">
            <div>
                <div class="agent-title">{agent.get('icon','🤖')} {agent['name']}</div>
                <div class="agent-desc">{agent['description']}</div>
            </div>
            {status_badge}
        </div>
        <div>{tags_html}</div>
    </div>
    """, unsafe_allow_html=True)

    col_btn, col_meta = st.columns([1, 4])

    with col_btn:
        if is_running:
            st.markdown('<span class="running-indicator"></span>', unsafe_allow_html=True)
            if st.button("Stop", key=f"stop_{agent_key}"):
                st.session_state.running[agent_key] = False
                st.rerun()
        else:
            if st.button("▶ Run", key=f"run_{agent_key}"):
                script = agent["script"]
                if not os.path.exists(script):
                    st.error(f"Script not found: {script}")
                else:
                    log_q = queue.Queue()
                    st.session_state.logs[agent_key] = []
                    st.session_state.running[agent_key] = True
                    st.session_state.last_run[agent_key] = datetime.now().strftime("%H:%M:%S")
                    t = threading.Thread(
                        target=run_agent_subprocess,
                        args=(agent_key, script, log_q),
                        daemon=True
                    )
                    t.start()
                    st.session_state[f"queue_{agent_key}"] = log_q
                    st.rerun()

    with col_meta:
        last = st.session_state.last_run.get(agent_key, "—")
        st.markdown(
            f'<span style="font-size:10px;color:#aaa89a;letter-spacing:0.04em">last run — {last}</span>',
            unsafe_allow_html=True
        )

    # Log output
    if agent_key in st.session_state.logs:
        log_q = st.session_state.get(f"queue_{agent_key}")
        if log_q:
            done = False
            while not log_q.empty():
                line = log_q.get_nowait()
                if line == "__DONE__":
                    st.session_state.running[agent_key] = False
                    done = True
                else:
                    st.session_state.logs[agent_key].append(line)
            if done:
                st.rerun()

        logs = st.session_state.logs[agent_key]
        if logs:
            st.markdown(
                f'<div class="log-box">{"<br>".join(logs[-50:])}</div>',
                unsafe_allow_html=True
            )

        if st.session_state.running.get(agent_key):
            import time
            time.sleep(1)
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

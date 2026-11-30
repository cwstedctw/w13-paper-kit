"""paper-kit：把這個資料夾的工具做成一個 MCP 伺服器（stdio），讓 agent 直接呼叫。

MCP（Model Context Protocol，模型上下文協定）＝工具登記在 agent 的工具清單裡，AI 直接呼叫、拿到整理好的結果。
這支接的是同一批程式：每個工具都去執行跟命令列一樣的指令，回傳一樣的文字。

工具：doctor、search_papers、show_paper、add_paper、check_refs、make_data、build_paper
啟動（agent 會自己啟動，不用手動跑）：
    資料夾裡的 .mcp.json（Claude Code）：uv run tools/paper_mcp.py
    寫進全域設定時一律用完整路徑：uv --directory "<這個資料夾的完整路徑>" run tools/paper_mcp.py
規矩：stdout 只放協定訊息（一行一則 JSON，UTF-8）；其他說明一律走 stderr。工具失敗用 isError 回。
只用 Python 內建模組，自己處理 JSON-RPC，不用裝任何套件。
"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = "0.2.0"
DEFAULT_PROTOCOL = "2025-06-18"

TOOLS = [
    {"name": "doctor", "description": "檢查這台電腦寫論文的工具齊不齊（uv、Python、gnuplot、xelatex、bibtex、Crossref 連線……）。等於執行 uv run tools/doctor.py。",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "search_papers", "description": "用英文關鍵字在 Crossref 搜期刊文章候選。回傳的是候選，不代表相關；不要自己挑，列給學生選。等於 uv run tools/papers.py search。",
     "inputSchema": {"type": "object", "properties": {"query": {"type": "string", "description": "英文關鍵字，例如 smartphone use sleep college students"},
                                                       "rows": {"type": "integer", "description": "要幾筆（1 到 20，預設 5）"},
                                                       "sort": {"type": "string", "enum": ["relevance", "cited"], "description": "relevance＝最相關（預設）；cited＝最相關的 20 筆照被引用次數由多到少排"}}, "required": ["query"]}},
    {"name": "show_paper", "description": "看一個 DOI 在 Crossref 的題目、作者、年份、期刊、摘要；查不到會說明。等於 uv run tools/papers.py show。",
     "inputSchema": {"type": "object", "properties": {"doi": {"type": "string"}}, "required": ["doi"]}},
    {"name": "add_paper", "description": "把一個 DOI 加進 source/refs.bib（Crossref 查得到、是期刊文章才加），摘要存到 source/abstracts/。學生同意後才可以用。等於 uv run tools/papers.py add。",
     "inputSchema": {"type": "object", "properties": {"doi": {"type": "string"}}, "required": ["doi"]}},
    {"name": "check_refs", "description": "refs.bib 每一篇回 Crossref 核對 DOI、題目、年份。等於 uv run tools/papers.py check。",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "make_data", "description": "做一份練習資料（不是真的調查）到 source/data/practice_data.csv。等於 uv run source/make_data.py --seed …。",
     "inputSchema": {"type": "object", "properties": {"seed": {"type": "integer", "description": "種子，0 到 4294967295"},
                                                       "n": {"type": "integer", "description": "人數，20 到 200，預設 40"}}}},
    {"name": "build_paper", "description": "算數字、畫圖、檢查文獻與數字、排版 PDF、打包 Overleaf。最後一行 BUILD OK 才算成功。等於 uv run build.py。",
     "inputSchema": {"type": "object", "properties": {"no_pdf": {"type": "boolean", "description": "true＝不在這台排版，只做 output/overleaf.zip"}}}},
]


def log(msg):
    print(f"[paper-kit] {msg}", file=sys.stderr, flush=True)


def send(obj):
    sys.stdout.buffer.write((json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8"))
    sys.stdout.buffer.flush()


def run_script(args, timeout):
    """用目前這個 Python 執行資料夾裡的程式，回傳 (印出來的文字, 結束代碼)。輸出收進回傳文字，不會跑到 stdout。"""
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    try:
        r = subprocess.run([sys.executable] + args, cwd=str(ROOT), capture_output=True, text=True,
                           encoding="utf-8", errors="replace", env=env, timeout=timeout, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return f"執行超過 {timeout} 秒還沒結束，先停下來了：{' '.join(args)}", 1
    except OSError as e:
        return f"執行不了 {' '.join(args)}：{e}", 1
    text = (r.stdout or "").rstrip()
    err = "\n".join(ln for ln in (r.stderr or "").splitlines()
                    if ln.strip() and not ln.startswith(("Using CPython", "Creating virtual environment")))
    if err:   # 重試、警告這類說明放在前面，讓「最後一行是總結」照舊成立
        text = err + ("\n" if text else "") + text
    return text, r.returncode


def call_tool(name, a):
    a = a or {}
    if name == "doctor":
        return run_script(["tools/doctor.py"], 60)
    if name == "search_papers":
        q = str(a.get("query", "")).strip()
        rows = str(int(a.get("rows", 5) or 5))
        sort = "cited" if a.get("sort") == "cited" else "relevance"
        return run_script(["tools/papers.py", "search", q, "--rows", rows, "--sort", sort], 120)
    if name == "show_paper":
        return run_script(["tools/papers.py", "show", str(a.get("doi", ""))], 120)
    if name == "add_paper":
        return run_script(["tools/papers.py", "add", str(a.get("doi", ""))], 180)
    if name == "check_refs":
        return run_script(["tools/papers.py", "check"], 300)
    if name == "make_data":
        args = ["source/make_data.py"]
        if a.get("seed") is not None:
            args += ["--seed", str(int(a["seed"]))]
        if a.get("n") is not None:
            args += ["--n", str(int(a["n"]))]
        return run_script(args, 60)
    if name == "build_paper":
        return run_script(["build.py"] + (["--no-pdf"] if a.get("no_pdf") else []), 600)
    return f"沒有這個工具：{name}", 1


def handle(msg):
    """處理一則訊息；要回覆就回傳 dict，通知（沒有 id）回傳 None。"""
    if not isinstance(msg, dict):
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}}
    mid = msg.get("id")
    method = msg.get("method")
    params = msg.get("params") or {}
    if mid is None:   # 通知，例如 notifications/initialized：不用回
        return None
    if method == "initialize":
        pv = params.get("protocolVersion") or DEFAULT_PROTOCOL
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": pv, "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": "paper-kit", "version": VERSION},
            "instructions": "w13-paper-kit 的工具。文獻只能用 search_papers 找、add_paper 加；先讀資料夾裡的 AGENTS.md。"}}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name", "")
        log(f"tools/call {name}")
        try:
            text, rc = call_tool(name, params.get("arguments") or {})
        except (ValueError, TypeError) as e:
            text, rc = f"參數不對：{e}", 1
        return {"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": text}], "isError": rc != 0}}
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main():
    log(f"啟動（{ROOT.name}，Python {sys.version.split()[0]}）")
    for raw in sys.stdin.buffer:
        line = raw.decode("utf-8", errors="replace").strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            send({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}})
            continue
        if isinstance(msg, list):   # 批次
            replies = [r for r in (handle(m) for m in msg) if r is not None]
            if replies:
                send(replies)
            continue
        reply = handle(msg)
        if reply is not None:
            send(reply)
    log("結束")


if __name__ == "__main__":
    main()

# SETUP.md：給 AI agent 的安裝與接線指引（資訊科技與應用 W13 預設資料夾）

這份是寫給 AI agent（Codex、Claude Code、Antigravity……）讀的。學生會說：「請讀 AGENTS.md、SETUP.md、WORKFLOW.md。」先讀完 AGENTS.md 的規則再做這份。

## 要完成什麼

**目標只有一個：在這個資料夾執行 `uv run tools/doctor.py`，最後一行是 `DOCTOR OK`。**

- 必要的工具：uv（管 Python）、Python（uv 會自己準備）、gnuplot（畫圖，要能畫 pngcairo）。
- 選配：xelatex＋bibtex（在這台排出 PDF；沒有也能做完，build 會改做 `output/overleaf.zip`，上傳 Overleaf 編）、連得到 Crossref 與 doi.org（搜文獻；連不上時 `tools/papers.py` 會改用資料夾附的離線候選）、`.mcp.json`、Zotero。
- `DOCTOR NEED uv、gnuplot` 這種最後一行＝還缺必要的工具，照下面一樣一樣補。

## 做事的規則（照 W11 那份安裝指引）

- **先給計畫，學生回「可以」再動手。** 計畫要列出：你判斷的作業系統、會跑的每一條指令、會裝到哪裡、大概占多少空間。學生同意後，計畫裡列過的指令可以一條一條直接跑；計畫沒列到的要先問。
- **只用系統的套件管理工具裝**：Windows 用 winget，Mac 用 Homebrew。不要從其他網站下載安裝檔。
- **一次裝一樣，裝完就驗證**，把驗證指令的輸出原文貼給學生看。「安裝完成」的訊息不代表真的能用。
- **需要密碼、或跳出要按「是」的視窗時，停下來請學生自己處理。** 不要問密碼，也不要請學生把密碼打給你。Windows 的「使用者帳戶控制」視窗你看不到，裝之前先提醒學生注意工作列有沒有閃爍的盾牌圖示。
- **失敗就停。** 每跑完一條指令都看它是不是正常結束（PowerShell 看 `$LASTEXITCODE`，Mac 看 `$?`，0 才是成功）。失敗時把錯誤原文貼出來、說你認為的原因和建議的下一步，等學生回覆。不要自己換下載來源，也不要假裝成功。一開始檢查「有沒有裝過」時查不到，是預期中的結果，接著裝就好。
- **只動這次要裝的東西**：不移除或升級電腦上其他軟體，不改這個資料夾以外的檔（MCP 設定檔例外，見最後一節，而且要先問）。
- **Windows 的指令一律用 PowerShell 跑**，而且：不要用 `curl`（在 Windows PowerShell 5.1 那是別的指令的別名）、不要用 `>` 把輸出存成檔（5.1 會存成 UTF-16，別的程式讀不懂）。要看結果直接看終端機印的字。
- 終端機中文變亂碼或 `?` 不要緊：這個資料夾的程式在印不出的字會用 `?` 代替，檔案裡寫的還是正確的字。看最後一行就好。

## 第 0 步：先跑一次 doctor（看缺什麼）

```
uv run tools/doctor.py
```

如果連 `uv` 都找不到（`uv : 無法辨識…`、`command not found: uv`），先做第 1 步。

## 第 1 步：uv

先檢查：

- Windows：`Get-Command uv` 和 `uv --version`
- Mac：`uv --version`

有版本號（例如 `uv 0.9.13`）就跳到第 2 步。沒有就裝：

Windows（winget；後面兩個參數是同意套件來源與套件的授權條款，請在計畫裡告訴學生）：

```
winget install --id astral-sh.uv -e --accept-source-agreements --accept-package-agreements
```

Mac：

```
brew install uv
```

Mac 沒有 Homebrew（`brew --version` 沒反應）：停下來。裝 Homebrew 要輸入電腦密碼，你不能代做。請學生打開 https://brew.sh 照首頁那一行指令自己裝，裝好再叫你繼續。Windows 沒有 winget：請學生到 Microsoft Store 安裝「應用程式安裝程式」（App Installer）。

驗證：`uv --version` 有版本號。**裝完還是找不到 uv** 很常見（你現在用的終端機是裝之前開的）：請學生把 agent（和終端機）整個關掉重開，再叫你繼續。

第一次執行 `uv run …` 時，uv 會自己下載 Python（要網路、要等一下），會印 `Using CPython 3.13.…`、`Creating virtual environment at: .venv`。這是正常的，Python 裝在這個資料夾的 `.venv/`，不動電腦原本的 Python。

## 第 2 步：gnuplot（畫圖）

先檢查：`gnuplot --version`。有版本號就跳到第 3 步。

Windows：

```
winget install --id gnuplot.gnuplot -e --accept-source-agreements --accept-package-agreements
```

Mac：

```
brew install gnuplot
```

驗證：

- Mac：`gnuplot --version` 有版本號就完成。
- Windows：你現在的終端機通常還找不到剛裝好的程式，而且 gnuplot 的安裝程式不一定會把自己登記到 PATH。請用完整路徑驗證：

```
Test-Path "C:\Program Files\gnuplot\bin\gnuplot.exe"
& "C:\Program Files\gnuplot\bin\gnuplot.exe" --version
```

第一條回 `True`、第二條回版本號就算完成。**不加 PATH 也可以**：`tools/doctor.py` 和 `build.py` 找不到 PATH 上的 gnuplot 時，會再找 `C:\Program Files\gnuplot\bin\gnuplot.exe` 和 winget 的安裝位置。回 `False` 時不要重裝，先用 `winget list --id gnuplot.gnuplot` 確認有沒有裝成功。

接著再跑一次 `uv run tools/doctor.py`，gnuplot 那一列要是「有」而且寫「有 pngcairo」。

## 第 3 步（選配）：TeX（在這台排出 PDF）

**沒有也能做完**：`uv run build.py` 會印 `pdf=none`，並做好 `output/overleaf.zip`，上傳到 Overleaf（Compiler 選 XeLaTeX）就能編出 PDF。所以學生沒說要裝就不要裝，先告訴他這件事。

學生說要裝：

- Windows（MiKTeX，很大，下載要一段時間）：

```
winget install --id MiKTeX.MiKTeX -e --accept-source-agreements --accept-package-agreements
```

  裝好後終端機可能還找不到 `xelatex`，請學生把 agent 關掉重開，再跑 `xelatex --version`。接著跑 `initexmf --set-config-value=[MPM]AutoInstall=1`（編譯時自動補缺少的套件，不然會一直跳視窗問）。第一次 build 會下載套件，可能要好幾分鐘。
- Mac：今天不裝（要輸入電腦密碼，中文套件也要另外補）。請學生用 Overleaf。

## 第 4 步：再跑一次 doctor

```
uv run tools/doctor.py
```

把整張表和最後一行給學生看。最後一行 `DOCTOR OK need=0 optional_missing=<數字>` 就完成了；`optional_missing` 不是 0 沒關係（例如沒裝 TeX、沒開 Zotero）。沒有 TeX 的電腦也會是 `DOCTOR OK`：看最後一行上面那句——「這台可以直接編出 PDF。」或「這台沒有 xelatex：build 會產生 output/overleaf.zip，要上傳 Overleaf 才有 PDF。」，照實告訴學生。

## 用 MCP 接上（選做）

MCP（Model Context Protocol，模型上下文協定）＝把工具登記在 agent 的工具清單裡，AI 直接呼叫。這個資料夾的 MCP 伺服器叫 `paper-kit`（程式 `tools/paper_mcp.py`），工具名：`doctor`、`search_papers`、`show_paper`、`add_paper`、`check_refs`、`make_data`、`build_paper`。命令列和 MCP 接的是同一批程式，結果一樣；**課堂主線走命令列**，MCP 是選做。

**改 agent 的設定檔之前，先告訴學生要改哪個檔、加什麼，他同意才改。** 寫進全域設定（不是這個資料夾裡的檔）時，一律用**完整路徑**：

```
uv --directory "<這個資料夾的完整路徑>" run tools/paper_mcp.py
```

`uv run tools/doctor.py` 倒數幾行會印出這台電腦上可以直接複製的那一行。

以下三種都在 2026-11-30 用一台 Mac 實際接通、並真的叫到 `search_papers`；**Windows 都還沒驗**。

### Claude Code

資料夾裡已經有 `.mcp.json`（`uv run tools/paper_mcp.py`）。在這個資料夾打開 Claude Code，第一次會問要不要啟用這個專案的 MCP 伺服器，請學生選同意。

- 檢查：`claude mcp list`，要看到 `paper-kit: uv run tools/paper_mcp.py`。還沒同意時顯示 `⏸ Pending approval (run `claude` to approve)`，在互動畫面同意後才會連上。
- 不改任何設定、只這一次用（老師示範或 agent 自己測）：`claude -p --mcp-config .mcp.json --strict-mcp-config --allowedTools "mcp__paper-kit__search_papers" "…"`。
- 不用時：`.mcp.json` 只在這個資料夾有效，不會寫進全域設定。（在 Claude Code 裡用 `/mcp` 管理它：未驗）

### Codex（codex-cli）

加進 Codex 的全域設定（`~/.codex/config.toml`，Windows 是 `%USERPROFILE%\.codex\config.toml`）：

```
codex mcp add paper-kit -- uv --directory "<這個資料夾的完整路徑>" run tools/paper_mcp.py
```

- 檢查：`codex mcp get paper-kit`（印出 `transport: stdio`、`command: uv`、`args: --directory … run tools/paper_mcp.py`）。
- 重開 Codex 才會看到新工具。Codex 第一次呼叫 MCP 工具會問要不要允許；用 `codex exec`（不能互動）的時候會回 `MCP tool call requires approval, but approval policy is never`，要加 `-c 'mcp_servers.paper-kit.default_tools_approval_mode="approve"'`。
- 不想寫進設定、只這一次用：`codex exec -c 'mcp_servers.paper-kit.command="uv"' -c 'mcp_servers.paper-kit.args=["--directory","<完整路徑>","run","tools/paper_mcp.py"]' -c 'mcp_servers.paper-kit.default_tools_approval_mode="approve"' "…"`
- 移除：`codex mcp remove paper-kit`。⚠️ `codex mcp add` 會把整份 config.toml 重新排版（意思不變，但順序會變），在意的話先備份一份。

### Antigravity（命令列 `agy`）

加進 Antigravity 的全域設定（`~/.gemini/config/mcp_config.json`；Antigravity 不讀這個資料夾的 `.mcp.json`）：

```
agy mcp add paper-kit uv --directory "<這個資料夾的完整路徑>" run tools/paper_mcp.py
```

- 檢查：`agy mcp list`，要看到 `paper-kit  stdio  enabled  uv --directory … run tools/paper_mcp.py`。
- `agy -p`（不能互動）呼叫 MCP 工具會被擋（`a tool required the "mcp" permission that headless mode cannot prompt for`），要加只在這一次有效的設定：`agy --settings '{"permissions":{"allow":["mcp(*)"]}}' -p "…"`（實測寫 `mcp(paper-kit)` 不夠，`mcp(*)` 才過）。互動模式會直接問學生要不要允許。
- 移除：`agy mcp remove paper-kit`，再 `agy mcp list` 確認回到 `No MCP servers configured.`（或沒有 paper-kit）。
- Antigravity 桌面版：⚠️ 未驗。官方文件說桌面版與 `agy` 共用同一個 `mcp_config.json`，在 MCP Servers 畫面按 Refresh 會讀到；這次只驗了命令列 `agy`。

### Mac：agent 開著沙盒模式時 uv 當掉

agent 用沙盒模式（限制終端機能做的事）跑 `uv run …` 時，uv 可能直接當掉，訊息提到 `system-configuration`。請學生把那個指令改在沙盒外跑，或在 agent 設定裡關掉沙盒模式再跑。（2026-11-30 在一台 Mac 的 Antigravity 命令列遇到，課堂未驗。）

### MCP 工具沒出現的時候

1. 加完設定要把 agent 整個關掉重開。
2. 確認完整路徑對：在終端機跑一次 `uv --directory "<完整路徑>" run tools/doctor.py`，最後一行要是 `DOCTOR OK`。
3. 還是不行：走命令列就好（`uv run tools/papers.py …`），結果一樣。

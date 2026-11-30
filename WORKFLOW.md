# WORKFLOW.md：從裝工具到做出 PDF，一步一步（給任何 AI agent）

> 先讀 `AGENTS.md`（七條規則）和 `SETUP.md`（裝工具），再照這份做。一個沒看過這門課的 agent，只讀這個資料夾也要做得完。
> 每一步都寫：**目的、指令、應該看到的最後一行、失敗怎麼辦、要不要停下來問學生**。指令都在這個資料夾裡執行（Windows 用 PowerShell，Mac 用終端機）。
> 每個指令的最後一行都是總結；把那一行原文給學生看，不要改寫、不要只說「成功了」。

## 第 0 步　拿到資料夾

- 有 git：`git clone https://github.com/cwstedctw/w13-paper-kit.git`，再進到 `w13-paper-kit` 資料夾。
- 沒有 git：在 https://github.com/cwstedctw/w13-paper-kit 按 Code → Download ZIP，解壓縮後的資料夾叫 `w13-paper-kit-main`（內容一樣）。或從課程網下載老師的壓縮檔（解出來叫 `w13-paper-kit`）。
- ⚠️ Mac 終端機的 `unzip` 解 GitHub 的 ZIP 會在中文檔名（`給AI的話.txt`、`練習/`）出錯：改用 Finder 點兩下解壓，或 `ditto -x -k <ZIP 檔> <要解到的資料夾>`。
- 之後所有指令都在這個資料夾裡執行。

## 兩種跑法

- **〈陪學生一步一步做〉（預設）**：每一步做完就停，把最後一行給學生看，問他下一步。標了「停下來問」的地方一定要等學生回答。
- **〈老師示範：一路做到第一版 PDF〉**：只有學生或老師明講「照老師示範做」「Z1」才用。除了「選哪幾篇文獻」要等人選，其他步驟連著做，最後給一張表（每一步的指令、最後一行、產出的檔）。

兩種跑法的規則一樣（AGENTS.md 七條）。

## 陪學生一步一步做

### 第 1 步　報到

- 目的：讓學生知道你讀過規則。
- 做法：回一行「我讀過 AGENTS.md 了，這是 w13-paper-kit。」

### 第 2 步　檢查工具（A0）

- 目的：確認這台電腦有 uv、Python、gnuplot。
- 指令：`uv run tools/doctor.py`
- 應該看到：一張表（一列一樣工具），最後一行 `DOCTOR OK need=0 optional_missing=<數字>`。沒有 TeX 也會是 `DOCTOR OK`：最後一行上面那句會說「這台可以直接編出 PDF。」或「這台沒有 xelatex：build 會產生 output/overleaf.zip，要上傳 Overleaf 才有 PDF。」，照那句跟學生說。
- 失敗：最後一行是 `DOCTOR NEED uv、gnuplot` 這種＝缺必要的工具。照 `SETUP.md` 一樣一樣補。`uv` 本身找不到時這個指令跑不起來，直接照 SETUP.md 第 1 步。
- 停下來問：**要裝任何東西之前**（說要裝什麼、多大，學生同意才裝）。
- 第一次跑 `uv run` 會下載 Python、建 `.venv/`，要等一下，是正常的。

### 第 3 步　先看示範成品（A1）

- 目的：看一篇完整的小論文長什麼樣（示範題目：大學生的睡眠時間與考試成績）。
- 指令：`uv run build.py`
- 應該看到：五段（`== 0/5 檢查工具` 到 `== 5/5 打包給 Overleaf`），最後一行 `BUILD OK pdf=output/main.pdf pages=3 cites=4 refs=4 hand_numbers=0 overleaf=output/overleaf.zip`。
- 這台沒有 xelatex：最後一行是 `BUILD OK pdf=none（把 output/overleaf.zip 上傳 Overleaf 編） …`。要跟學生說「還沒有 PDF，要把 output/overleaf.zip 上傳到 Overleaf（Compiler 選 XeLaTeX）才會有」，不可以把 zip 說成 PDF。
- 失敗：照 `BUILD FAILED:` 後面那句做。

### 第 4 步　開一篇空白的論文（A2）

- 目的：從空的開始做自己的論文。示範論文會收到 `示範/`，之後還看得到。
- 停下來問：**執行前**先告訴學生：目前的 `source/`（和 `output/main.pdf`）會複製到 `示範/`，`source/` 會換成空白骨架。學生說可以才跑。
- 指令（學生有自己的題目）：`uv run tools/new_paper.py --title "題目" --x "第一個變項" --x-unit "單位" --y "第二個變項" --y-unit "單位"`
- 指令（不知道做什麼題目，A2b）：先 `uv run tools/new_paper.py --list-topics`（最後一行 `TOPICS OK n=4`），把四個現成題目列給學生選，再 `uv run tools/new_paper.py --topic <代號>`（代號：`phone-sleep`、`sleep-score`、`social-anxiety`、`exercise-mood`）。它會多印一行建議的英文搜尋關鍵字，第 5 步可以直接用。`--topic` 和 `--title` 只能擇一；代號打錯是 `NEW FAILED: 沒有這個題目代號…`。
- 指令（來不及想題目，用預設題目「每天滑手機的時間與睡眠時數」）：`uv run tools/new_paper.py`（等於 `--topic phone-sleep`）
- 應該看到：最後一行 `NEW OK title=<題目> refs=0`。`source/` 裡有 `main.tex`（各節是「（待寫）」）、`refs.bib`（0 篇）、`abstracts/`（空的）、`data/`（空的）、`topic.json`、三支程式。
- `NEW SKIP: …`：已經開過或 `示範/` 已經在，沒有改任何檔，照它印的說明做（想回到示範：`uv run tools/new_paper.py --restore`）。`NEW FAILED: …`：做到一半出錯，它已經清掉半套、`source/` 沒動，多半是有檔案被別的程式開著。

### 第 5 步　搜文獻（A3）

- 目的：用工具找候選文獻，**不憑記憶**。
- 停下來問：先問學生要搜什麼英文關鍵字（例如 `smartphone use sleep duration college students`）。
- 指令：`uv run tools/papers.py search "英文關鍵字"`（要多一點：加 `--rows 10`；想先看被引用多的：加 `--sort cited`＝最相關的 20 筆照被引用次數由多到少排）
- 應該看到：一筆兩行（題目；第一作者與作者數、年份、期刊、被引用次數、DOI），最後一行 `SEARCH OK n=<筆數> source=crossref sort=relevance`（加了 `--sort cited` 是 `sort=cited`）。
- 把結果原樣列給學生，**不要自己加、不要幫他選**，也不要用別的方法找（上網搜、憑記憶都不行）。
- 搜到的很多不相關，是正常的：請學生換關鍵字，或加 `college students`、`university students` 這類限定詞。搜到的多半是被引用 0 次、沒聽過的期刊：加 `--sort cited` 再搜一次。照被引用排也會混進離題的（例如講血壓、手痛），排完還是要看題目。
- 怎麼挑（跟學生一起看）：①題目真的在講他的題目 ②期刊正常：把期刊名丟進搜尋引擎，找得到期刊自己的網站或出版社的頁面 ③被引用次數不是 0（剛出版的例外）④最後還是要讀摘要（`show`）。拿不準的標成「要小心」，請學生問老師，**不要替學生下結論**。
- `source=offline`：連不上 Crossref 或被限流，改列資料夾附的離線候選（2026-11-30 抓的）；要跟學生講清楚這是離線候選。離線候選只附開放授權（CC）那幾篇的摘要，其他篇 `show` 會寫「離線候選不附這一篇的摘要（出版社保留權利）」，add 會是 `abstract=no`：請學生打開 DOI 讀，或等連得上再 `show` 一次。
- `SEARCH FAILED: …`：連不上也沒有離線候選。等一下再試、換網路（手機熱點），或改用網頁小工具。**被限流、連不上不代表文獻是編的**。

### 第 6 步　看摘要、加文獻、核對（A4）

- 停下來問：請學生說要第幾篇。
- 指令（每一篇先看）：`uv run tools/papers.py show <DOI>`
- 應該看到：題目、作者、年份、期刊、卷期頁、摘要，最後一行 `SHOW OK doi=<DOI> year=<年>`。把題目、DOI、摘要給學生看。
- 停下來問：**學生說可以才加**。
- 指令（一篇一篇加）：`uv run tools/papers.py add <DOI>`
- 應該看到：最後一行 `ADD OK key=<代號> refs=<總篇數> abstract=yes`（或 `abstract=no`：查不到摘要，摘要檔會叫學生自己打開 DOI 讀）。代號＝第一作者姓氏小寫＋年份，例如 `yin2025`。摘要存在 `source/abstracts/<代號>.txt`。
- `ADD SKIP: 已經有了 key=<代號>`：不用再加。`ADD FAILED: …`：照原因處理；不是期刊文章、Crossref 查不到的都不能加。
- 加完核對：`uv run tools/papers.py check` → `CHECK OK refs=<n> ok=<n>`。`CHECK FAILED … bad=<k>: <代號>`：那幾篇跟 Crossref 對不上，給學生看原因。`CHECK SKIPPED: …`：連不上，等一下再跑。
- **不准手寫或手改 `source/refs.bib`**。每次 add 都會提醒：書目是 Crossref 給的，可能缺卷期頁，請學生自己對一次原文頁。

### 第 7 步　看設定、做練習資料、編第一版（A5）

- 目的：做一份練習資料（不是真的調查），編出有表有圖的 PDF。
- 先打開 `source/topic.json`，用白話跟學生說：兩個變項的名字、單位、平均（`x_mean`）、範圍（`x_min`–`x_max`、`y_min`–`y_max`）、關係強度（`y_slope`、`y_noise`）。欄位說明在 AGENTS.md〈換題目〉。
- 停下來問：學生說設定可以、也選好種子（一個整數）才做。要改設定就改 `topic.json`（數字不要加引號）。
- 指令：`uv run source/make_data.py --seed <種子>`
- 應該看到：`做好了：source/data/practice_data.csv（40 筆，種子 <種子>）。這是練習資料，不是真的調查。`
- 指令：`uv run build.py`
- 應該看到：最後一行 `BUILD OK pdf=output/main.pdf pages=2 cites=0 refs=<篇數> hand_numbers=0 …`。各節還是「（待寫）」，所以 `cites=0`，build 會印「還沒有引用任何文獻」，這是正常的（沒有引用時不跑 bibtex，PDF 沒有參考文獻一節）。
- 從 `output/numbers.tex` 讀 r（`\Rval`）、p（`\Pval`）、斜率（`\Slope`）給學生看，**不要自己算**。
- 失敗：`BUILD FAILED: 還沒有資料檔 …`＝還沒跑 make_data。

### 第 8 步　寫結果（A6）

- 只改 `source/main.tex` 的「結果」一節；數字一律用 `numbers.tex` 的代號（例如 `$r = \Rval$`、`$p$~\Pval`）。
- p 大於 0.05 時寫「這份資料看不出兩者有明確的關係」，不可以寫成有相關，也不可以寫成證明沒有關係。
- 斜率是負的（例如滑手機與睡眠）時，寫「平均變動 `\Slope`」這類通順的說法；不可以自己把負號拿掉、改成手打的數字。0 到 100 分、95%、p 的門檻 0.05 這種固定值可以直接寫。
- 改完 `uv run build.py`，把 `BUILD OK` 那一行和 `hand_numbers` 給學生看。`hand_numbers` 不是 0：build 會印出是哪幾個數字，換成代號。
- 停下來問：請學生讀過再進下一節。

### 第 9 步　寫前言（A7）

- 只能 `\cite{}` refs.bib 裡的代號；每篇只寫 `source/abstracts/<代號>.txt` 有的事，摘要檔寫查不到的就寫「（待我讀原文補）」。
- 文獻裡的人數、百分比用中文數字寫（例如約三千位、近七成）：阿拉伯數字 build 會算成手打的結果數字（`hand_numbers` 不會是 0）。
- 改完 `uv run build.py`，把最後一行給學生看。
- 第一次有引用後，build 會跑 bibtex，最後一行的 `cites=` 會變成引用的篇數，PDF 最後多一節「參考文獻」。
- `BUILD FAILED: 論文引用了 refs.bib 裡沒有的文獻：<代號>`：代號打錯或是編的。刪掉，或請學生用 papers.py 找到再 add，**不准在 refs.bib 補一筆**。

### 第 10 步　寫討論與限制（A8）

- 不准把相關寫成因果、不准把練習資料寫成真的調查、不准加新文獻。改完 build，把最後一行給學生看，再列出你覺得他最該自己核對的三句。

### 第 10.5 步　補方法、摘要、AI 使用聲明（A8b；時間不夠就課後做）

- 先列出 `main.tex` 裡還是「（待寫）」的節，一次補一節，每補一節就 `uv run build.py`，把最後一行給學生看。
- 「方法」：照 `source/topic.json` 和 `source/make_data.py`、`source/analyze.py` 實際做的事寫（練習資料怎麼做、算了哪些數字），數字用 `numbers.tex` 的代號（例如 `\Ntotal`、`\Seed`）。設定檔裡的範圍和關係強度不用抄數字（表 1 已經有實際的最小值和最大值；阿拉伯數字會被 build 算成手打的數字）。
- 「摘要」最後寫：兩三句講問題、資料、結果、限制；數字一樣用代號。
- 「AI 使用聲明」：先列出你實際幫學生做了哪些事（跑了哪些指令、草擬了哪幾節），**學生確認後**才寫進去；不寫沒做過的事。
- 作者欄由學生自己改（可用化名），你不填。

### 第 11 步　收尾（A9）

- 指令：`uv run build.py`
- 給學生一張表：改了哪些檔、跑了哪些指令、每個指令的最後一行、PDF 在哪裡（`pdf=none` 要明講沒有 PDF，要上傳 `output/overleaf.zip` 到 Overleaf）、哪幾節還是「（待寫）」、哪幾句要他自己核對。
- **還有「（待寫）」就還沒寫完**：要跟學生講清楚哪幾節，請他回到第 8–10.5 步補完。

### 選做　MCP（M1、M2）

照 `SETUP.md`〈用 MCP 接上〉。改 agent 設定檔之前先告訴學生要改哪個檔、加什麼，他同意才改；改完通常要重開 agent。重開後列出看得到的 paper-kit 工具，再用 `search_papers` 搜一次。

### 練習 1（用工具查 AI 給的五篇）

對 `練習/AI給的文獻清單.txt` 五篇的 DOI 一篇一篇跑 `uv run tools/papers.py show <DOI>`，做一張表：清單寫的題目、作者、年份，對上工具查到的，結論寫「可以用／查不到／對不上」。

- 查不到：`SHOW FAILED: 查不到這個 DOI（Crossref 與 doi.org 都沒有）。很可能是編的或打錯。`
- 連不上或被限流時，`show` 印的是「連不上」「被限流」，那**不是**查不到，不能寫成編的；第 2、4 篇在離線紀錄裡有 2026-11-30 查過的結果（`source=offline`）。
- 對不上：DOI 是真的，但工具查到的年份、卷期或題目跟清單寫的不一樣。

## 老師示範：一路做到第一版 PDF

只在有人明講（「照老師示範做」「Z1」）時用。題目用預設的。仍然先回一行報到。第 3 步 new_paper 之前不用停下來問（說 Z1 就是同意了），但最後那張表要寫明「示範論文收到 示範/（source/ 和 main.pdf）」。做到第一版 PDF 就停：各節還是「（待寫）」是預期的；要寫各節，接著做〈陪學生一步一步做〉第 8 步以後。

| 步 | 指令 | 應該看到的最後一行 |
|---|---|---|
| 1 | `uv run tools/doctor.py` | `DOCTOR OK need=0 optional_missing=<n>` |
| 2 | `uv run build.py` | `BUILD OK pdf=output/main.pdf pages=3 cites=4 refs=4 hand_numbers=0 overleaf=output/overleaf.zip` |
| 3 | `uv run tools/new_paper.py` | `NEW OK title=每天滑手機的時間與睡眠時數 refs=0` |
| 4 | `uv run tools/papers.py search "smartphone use sleep duration college students" --rows 12`（搜到的多半是被引用 0 次時，加 `--sort cited` 再搜一次） | `SEARCH OK n=12 source=crossref sort=relevance` |
| 5 | **停下來**：把候選列給人看，對想選的**每一篇**都先 `uv run tools/papers.py show <DOI>` 印題目與摘要，等人選（通常選 2–3 篇） | `SHOW OK doi=<DOI> year=<年>` |
| 6 | 選定的每一篇 `uv run tools/papers.py add <DOI>` | `ADD OK key=<代號> refs=<n> abstract=yes`（或 `abstract=no`：查不到摘要也算正常，寫前言前要請人打開 DOI 讀） |
| 7 | `uv run tools/papers.py check` | `CHECK OK refs=<n> ok=<n>` |
| 7.5 | 讀 `source/topic.json`，把設定（兩個變項、平均、範圍、關係強度）用一兩句白話寫進最後那張表（不用停下來問） | — |
| 8 | `uv run source/make_data.py --seed 20261130` | `做好了：source/data/practice_data.csv（40 筆，種子 20261130）。這是練習資料，不是真的調查。` |
| 9 | `uv run build.py` | `BUILD OK pdf=output/main.pdf pages=2 cites=0 refs=<n> hand_numbers=0 overleaf=output/overleaf.zip` |

這台沒有 TeX 時，第 2、9 步的最後一行會是 `BUILD OK pdf=none（把 output/overleaf.zip 上傳 Overleaf 編） …`：要跟人說還沒有 PDF，要把 `output/overleaf.zip` 上傳到 Overleaf（Compiler 選 XeLaTeX）。

做完給一張表：每一步的指令、最後一行、產出的檔，再加一列「從 `output/numbers.tex` 讀出的 r（`\Rval`）、p（`\Pval`）、斜率（`\Slope`）」（不要自己算）；產出的檔包括（`示範/`、`source/refs.bib`、`source/abstracts/*.txt`、`source/data/practice_data.csv`、`output/main.pdf`）。第一版 PDF 有聲明框、表 1、圖 1，各節還是「（待寫）」。這時候 `cites=0`，PDF 還沒有「參考文獻」一節，等前言引用了文獻才會出現。搜尋結果每天會變，第 4 步列出來的不一定跟老師上課那天一樣。

## 卡關的時候

| 看到 | 怎麼辦 |
|---|---|
| `uv` 找不到、裝好還是找不到 | 照 SETUP.md 第 1 步；裝好要把 agent 關掉重開 |
| `DOCTOR NEED …` | 照 SETUP.md 補後面列的那幾樣 |
| 跳出使用者帳戶控制、要密碼 | 停下來請學生自己按，不問密碼 |
| `SEARCH FAILED`、`source=offline` | 網路或限流；等一下、換網路，或用離線候選；不代表文獻是編的 |
| 搜到的都不相關 | 換英文關鍵字，加 college students 這類限定詞 |
| 搜到的多半是被引用 0 次的 | 加 `--sort cited` 再搜一次，或換關鍵字；排完還是要看題目 |
| `ADD FAILED` | 照原因：不是期刊文章、Crossref 查不到、連不上 |
| `CHECK FAILED` | 給學生看是哪篇、哪裡對不上 |
| `BUILD FAILED: 還沒有資料檔` | 先 `uv run source/make_data.py` |
| `BUILD FAILED: 論文引用了 refs.bib 裡沒有的文獻` | 刪掉那個引用，或用 papers.py 找到再 add |
| `注意：…手打的數字` | 換成 numbers.tex 的代號 |
| `pdf=none` | 這台沒有 xelatex：上傳 `output/overleaf.zip` 到 Overleaf |
| 終端機中文亂碼、`?` | 不影響，看最後一行；檔案裡的字是對的 |
| MCP 工具沒出現 | 重開 agent；還是沒有就走命令列，結果一樣 |

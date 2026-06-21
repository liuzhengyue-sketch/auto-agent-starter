# Auto Agent Starter

这是一个本地可运行的“总控 agent + 专业 agent”第一版。你可以先用网页聊天测试流程，后续再把某个专业 agent 接到 OpenAI Agents SDK、n8n、MCP、钉钉、浏览器、数据库或企业系统。

## 最快试用

直接打开：

```text
standalone.html
```

这个版本不需要服务器，适合先看“总控 agent 如何路由到专业 agent”。它不会调用真实外部系统，任务记录保存在当前浏览器。

## 运行后端版

```powershell
cd outputs\auto-agent-starter
python run_chat.py
```

打开：

```text
http://127.0.0.1:8765
```

## 可选：接 OpenAI API

默认使用本地规则模式，不需要 API key。要让每个专业 agent 用模型生成更完整的回答：

```powershell
$env:AUTO_AGENT_USE_OPENAI="1"
$env:OPENAI_API_KEY="你的 key"
$env:OPENAI_MODEL="gpt-4.1-mini"
python run_chat.py
```

`OPENAI_MODEL` 可以换成你账号可用的模型。

## 当前内置 agent

- `research_agent`: 调研、资料整理、竞品和市场分析
- `code_agent`: 代码、脚本、调试、系统搭建
- `document_agent`: Word、PPT、PDF、报告、方案
- `data_agent`: Excel、CSV、指标、图表、数据分析
- `ops_agent`: 钉钉、飞书、邮件、日历、CRM、审批等业务动作
- `general_agent`: 其他无法明确归类的任务

## 项目结构

```text
auto-agent-starter/
  run_chat.py
  standalone.html
  src/auto_agent/
    agents.py
    config.py
    coordinator.py
    llm.py
    server.py
    storage.py
  data/
    tasks.jsonl
```

## 后续扩展位置

- 要接 MCP：在 `agents.py` 的对应 agent 里调用 MCP 工具。
- 要接 n8n：让 `ops_agent` 调用 n8n webhook。
- 要接真实浏览器：新增 `browser_agent`，由总控按网页任务路由。
- 要加审批：在 `coordinator.py` 对高风险动作返回 `needs_approval=true`。
- 要接数据库：替换 `storage.py`，把 JSONL 改成 Postgres。

## 免费云端部署建议

Render 部署说明见：

```text
DEPLOY_RENDER.md
```

### 只部署演示页面

最简单，部署 `index.html` 和 `standalone.html` 即可：

- GitHub Pages
- Cloudflare Pages
- Vercel

这个模式没有后端，不需要 API key，适合先演示总控 agent 路由流程。

### 部署后端版

如果要让 agent 调用 OpenAI API、MCP、n8n 或数据库，建议用：

- Render Free Web Service
- Vercel Functions / Cloudflare Workers，需要把 Python 后端改成 serverless 形式

后端版要把 `OPENAI_API_KEY` 放到云平台的环境变量里，不要写进代码仓库。

本项目已经包含 Render 需要的：

- `render.yaml`
- `requirements.txt`
- `run_chat.py`
- `src/auto_agent/`

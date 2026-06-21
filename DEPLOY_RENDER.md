# Deploy to Render Free

Render 通常不是直接上传一个本地文件夹部署，而是连接 GitHub/GitLab/Bitbucket 仓库。这个目录已经整理成 Render 可识别的 Python Web Service。

## 你要上传到仓库的内容

把 `auto-agent-starter` 目录里的所有文件放到一个新的 GitHub 仓库根目录：

```text
.env.example
.gitignore
DEPLOY_RENDER.md
README.md
index.html
render.yaml
requirements.txt
run_chat.py
standalone.html
src/
```

不要上传这些运行缓存：

```text
__pycache__/
*.pyc
*.log
data/*.jsonl
```

`.gitignore` 已经处理了这些文件。

## Render 上的设置

方式一：Blueprint

1. 登录 Render。
2. 新建 Blueprint。
3. 连接你的 GitHub 仓库。
4. Render 会读取根目录里的 `render.yaml`。
5. 创建服务。

方式二：Web Service

1. New -> Web Service。
2. 连接你的 GitHub 仓库。
3. 选择 Python。
4. Build Command:

```text
pip install -r requirements.txt
```

5. Start Command:

```text
python run_chat.py
```

6. Instance Type 选择 Free。

## 环境变量

先用本地规则模式，不需要 OpenAI key：

```text
AUTO_AGENT_HOST=0.0.0.0
AUTO_AGENT_USE_OPENAI=0
OPENAI_MODEL=gpt-4.1-mini
```

如果要接 OpenAI API，再改成：

```text
AUTO_AGENT_USE_OPENAI=1
OPENAI_API_KEY=你的 key
```

API key 只能填在 Render 的 Environment 页面里，不要写进代码或 GitHub。

## 部署完成后

Render 会给你一个类似这样的地址：

```text
https://auto-agent-starter.onrender.com
```

打开这个地址即可使用后端版网页。接口地址是：

```text
POST /chat
```

请求示例：

```json
{"message":"帮我搭建一个全自动agent流程"}
```

## 免费版限制

Render Free 服务空闲后可能会休眠，第一次打开会慢一些。任务记录目前写在服务本地 `data/tasks.jsonl`，免费实例重启后不保证长期保存。正式使用时建议换成 Postgres。

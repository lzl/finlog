# FinLog - AI 记账助手

一个基于 Telegram 的智能记账机器人，使用 Google Gemini AI 进行自然语言理解。

## ✨ 功能特点

- 🗣️ **自然语言记账** - 用自然语言描述收支，AI 自动识别并归类
- 🌍 **多币种支持** - 自动识别人民币、美元、港币、日元等
- 📊 **智能分析** - 用自然语言查询消费情况
- 💾 **轻量存储** - 数据存储在本地 JSON 文件，无需数据库

## 📋 前置要求

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) - Python 包管理器
- Telegram Bot Token
- Google Gemini API Key
- Cloudflare Tunnel（用于本地开发的 Webhook）

## 🤖 创建 Telegram Bot

1. 在 Telegram 中搜索 [@BotFather](https://t.me/BotFather)
2. 发送 `/newbot` 命令
3. 按提示输入机器人名称（如：`My FinLog Bot`）
4. 输入机器人用户名（必须以 `bot` 结尾，如：`my_finlog_bot`）
5. 保存返回的 **Bot Token**（格式如：`123456789:ABCdefGHIjklMNOpqrsTUVwxyz`）

### 设置 Bot 命令（可选）

向 @BotFather 发送：
```
/setcommands
```
选择你的 Bot，然后发送：
```
start - 开始使用 FinLog
```

## 🔑 获取 Google Gemini API Key

1. 访问 [Google AI Studio](https://aistudio.google.com/apikey)
2. 登录 Google 账号
3. 点击 "Create API Key"
4. 保存生成的 API Key

## 🚀 安装与运行

### 1. 克隆项目

```bash
git clone https://github.com/yourusername/finlog.git
cd finlog
```

### 2. 安装依赖

```bash
uv sync
```

### 3. 配置环境变量

创建 `.env` 文件：

```bash
# Telegram Bot Token（从 @BotFather 获取）
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here

# Google Gemini API Key
GEMINI_API_KEY=your_gemini_api_key_here

# Webhook URL（你的 Cloudflare Tunnel URL）
WEBHOOK_URL=https://your-tunnel.example.com

# Webhook 端口（默认 8080）
WEBHOOK_PORT=8080

# Webhook 密钥（可选，用于安全验证）
WEBHOOK_SECRET=your_random_secret_token
```

### 4. 配置 Cloudflare Tunnel

确保你的 Cloudflare Tunnel 将流量转发到 `localhost:8080`。

### 5. 运行 Bot

```bash
uv run python -m finlog
```

你应该会看到：
```
INFO - Starting webhook on port 8080
INFO - Webhook URL: https://your-tunnel.example.com
```

## 💡 使用方法

### 记录支出

直接用自然语言告诉 Bot 你的消费：

```
花了50元吃午饭
打车花了30块
spent $20 on coffee
买书花了100日元
```

Bot 会自动识别：
- 💰 金额
- 💱 币种（根据语言和上下文）
- 📁 分类
- 📊 收入/支出类型

### 记录收入

```
收到工资8000元
got $500 bonus
收到红包200块
```

### 查询分析

用自然语言询问消费情况：

```
这个月花了多少钱
今天消费汇总
本周餐饮支出
上个月收入多少
消费最多的类别是什么
```

## 📁 项目结构

```
finlog/
├── src/finlog/
│   ├── __init__.py
│   ├── __main__.py         # 入口模块
│   ├── bot.py              # Bot 初始化和启动
│   ├── config.py           # 配置管理
│   ├── handlers/
│   │   └── message.py      # 消息处理器
│   ├── services/
│   │   ├── ai.py           # AI 路由和分析
│   │   └── ledger.py       # 记账业务逻辑
│   ├── storage/
│   │   └── json_store.py   # JSON 存储
│   └── models/
│       └── record.py       # 数据模型
├── data/                   # 用户数据（自动创建）
├── pyproject.toml
└── README.md
```

## 🔧 配置说明

| 环境变量 | 必填 | 默认值 | 说明 |
|---------|------|--------|------|
| `TELEGRAM_BOT_TOKEN` | ✅ | - | Telegram Bot Token |
| `GEMINI_API_KEY` | ✅ | - | Google Gemini API Key |
| `WEBHOOK_URL` | ✅ | - | Webhook URL |
| `WEBHOOK_PORT` | ❌ | 8080 | Webhook 监听端口 |
| `WEBHOOK_SECRET` | ❌ | - | Webhook 验证密钥 |
| `DATA_DIR` | ❌ | data | 数据存储目录 |
| `GEMINI_ROUTER_MODEL` | ❌ | gemini-2.5-flash-lite | 路由判断模型 |
| `GEMINI_ANALYZER_MODEL` | ❌ | gemini-2.5-flash | 分析模型 |

## 📝 数据格式

每笔记录存储为 JSON 格式：

```json
{
  "id": "uuid",
  "amount": 50.00,
  "currency": "CNY",
  "type": "expense",
  "category": "Food",
  "description": "花了50元吃午饭",
  "created_at": "2024-01-15T12:30:00Z"
}
```

数据按用户 ID 分文件存储：`data/{user_id}.json`

## 🛠️ 开发

### 代码检查

```bash
uv run ruff check src/
```

### 格式化

```bash
uv run ruff format src/
```

## 📄 License

MIT License


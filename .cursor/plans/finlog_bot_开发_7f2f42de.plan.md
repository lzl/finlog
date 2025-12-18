---
name: FinLog Bot 开发
overview: 使用 Python 开发一个 Telegram 记账 Bot，通过 Gemini AI 进行意图识别和数据分析，数据存储在本地 JSON 文件中。
todos:
  - id: init-project
    content: 使用 uv 初始化项目，配置 pyproject.toml
    status: completed
  - id: core-models
    content: 实现配置管理、数据模型、JSON 存储层
    status: completed
    dependencies:
      - init-project
  - id: ai-service
    content: 实现 AI 路由判断和分析服务
    status: completed
    dependencies:
      - core-models
  - id: business-logic
    content: 实现记账服务和消息处理器
    status: completed
    dependencies:
      - ai-service
  - id: bot-entry
    content: 实现 Bot 入口和完成文档
    status: completed
    dependencies:
      - business-logic
---

# FinLog - Telegram 记账 Bot 开发计划

## 技术栈

| 组件 | 选择 | 说明 ||------|------|------|| Python | 3.12 | 稳定版本，支持最新特性 || Bot 框架 | python-telegram-bot v21 | 成熟的异步 Telegram Bot 框架 || AI SDK | google-generativeai | Google 官方 Gemini SDK || 配置管理 | pydantic-settings | 类型安全的配置管理 || 项目管理 | uv | 现代 Python 包管理器 |

## 架构设计

```mermaid
flowchart TB
    subgraph telegram [Telegram]
        User[User Message]
    end
    
    subgraph bot [FinLog Bot]
        Handler[Message Handler]
        Router[AI Router]
        Ledger[Ledger Service]
        Analyzer[Analyzer Service]
        Storage[JSON Storage]
    end
    
    subgraph ai [Gemini AI]
        FlashLite[Flash Lite - Router]
        Flash[Flash - Analyze]
    end
    
    User --> Handler
    Handler --> Router
    Router --> FlashLite
    FlashLite -->|record| Ledger
    FlashLite -->|analyze| Analyzer
    Ledger --> Storage
    Analyzer --> Storage
    Analyzer --> Flash
    Handler -->|response| User
```



## 数据模型

每笔记录存储以下字段：

```python
class Record:
    id: str           # UUID
    amount: float     # 金额
    currency: str     # 货币代码 (CNY/USD/HKD/JPY)
    type: str         # "expense" | "income"
    category: str     # AI 识别的分类
    description: str  # 原始用户输入
    created_at: str   # ISO 8601 时间戳
```



## 项目结构

```javascript
finlog/
├── src/finlog/
│   ├── __init__.py
│   ├── bot.py              # Bot 入口和初始化
│   ├── config.py           # 配置管理
│   ├── handlers/
│   │   ├── __init__.py
│   │   └── message.py      # 消息处理器
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ai.py           # AI 路由和分析服务
│   │   └── ledger.py       # 记账业务逻辑
│   ├── storage/
│   │   ├── __init__.py
│   │   └── json_store.py   # JSON 文件存储
│   └── models/
│       ├── __init__.py
│       └── record.py       # Pydantic 数据模型
├── data/                   # 用户数据目录 (gitignore)
├── pyproject.toml          # 项目配置和依赖
├── README.md               # 中文使用文档
├── .env.example            # 环境变量示例
└── .gitignore
```



## AI Prompt 设计

### 路由判断 (Gemini Flash Lite)

输入用户消息，输出 JSON：

- `intent`: "record" | "analyze"
- 如果是 record：提取 `amount`, `currency`, `type`, `category`
- 如果是 analyze：提取 `query_type` (今日/本周/本月/自定义)

### 数据分析 (Gemini Flash)

输入用户问题 + 历史记录数据，输出自然语言分析结果。

## 实现步骤

### 1. 项目初始化

- 使用 uv 初始化项目
- 配置 pyproject.toml 依赖
- 创建目录结构和基础文件

### 2. 核心模块开发

- 实现 config.py 配置管理
- 实现 models/record.py 数据模型
- 实现 storage/json_store.py 存储层

### 3. AI 服务开发

- 实现 services/ai.py
- 路由判断逻辑 (Flash Lite)
- 分析生成逻辑 (Flash)

### 4. 业务逻辑开发

- 实现 services/ledger.py 记账服务
- 实现 handlers/message.py 消息处理

### 5. Bot 入口和文档

- 实现 bot.py 主入口
- 编写 README.md 使用文档（含 Telegram Bot 申请步骤）
- 创建 .env.example

## 环境变量

```javascript
TELEGRAM_BOT_TOKEN=your_bot_token
GEMINI_API_KEY=your_gemini_api_key
```



## 运行方式

```bash
# 安装依赖
uv sync

# 运行 Bot
uv run python -m finlog.bot


```
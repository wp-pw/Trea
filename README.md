# AI Project

人工智能学习项目，包含 LLM 调用示例及实践代码。

## 项目结构

```
Ai-project/
├── practice01/
│   └── chat_terminal.py  # 终端聊天实战
├── practice02/
│   ├── file_tools.py     # 工具函数定义
│   ├── tool_chat_terminal.py  # 带工具调用的终端聊天
│   └── README.md        # 工具调用实践文档
├── .gitignore
├── .env                 # 环境变量配置
└── env.example          # 环境变量模板
```

## 代码说明

### practice01/chat_terminal.py

**功能用途：**

本文件实现了一个交互式终端聊天应用，支持流式输出和会话上下文管理。

| 类/函数 | 功能 |
|---------|------|
| `ChatSession` | 聊天会话管理类 |
| `load_env()` | 加载环境变量配置 |
| `build_messages()` | 构建包含历史记录的 messages 列表 |
| `stream_chat()` | 实现流式 API 调用并实时输出 |
| `add_to_history()` | 将对话添加到历史记录 |
| `clear_history()` | 清除会话历史 |
| `signal_handler()` | 处理 Ctrl+C 中断信号 |
| `main()` | 主函数，启动聊天循环 |

**教学目标：**

1. **面向对象编程** - 掌握类的设计和封装
2. **流式 API 处理** - 理解 SSE 协议和增量响应
3. **上下文管理** - 学习如何维护对话历史
4. **信号处理** - 掌握 Ctrl+C 中断的处理方式
5. **终端交互** - 熟悉 input() 和实时输出技巧

**运行：**

```bash
python practice01/chat_terminal.py
```

**使用说明：**

- 输入你的问题并按 Enter 发送
- AI 会以流式方式逐字输出回答
- 输入 `clear` 可清除会话历史
- 按 Ctrl+C 退出程序

---

### practice02/file_client.py

**功能用途：**

本文件在 practice01 的基础上增加了工具调用功能，实现了文件系统操作能力。

**可用工具：**

| 工具函数 | 功能 | 参数 |
|---------|------|------|
| `list_files` | 列出目录下的文件及属性 | `directory` - 目录路径 |
| `rename_file` | 重命名文件 | `directory`, `old_name`, `new_name` |
| `delete_file` | 删除文件 | `directory`, `filename` |
| `create_file` | 创建新文件并写入内容 | `directory`, `filename`, `content` |
| `read_file` | 读取文件内容 | `directory`, `filename` |
| `curl_network_request` | 通过curl方式访问网页并获取返回内容 | `url`, `method`, `headers`, `data` |

**ChatSession 类扩展方法：**

| 方法 | 功能 |
|------|------|
| `get_system_prompt()` | 生成包含工具定义的系统提示词 |
| `parse_tool_call()` | 解析 LLM 返回的工具调用指令 |
| `execute_tool_call()` | 执行工具调用并返回结果 |

**教学目标：**

1. **工具调用框架设计** - 学习如何设计和实现工具调用机制
2. **系统提示词工程** - 掌握如何向 LLM 描述可用工具
3. **指令解析** - 学习解析 LLM 返回的结构化指令
4. **功能扩展** - 理解如何将外部功能集成到对话系统中
5. **文件系统操作** - 掌握 Python 文件操作基础
6. **网络请求** - 掌握 urllib 进行 HTTP 请求

**运行：**

```bash
python practice02/file_client.py
```

**使用说明：**

- 输入你的问题并按 Enter 发送
- AI 会自动判断是否需要调用工具完成任务
- 输入 `clear` 可清除会话历史
- 按 Ctrl+C 退出程序

**工具调用示例：**

```
You: 列出当前目录下的文件
AI: <function_calls>[{"name":"list_files","parameters":{"directory":"."}}]</function_calls>
Tool execution result:
工具调用 'list_files' 执行结果:
Files in '.':
================================================================================
Name                           Type         Size (bytes)     Created              Modified            
--------------------------------------------------------------------------------
file_client.py                 File         15000            2024-01-01 10:00:00  2024-01-01 10:30:00
```

---

## 前置配置

1. 复制 `env.example` 为 `.env`：
   ```bash
   cp env.example .env
   ```

2. 编辑 `.env` 文件，填入你的配置：
   ```
   LLM_BASE_URL=https://api.example.com/v1
   LLM_API_KEY=your_api_key_here
   LLM_MODEL=model_name
   ```

## 依赖

- Python 3.7+
- 无需第三方库（使用标准库实现）

---

## 后续更新

随着项目推进，会逐步添加更多实践代码。
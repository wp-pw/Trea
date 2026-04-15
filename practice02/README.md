# practice02 - 工具调用实践

本目录包含一个带工具调用功能的 LLM 聊天客户端，实现了文件系统操作能力。

## 功能特性

- ✅ **文件列表** - 列出指定目录下的所有文件及其属性
- ✅ **文件重命名** - 修改指定目录下文件的名称
- ✅ **文件删除** - 删除指定目录下的文件
- ✅ **文件创建** - 在指定目录下创建新文件并写入内容
- ✅ **文件读取** - 读取指定目录下文件的内容
- ✅ **网络请求** - 通过curl方式访问网页并获取返回内容
- ✅ **流式输出** - 支持 SSE 流式 API 响应
- ✅ **会话管理** - 支持上下文保持和历史记录清除

## 工具列表

| 工具名 | 功能说明 | 参数 |
|--------|----------|------|
| `list_files` | 列出目录下所有文件及属性 | `directory`: 目录路径 |
| `rename_file` | 重命名文件 | `directory`, `old_name`, `new_name` |
| `delete_file` | 删除文件 | `directory`, `filename` |
| `create_file` | 创建文件并写入内容 | `directory`, `filename`, `content` |
| `read_file` | 读取文件内容 | `directory`, `filename` |
| `curl_network_request` | 通过curl方式访问网页并获取返回内容 | `url`, `method`, `headers`, `data` |

## 运行方式

```bash
cd practice02
python tool_chat_terminal.py
```

## 使用示例

```
============================================
  AI Chat Terminal with Tool Calling
  Model: gpt-3.5-turbo
============================================
Available tools:
  - list_files: 列出目录下的文件
  - rename_file: 重命名文件
  - delete_file: 删除文件
  - create_file: 创建文件
  - read_file: 读取文件内容
  - curl_network_request: 通过curl方式访问网页并获取返回内容
============================================
Commands:
  - Type your message and press Enter to chat
  - Type 'clear' to clear conversation history
  - Press Ctrl+C to exit
============================================

You: 列出当前目录下的文件
AI: <function_calls>[{"name":"list_files","parameters":{"directory":"."}}]</function_calls>

Tool execution result:
--------------------------------------------------
工具调用 'list_files' 执行结果:
Files in '.':
================================================================================
Name                           Type         Size (bytes)     Created              Modified            
--------------------------------------------------------------------------------
file_client.py                 File         15000            2024-01-01 10:00:00  2024-01-01 10:30:00
README.md                      File         1000             2024-01-01 10:35:00  2024-01-01 10:35:00

You: 创建一个名为 test.txt 的文件，内容是 "Hello, World!"
AI: <function_calls>[{"name":"create_file","parameters":{"directory":".","filename":"test.txt","content":"Hello, World!"}}]</function_calls>

Tool execution result:
--------------------------------------------------
工具调用 'create_file' 执行结果:
Successfully created file 'test.txt' in '.' with content.
```

## 核心实现

### 工具调用流程

1. **系统提示词注入** - 将工具定义作为系统提示词发送给 LLM
2. **指令解析** - 检测 LLM 响应中的 `<function_calls>` 标签
3. **工具执行** - 调用对应的 Python 函数执行文件操作
4. **结果反馈** - 将执行结果添加到对话历史

### 关键代码结构

```python
class ChatSession:
    def __init__(self):
        self.tools = { ... }          # 工具定义
        self.tool_functions = { ... } # 工具实现
    
    def get_system_prompt():        # 生成系统提示词
    def parse_tool_call(response):  # 解析工具调用指令
    def execute_tool_call(calls):   # 执行工具调用
```

## 教学目标

1. **工具调用框架设计** - 学习如何设计和实现工具调用机制
2. **系统提示词工程** - 掌握如何向 LLM 描述可用工具
3. **指令解析** - 学习解析 LLM 返回的结构化指令
4. **功能扩展** - 理解如何将外部功能集成到对话系统中
5. **文件系统操作** - 掌握 Python 文件操作基础
6. **网络请求** - 掌握 urllib 进行 HTTP 请求

## 依赖

- Python 3.7+
- 无需第三方库（使用标准库实现）

## 前置配置

确保项目根目录下的 `.env` 文件已正确配置：

```
LLM_BASE_URL=https://api.example.com/v1
LLM_API_KEY=your_api_key_here
LLM_MODEL=model_name
```
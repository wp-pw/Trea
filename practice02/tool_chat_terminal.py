import os
import json
import sys
import http.client
from urllib.parse import urlparse
import signal

from file_tools import TOOL_DEFINITIONS, TOOL_FUNCTIONS


class ChatSession:
    def __init__(self, env_path: str):
        self.env_vars = self.load_env(env_path)
        self.base_url = self.env_vars.get('LLM_BASE_URL')
        self.api_key = self.env_vars.get('LLM_API_KEY')
        self.model = self.env_vars.get('LLM_MODEL')
        self.conversation_history = []
        
        self.tools = TOOL_DEFINITIONS
        self.tool_functions = TOOL_FUNCTIONS
        
    def load_env(self, env_path: str) -> dict:
        env_vars = {}
        if not os.path.exists(env_path):
            print(f"Warning: {env_path} not found")
            return env_vars
        
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                if '=' in line:
                    key, value = line.split('=', 1)
                    env_vars[key.strip()] = value.strip()
        return env_vars
    
    def get_system_prompt(self) -> str:
        tools_str = json.dumps(self.tools, ensure_ascii=False, indent=2)
        return f"""
你是一个具有工具调用能力的AI助手。你可以调用以下工具来完成文件操作任务：

可用工具列表：
{tools_str}

工具调用格式：
当你需要调用工具时，请使用JSON格式输出，格式如下：
<function_calls>
[
  {{
    "name": "工具名称",
    "parameters": {{
      "参数名": "参数值"
    }}
  }}
]
</function_calls>

注意事项：
1. 如果用户的请求需要调用工具才能完成，请直接输出工具调用JSON，不要输出其他任何内容
2. 如果用户的请求不需要调用工具，可以直接回答
3. 工具调用必须严格按照上述JSON格式，用<function_calls>和</function_calls>包裹
4. 确保参数正确，路径使用绝对路径或相对路径

天气查询示例：
- 查询成都天气：调用curl_network_request，url为"https://wttr.in/成都"
- 查询明天北京天气：调用curl_network_request，url为"https://wttr.in/北京+tomorrow"
- 查询后天上海天气：调用curl_network_request，url为"https://wttr.in/上海+dayafter"
        """.strip()
    
    def build_messages(self, user_input: str) -> list:
        messages = [{'role': 'system', 'content': self.get_system_prompt()}]
        for role, content in self.conversation_history:
            messages.append({'role': role, 'content': content})
        messages.append({'role': 'user', 'content': user_input})
        return messages
    
    def parse_tool_call(self, response: str) -> tuple:
        start_tag = '<function_calls>'
        end_tag = '</function_calls>'
        
        if start_tag in response and end_tag in response:
            start_idx = response.find(start_tag) + len(start_tag)
            end_idx = response.find(end_tag)
            try:
                tool_calls = json.loads(response[start_idx:end_idx].strip())
                clean_response = response[:response.find(start_tag)].strip()
                return tool_calls, clean_response
            except json.JSONDecodeError:
                return None, response
        return None, response
    
    def execute_tool_call(self, tool_calls: list) -> str:
        results = []
        for call in tool_calls:
            tool_name = call.get('name')
            params = call.get('parameters', {})
            
            if tool_name in self.tool_functions:
                try:
                    result = self.tool_functions[tool_name](**params)
                    results.append(f"工具调用 '{tool_name}' 执行结果:\n{result}")
                except Exception as e:
                    results.append(f"工具调用 '{tool_name}' 失败: {str(e)}")
            else:
                results.append(f"未知工具: {tool_name}")
        
        return "\n\n".join(results)
    
    def stream_chat(self, user_input: str) -> str:
        parsed = urlparse(self.base_url)
        
        if parsed.scheme == 'https':
            conn = http.client.HTTPSConnection(parsed.hostname, parsed.port or 443, timeout=120)
        else:
            conn = http.client.HTTPConnection(parsed.hostname, parsed.port or 80, timeout=120)
        
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'text/event-stream',
            'Authorization': f'Bearer {self.api_key}'
        }
        
        messages = self.build_messages(user_input)
        
        payload = {
            'model': self.model,
            'messages': messages,
            'stream': True
        }
        
        conn.request('POST', f'{parsed.path}/chat/completions', json.dumps(payload), headers)
        response = conn.getresponse()
        
        full_content = []
        buffer = ""
        
        while True:
            chunk = response.read(1024)
            if not chunk:
                break
            
            chunk = chunk.decode('utf-8', errors='replace')
            buffer += chunk
            
            while '\n' in buffer:
                line, buffer = buffer.split('\n', 1)
                line = line.strip()
                
                if not line:
                    continue
                
                if line.startswith('data:'):
                    data = line[5:].strip()
                    if data == '[DONE]':
                        break
                    
                    try:
                        json_data = json.loads(data)
                        delta = json_data.get('choices', [{}])[0].get('delta', {})
                        content = delta.get('content', '')
                        if content:
                            full_content.append(content)
                            sys.stdout.write(content)
                            sys.stdout.flush()
                    except json.JSONDecodeError:
                        continue
        
        conn.close()
        print()
        
        return ''.join(full_content)
    
    def add_to_history(self, user_input: str, assistant_response: str):
        self.conversation_history.append(('user', user_input))
        self.conversation_history.append(('assistant', assistant_response))
    
    def clear_history(self):
        self.conversation_history = []


def signal_handler(sig, frame):
    print("\n\nGoodbye!")
    sys.exit(0)


def main():
    signal.signal(signal.SIGINT, signal_handler)
    
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
    chat = ChatSession(env_path)
    
    if not chat.base_url or not chat.api_key or not chat.model:
        print("Error: Missing required environment variables in .env file")
        print("Please copy env.example to .env and fill in the values")
        return
    
    print("=" * 50)
    print("  AI Chat Terminal with Tool Calling")
    print(f"  Model: {chat.model}")
    print("=" * 50)
    print("Available tools:")
    for tool_name in chat.tools.keys():
        print(f"  - {tool_name}: {chat.tools[tool_name]['description']}")
    print("=" * 50)
    print("\n天气查询示例:")
    print("  1. 查询当前城市天气: 通过https://wttr.in/城市获取天气预报")
    print("  2. 查询明天天气: 通过https://wttr.in/城市+tomorrow获取明天天气预报")
    print("  3. 查询后天天气: 通过https://wttr.in/城市+dayafter获取后天天气预报")
    print("=" * 50)
    print("Commands:")
    print("  - Type your message and press Enter to chat")
    print("  - Type 'clear' to clear conversation history")
    print("  - Press Ctrl+C to exit")
    print("=" * 50)
    print()
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() == 'clear':
                chat.clear_history()
                print("Conversation history cleared.")
                print()
                continue
            
            print("AI: ", end='', flush=True)
            
            response = chat.stream_chat(user_input)
            
            tool_calls, clean_response = chat.parse_tool_call(response)
            if tool_calls:
                print("\nTool execution result:")
                print("-" * 50)
                tool_result = chat.execute_tool_call(tool_calls)
                print(tool_result)
                chat.add_to_history(user_input, clean_response + "\n\n工具执行结果:\n" + tool_result)
            else:
                chat.add_to_history(user_input, response)
            
            print()
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except EOFError:
            break


if __name__ == '__main__':
    main()

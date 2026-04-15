import os
import json
import sys
import http.client
from urllib.parse import urlparse
import signal


class ChatSession:
    def __init__(self, env_path: str):
        self.env_vars = self.load_env(env_path)
        self.base_url = self.env_vars.get('LLM_BASE_URL')
        self.api_key = self.env_vars.get('LLM_API_KEY')
        self.model = self.env_vars.get('LLM_MODEL')
        self.conversation_history = []
        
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
    
    def build_messages(self, user_input: str) -> list:
        messages = []
        for role, content in self.conversation_history:
            messages.append({'role': role, 'content': content})
        messages.append({'role': 'user', 'content': user_input})
        return messages
    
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
    print("  AI Chat Terminal")
    print(f"  Model: {chat.model}")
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
            
            chat.add_to_history(user_input, response)
            
            print()
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except EOFError:
            break


if __name__ == '__main__':
    main()

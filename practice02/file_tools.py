import os
import urllib.request
import urllib.error
import urllib.parse
from datetime import datetime


def list_files(directory: str) -> str:
    try:
        if not os.path.isdir(directory):
            return f"Error: '{directory}' is not a valid directory."
        
        files_info = []
        for entry in os.listdir(directory):
            full_path = os.path.join(directory, entry)
            stat = os.stat(full_path)
            
            file_type = "Directory" if os.path.isdir(full_path) else "File"
            size = stat.st_size
            creation_time = datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S')
            modification_time = datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
            
            files_info.append({
                "name": entry,
                "type": file_type,
                "size": size,
                "creation_time": creation_time,
                "modification_time": modification_time
            })
        
        result = f"Files in '{directory}':\n"
        result += "=" * 80 + "\n"
        result += f"{'Name':<30} {'Type':<12} {'Size (bytes)':<15} {'Created':<20} {'Modified':<20}\n"
        result += "-" * 80 + "\n"
        for item in files_info:
            result += f"{item['name']:<30} {item['type']:<12} {str(item['size']):<15} {item['creation_time']:<20} {item['modification_time']:<20}\n"
        
        return result
    except Exception as e:
        return f"Error listing files: {str(e)}"


def rename_file(directory: str, old_name: str, new_name: str) -> str:
    try:
        old_path = os.path.join(directory, old_name)
        new_path = os.path.join(directory, new_name)
        
        if not os.path.exists(old_path):
            return f"Error: File '{old_name}' does not exist in '{directory}'."
        
        if os.path.exists(new_path):
            return f"Error: File '{new_name}' already exists in '{directory}'."
        
        os.rename(old_path, new_path)
        return f"Successfully renamed '{old_name}' to '{new_name}' in '{directory}'."
    except Exception as e:
        return f"Error renaming file: {str(e)}"


def delete_file(directory: str, filename: str) -> str:
    try:
        file_path = os.path.join(directory, filename)
        
        if not os.path.exists(file_path):
            return f"Error: File '{filename}' does not exist in '{directory}'."
        
        if os.path.isdir(file_path):
            return f"Error: '{filename}' is a directory, not a file."
        
        os.remove(file_path)
        return f"Successfully deleted '{filename}' from '{directory}'."
    except Exception as e:
        return f"Error deleting file: {str(e)}"


def create_file(directory: str, filename: str, content: str = "") -> str:
    try:
        file_path = os.path.join(directory, filename)
        
        if os.path.exists(file_path):
            return f"Error: File '{filename}' already exists in '{directory}'."
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return f"Successfully created file '{filename}' in '{directory}' with content."
    except Exception as e:
        return f"Error creating file: {str(e)}"


def read_file(directory: str, filename: str) -> str:
    try:
        file_path = os.path.join(directory, filename)
        
        if not os.path.exists(file_path):
            return f"Error: File '{filename}' does not exist in '{directory}'."
        
        if os.path.isdir(file_path):
            return f"Error: '{filename}' is a directory, not a file."
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return f"Content of '{filename}':\n" + "=" * 80 + "\n" + content + "\n" + "=" * 80
    except Exception as e:
        return f"Error reading file: {str(e)}"


def curl_network_request(url: str, method: str = "GET", headers: dict = None, data: str = None) -> str:
    try:
        parsed = urllib.parse.urlparse(url)
        if parsed.netloc:
            netloc = parsed.netloc.encode('idna').decode('ascii')
            path = urllib.parse.quote(urllib.parse.unquote(parsed.path))
            query = urllib.parse.quote(urllib.parse.unquote(parsed.query))
            url = urllib.parse.urlunparse((parsed.scheme, netloc, path, parsed.params, query, parsed.fragment))
        
        req = urllib.request.Request(url, method=method)
        
        if headers:
            for key, value in headers.items():
                req.add_header(key, value)
        
        if data:
            if isinstance(data, str):
                data = data.encode('utf-8')
            req.data = data
        
        with urllib.request.urlopen(req, timeout=30) as response:
            status_code = response.status
            response_headers = dict(response.headers)
            body = response.read().decode('utf-8', errors='replace')
            
            result = f"HTTP Status: {status_code}\n"
            result += "Response Headers:\n"
            for key, value in response_headers.items():
                result += f"  {key}: {value}\n"
            result += "\nResponse Body:\n"
            result += "=" * 80 + "\n"
            if len(body) > 5000:
                result += body[:5000] + "\n... (truncated, total length: " + str(len(body)) + " bytes)"
            else:
                result += body
            
            return result
    except urllib.error.HTTPError as e:
        return f"HTTP Error {e.code}: {e.reason}\nError details: {str(e)}"
    except urllib.error.URLError as e:
        return f"URL Error: {str(e.reason)}"
    except Exception as e:
        return f"Error: {str(e)}"


TOOL_DEFINITIONS = {
    "list_files": {
        "description": "列出某个目录下的所有文件及其属性信息",
        "parameters": {
            "directory": {"type": "string", "description": "要列出文件的目录路径"}
        }
    },
    "rename_file": {
        "description": "修改某个目录下某个文件的名字",
        "parameters": {
            "directory": {"type": "string", "description": "文件所在的目录路径"},
            "old_name": {"type": "string", "description": "原文件名"},
            "new_name": {"type": "string", "description": "新文件名"}
        }
    },
    "delete_file": {
        "description": "删除某个目录下的某个文件",
        "parameters": {
            "directory": {"type": "string", "description": "文件所在的目录路径"},
            "filename": {"type": "string", "description": "要删除的文件名"}
        }
    },
    "create_file": {
        "description": "在某个目录下新建一个文件并写入内容",
        "parameters": {
            "directory": {"type": "string", "description": "要创建文件的目录路径"},
            "filename": {"type": "string", "description": "新文件的名称"},
            "content": {"type": "string", "description": "要写入文件的内容，默认为空"}
        }
    },
    "read_file": {
        "description": "读取某个目录下的某个文件的内容",
        "parameters": {
            "directory": {"type": "string", "description": "文件所在的目录路径"},
            "filename": {"type": "string", "description": "要读取的文件名"}
        }
    },
    "curl_network_request": {
        "description": "通过curl方式访问网页并获取返回内容，支持GET/POST等HTTP方法",
        "parameters": {
            "url": {"type": "string", "description": "要访问的网页URL地址"},
            "method": {"type": "string", "description": "HTTP请求方法，如GET、POST等，默认为GET"},
            "headers": {"type": "dict", "description": "HTTP请求头，默认为空字典"},
            "data": {"type": "string", "description": "POST请求时发送的数据，默认为空"}
        }
    }
}


TOOL_FUNCTIONS = {
    "list_files": list_files,
    "rename_file": rename_file,
    "delete_file": delete_file,
    "create_file": create_file,
    "read_file": read_file,
    "curl_network_request": curl_network_request
}

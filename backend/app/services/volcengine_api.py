"""
火山方舟API封装服务
"""
import json
import time
import asyncio
import httpx
from typing import Dict, Any, Optional
from app.core.config import settings

class VolcengineAPI:
    """火山方舟API客户端"""
    
    def __init__(self, config_path: Optional[str] = None):
        """初始化API客户端"""
        if config_path:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            self.config = config['volcengine']
        else:
            # 从环境变量或配置中获取
            self.config = {
                "api_key": settings.VOLCENGINE_API_KEY or "133dd0c8-11b7-4b2e-a364-26fe09f0f1ab",
                "base_url": "https://ark.cn-beijing.volces.com/api/v3/chat/completions",
                "model": "kimi-k2-250905",
                "timeout": 90,
                "max_retries": 5,
                "retry_delay_base": 2,
                "retry_delay_max": 60
            }
        
        self.client = httpx.AsyncClient(
            timeout=self.config["timeout"],
            headers={"Accept-Charset": "utf-8"}
        )
    
    async def chat_completion(self, messages: list, temperature: float = 0.7, max_tokens: int = 2000) -> str:
        """发送聊天完成请求"""
        headers = {
            "Authorization": f"Bearer {self.config['api_key']}",
            "Content-Type": "application/json; charset=utf-8",
            "Accept": "text/event-stream; charset=utf-8"
        }
        
        payload = {
            "model": self.config["model"],
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        for attempt in range(self.config["max_retries"]):
            try:
                response = await self.client.post(
                    self.config["base_url"],
                    headers=headers,
                    json=payload
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return result["choices"][0]["message"]["content"]
                else:
                    print(f"API请求失败，状态码: {response.status_code}, 响应: {response.text}")
                    
            except Exception as e:
                print(f"API请求异常 (尝试 {attempt + 1}/{self.config['max_retries']}): {type(e).__name__}: {e}")
                print(f"API配置: base_url={self.config['base_url']}, model={self.config['model']}")
                print(f"API密钥前缀: {self.config['api_key'][:20]}...")
                
                if attempt < self.config["max_retries"] - 1:
                    # 指数退避
                    delay = min(
                        self.config["retry_delay_base"] * (2 ** attempt),
                        self.config["retry_delay_max"]
                    )
                    await asyncio.sleep(delay)
                else:
                    raise Exception(f"API请求失败，已重试 {self.config['max_retries']} 次: {type(e).__name__}: {e}")
        
        raise Exception("API请求失败")
    
    async def chat_completion_stream(self, messages: list, temperature: float = 0.7, max_tokens: int = 2000):
        """发送流式聊天完成请求"""
        headers = {
            "Authorization": f"Bearer {self.config['api_key']}",
            "Content-Type": "application/json; charset=utf-8",
            "Accept": "text/event-stream; charset=utf-8"
        }
        
        payload = {
            "model": self.config["model"],
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True
        }
        
        for attempt in range(self.config["max_retries"]):
            try:
                async with self.client.stream(
                    "POST",
                    self.config["base_url"],
                    headers=headers,
                    json=payload
                ) as response:
                    if response.status_code == 200:
                        # 使用aiter_text()方法直接获取文本，httpx会自动处理UTF-8编码
                        async for chunk in response.aiter_text():
                            if chunk and chunk.strip():
                                # 按行分割处理
                                lines = chunk.split('\n')
                                for line in lines:
                                    line = line.strip()
                                    if line and line.startswith("data: "):
                                        data = line[6:]  # 移除 "data: " 前缀
                                        if data.strip() == "[DONE]":
                                            return  # 流式结束
                                        try:
                                            chunk_data = json.loads(data)
                                            if "choices" in chunk_data and len(chunk_data["choices"]) > 0:
                                                delta = chunk_data["choices"][0].get("delta", {})
                                                if "content" in delta:
                                                    content = delta["content"]
                                                    # 确保内容是字符串并且不为空，并正确处理UTF-8编码
                                                    if content:
                                                        # 确保内容是正确的UTF-8字符串
                                                        if isinstance(content, bytes):
                                                            content = content.decode('utf-8', errors='replace')
                                                        
                                                        # 修复双重UTF-8编码问题
                                                        try:
                                                            # 检测并修复双重编码
                                                            content_bytes = content.encode('latin1')
                                                            content = content_bytes.decode('utf-8')
                                                            print(f"[DEBUG] 修复双重编码后: {repr(content)}")
                                                        except (UnicodeDecodeError, UnicodeEncodeError):
                                                            # 如果不是双重编码，保持原样
                                                            print(f"[DEBUG] 内容无需修复: {repr(content)}")
                                                            pass
                                                        
                                                        yield str(content)
                                        except json.JSONDecodeError as e:
                                            print(f"JSON解析错误: {e}, 数据: {data}")
                                            continue
                        return  # 成功完成，退出重试循环
                    else:
                        print(f"流式API请求失败，状态码: {response.status_code}")
                        
            except Exception as e:
                print(f"流式API请求异常 (尝试 {attempt + 1}/{self.config['max_retries']}): {type(e).__name__}: {e}")
                print(f"API配置: base_url={self.config['base_url']}, model={self.config['model']}")
                print(f"API密钥前缀: {self.config['api_key'][:20]}...")
                
                if attempt < self.config["max_retries"] - 1:
                    # 指数退避
                    delay = min(
                        self.config["retry_delay_base"] * (2 ** attempt),
                        self.config["retry_delay_max"]
                    )
                    await asyncio.sleep(delay)
                else:
                    raise Exception(f"流式API请求失败，已重试 {self.config['max_retries']} 次: {type(e).__name__}: {e}")
        
        raise Exception("流式API请求失败")
    
    async def close(self):
        """关闭客户端连接"""
        await self.client.aclose()
# 大模型服务
# 功能：使用LangChain封装阿里云百炼的大模型，提供核心文本生成功能

from langchain_community.chat_models import ChatTongyi
from typing import Optional, Generator, AsyncGenerator
from app.utils.logger import logger, info, error, warning
import asyncio


class LLMService:
    """大模型服务类 - 提供核心文本生成能力"""
    
    def __init__(self, api_key: str):
        """
        初始化LLM服务
        
        Args:
            api_key: dashscope API密钥
        """
        self.api_key = api_key
        info("初始化LLM服务，使用模型: qwen-plus")
        self.llm = self._initialize_llm()
        self.llm_async = self._initialize_llm()
    
    def _initialize_llm(self):
        """
        初始化大语言模型（使用LangChain封装）
        
        Returns:
            DashScope LLM实例
        """
        try:
            llm = ChatTongyi(
                model_name="qwen3-max",  # 使用阿里云百炼的Qwen模型
                dashscope_api_key=self.api_key,
                streaming=True,  # 启用流式输出
            )
            info("LLM模型初始化成功（已启用流式输出）")
            return llm
        except Exception as e:
            error(f"LLM模型初始化失败: {str(e)}")
            raise
    
    def generate(self, prompt: str) -> str:
        """
        同步生成文本（核心方法）
        
        Args:
            prompt: 提示词
            temperature: 生成温度，控制生成文本的随机性
        
        Returns:
            生成的文本
        """
        try:
            info(f"开始LLM生成，prompt长度: {len(prompt)}")
            # 使用LangChain的LLM生成文本
            result = self.llm.invoke(prompt)
            # AIMessage对象需要提取content属性获取字符串
            content = result.content if hasattr(result, 'content') else str(result)
            info(f"LLM生成完成，响应长度: {len(content)}")
            return content
        except Exception as e:
            error(f"大模型调用失败: {str(e)}")
            return f"大模型调用失败: {str(e)}"
    
    async def generate_async(self, prompt: str, temperature: float = 0.7) -> str:
        """
        异步生成文本（核心方法）
        
        Args:
            prompt: 提示词
            temperature: 生成温度，控制生成文本的随机性
        
        Returns:
            生成的文本
        """
        try:
            info(f"开始异步LLM生成，prompt长度: {len(prompt)}")
            # 使用异步方式调用LLM
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, self.llm.invoke, prompt)
            # AIMessage对象需要提取content属性获取字符串
            content = result.content if hasattr(result, 'content') else str(result)
            info(f"异步LLM生成完成，响应长度: {len(content)}")
            return content
        except Exception as e:
            error(f"异步大模型调用失败: {str(e)}")
            return f"大模型调用失败: {str(e)}"
    
    def generate_stream(self, prompt: str, temperature: float = 0.7) -> Generator[str, None, None]:
        """
        流式生成文本
        
        Args:
            prompt: 提示词
            temperature: 生成温度，控制生成文本的随机性
        
        Yields:
            生成的文本片段
        """
        try:
            info(f"开始LLM流式生成，prompt长度: {len(prompt)}")
            total_length = 0
            # 使用LangChain的LLM流式生成文本
            for chunk in self.llm.stream(prompt):
                # AIMessageChunk对象需要提取content属性获取字符串
                content = chunk.content if hasattr(chunk, 'content') else str(chunk)
                total_length += len(content)
                yield content
            info(f"LLM流式生成完成，总响应长度: {total_length}")
        except Exception as e:
            error(f"大模型流式调用失败: {str(e)}")
            yield f"大模型调用失败: {str(e)}"
    
    async def generate_stream_async(self, prompt: str, temperature: float = 0.7) -> AsyncGenerator[str, None]:
        """
        异步流式生成文本（使用 LangChain 的 astream 方法）
        
        Args:
            prompt: 提示词
            temperature: 生成温度，控制生成文本的随机性
        
        Yields:
            生成的文本片段（逐token）
        """
        total_length = 0
        try:
            info(f"开始异步LLM流式生成，prompt长度: {len(prompt)}")
            
            # 使用 LangChain 的 astream 方法进行真正的异步流式生成
            async for chunk in self.llm.astream(prompt):
                content = chunk.content if hasattr(chunk, 'content') else str(chunk)
                total_length += len(content)
                yield content
                # 让出事件循环，允许其他任务执行
                await asyncio.sleep(0)
            
            info(f"异步LLM流式生成完成，总响应长度: {total_length}")
        except Exception as e:
            error(f"异步大模型流式调用失败: {str(e)}")
            yield f"大模型调用失败: {str(e)}"

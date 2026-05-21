"""Agent服务模块 - 实现苏格拉底式引导和对话管理"""
import json
from typing import TypedDict, Optional, List, Dict, Any, Generator, AsyncGenerator
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage
from app.services.llm_service import LLMService
from app.services.rag_service import get_rag_service
from app.services.java_api_service import JavaApiService
from app.services.prompts import prompt_templates, prompt_builder
from app.config.settings import settings
from app.utils.logger import logger, info, error, warning


class AgentService:
    """Agent服务 - 实现普通模式和引导模式的独立流程编排"""
    
    def __init__(self):
        self.llm_service = LLMService(settings.LLM_API_KEY)
        self.rag_service = get_rag_service()
        self.java_api_service = JavaApiService()
        
        # 创建两个独立的Graph（非流式版本）
        self.normal_graph = self._build_normal_graph()
        self.guide_graph = self._build_guide_graph()
        
        # 创建流式版本的Graph（用于 graph.astream）
        self.normal_graph_stream = self._build_normal_graph_stream()
        self.guide_graph_stream = self._build_guide_graph_stream()
    
    def _build_knowledge_source(self, knowledge_points: List[Dict]) -> str:
        """构建知识来源字符串，包含文件名和source信息
        
        Args:
            knowledge_points: 知识点列表
            
        Returns:
            格式化的知识来源字符串，格式为 "文件名 (source), 文件名2 (source2), ..."
        """
        source_items = []
        for kp in knowledge_points:
            # 优先使用file_name，其次是title
            file_name = kp.get('file_name', '')
            title = kp.get('title', '')
            source = kp.get('source', '')
            
            # 确定显示的名称：优先file_name，其次是title
            display_name = file_name if file_name else (title if title else '未知来源')
            
            if source:
                source_items.append(f"{display_name} ({source})")
            else:
                source_items.append(display_name)
        return ",".join(source_items)
    
    # === 普通模式状态定义 ===
    class NormalState(TypedDict):
        """普通模式状态定义"""
        user_id: str
        query: str
        history: List[Dict[str, Any]]
        response: str
        knowledge_points: List[Dict[str, Any]]
        knowledge_content: str
        knowledge_source: str
        knowledge_summary: str
    
    # === 引导模式状态定义 ===
    class GuideState(TypedDict):
        """引导模式状态定义"""
        user_id: str
        query: str
        history: List[Dict[str, Any]]
        cached_knowledge: Optional[Dict[str, Any]]
        response: str
        knowledge_points: List[Dict[str, Any]]
        need_rag: bool
    
    # === 构建普通模式Graph ===
    def _build_normal_graph(self) -> StateGraph:
        """构建普通对话模式的LangGraph"""
        graph = StateGraph(self.NormalState)
        
        # 添加节点
        graph.add_node("normal_answer", self._normal_answer)
        
        # 设置入口点
        graph.set_entry_point("normal_answer")
        
        # 添加边
        graph.add_edge("normal_answer", END)
        
        return graph.compile()
    
    # === 普通模式流式节点函数（用于 graph.astream）===
    async def _normal_answer_stream(self, state: NormalState) -> AsyncGenerator[dict, None]:
        """普通问答节点 - 流式版本（异步生成器）"""
        info(f"普通模式处理(流式): {state['query']}")
        
        # 执行异步RAG检索
        knowledge_points = await self.rag_service.search_knowledge_async(
            query=state['query'],
            user_id=state['user_id'],
            top_k=5
        )
        
        # 构建知识库内容和来源
        knowledge_content = "\n".join([
            f"{kp.get('title', '')}\n{kp.get('content', '')}" 
            for kp in knowledge_points
        ])
        knowledge_source = self._build_knowledge_source(knowledge_points)
        
        # 生成AI知识点总结
        knowledge_summary = await self._generate_knowledge_summary_async(
            state['query'], knowledge_points
        )
        
        # 构建prompt
        knowledge_str = prompt_builder.build_knowledge_summary(knowledge_points)
        prompt_template = prompt_templates.normal_answer()
        
        # 将聊天历史转换为 LangChain 消息格式
        history_messages = []
        for msg in state['history']:
            role = msg.get('role', msg.get('sender', '')).lower()
            content = msg.get('content', msg.get('message', ''))
            if role == 'user':
                history_messages.append(HumanMessage(content=content))
            elif role == 'assistant':
                history_messages.append(AIMessage(content=content))
        
        messages = prompt_template.format_messages(
            knowledge_str=knowledge_str, 
            user_input=state['query'],
            chat_history=history_messages
        )
        prompt = "\n".join([f"{msg.type}: {msg.content}" for msg in messages])
        
        # 使用LLM的astream逐token生成
        full_response = ""
        async for chunk in self.llm_service.generate_stream_async(prompt):
            full_response += chunk
            yield {
                **state,
                'response': full_response,
                'knowledge_points': knowledge_points,
                'knowledge_content': knowledge_content,
                'knowledge_source': knowledge_source,
                'knowledge_summary': knowledge_summary,
                '_is_streaming': True
            }
        
        # 最后一次yield完整状态（标记流式结束）
        yield {
            **state,
            'response': full_response,
            'knowledge_points': knowledge_points,
            'knowledge_content': knowledge_content,
            'knowledge_source': knowledge_source,
            'knowledge_summary': knowledge_summary,
            '_is_streaming': False
        }
    
    def _build_normal_graph_stream(self) -> StateGraph:
        """构建普通对话模式的流式LangGraph（用于 graph.astream）"""
        graph = StateGraph(self.NormalState)
        
        # 添加流式节点
        graph.add_node("normal_answer", self._normal_answer_stream)
        
        # 设置入口点
        graph.set_entry_point("normal_answer")
        
        # 添加边
        graph.add_edge("normal_answer", END)
        
        return graph.compile()
    
    # === 构建引导模式Graph ===
    def _build_guide_graph(self) -> StateGraph:
        """构建引导模式的LangGraph"""
        graph = StateGraph(self.GuideState)
        
        # 添加节点
        graph.add_node("route_by_cache", self._route_by_cache)
        graph.add_node("guide_with_rag", self._guide_with_rag)
        graph.add_node("guide_with_cache", self._guide_with_cache)
        
        # 设置入口点为路由节点
        graph.set_entry_point("route_by_cache")
        
        # 添加条件边
        graph.add_conditional_edges(
            "route_by_cache",
            lambda state: "with_rag" if state['need_rag'] else "with_cache",
            {
                "with_rag": "guide_with_rag",
                "with_cache": "guide_with_cache"
            }
        )
        
        # 所有路径直接结束
        graph.add_edge("guide_with_rag", END)
        graph.add_edge("guide_with_cache", END)
        
        return graph.compile()
    
    def _route_by_cache(self, state: GuideState) -> GuideState:
        """路由节点：根据是否有缓存决定执行路径"""
        # 如果 cached_knowledge 为空或不存在，则需要执行RAG
        need_rag = not state.get('cached_knowledge') or not any(state['cached_knowledge'].values())
        return {**state, 'need_rag': need_rag}
    
    # === 普通模式节点函数 ===
    def _normal_answer(self, state: NormalState) -> NormalState:
        """普通问答节点 - 执行RAG检索并生成回答"""
        info(f"普通模式处理: {state['query']}")
        
        # 执行RAG检索
        knowledge_points = self.rag_service.search_knowledge(
            query=state['query'],
            user_id=state['user_id'],
            top_k=5
        )
        
        # 构建知识库内容和来源
        knowledge_content = "\n".join([
            f"{kp.get('title', '')}\n{kp.get('content', '')}" 
            for kp in knowledge_points
        ])
        knowledge_source = self._build_knowledge_source(knowledge_points)
        
        # 生成AI知识点总结
        knowledge_summary = self._generate_knowledge_summary(
            state['query'], knowledge_points
        )
        
        # 生成回答
        response = self._generate_normal_response(
            user_input=state['query'],
            knowledge_points=knowledge_points,
            history=state['history']
        )
        
        return {
            **state,
            'response': response,
            'knowledge_points': knowledge_points,
            'knowledge_content': knowledge_content,
            'knowledge_source': knowledge_source,
            'knowledge_summary': knowledge_summary
        }
    
    async def _normal_answer_async(self, state: NormalState) -> NormalState:
        """异步普通问答节点 - 执行RAG检索并生成回答"""
        info(f"异步普通模式处理: {state['query']}")
        
        # 执行异步RAG检索
        knowledge_points = await self.rag_service.search_knowledge_async(
            query=state['query'],
            user_id=state['user_id'],
            top_k=5
        )
        
        # 构建知识库内容和来源
        knowledge_content = "\n".join([
            f"{kp.get('title', '')}\n{kp.get('content', '')}" 
            for kp in knowledge_points
        ])
        knowledge_source = self._build_knowledge_source(knowledge_points)
        
        # 生成AI知识点总结
        knowledge_summary = await self._generate_knowledge_summary_async(
            state['query'], knowledge_points
        )
        
        # 生成回答（异步）
        response = await self._generate_normal_response_async(
            user_input=state['query'],
            knowledge_points=knowledge_points,
            history=state['history']
        )
        
        return {
            **state,
            'response': response,
            'knowledge_points': knowledge_points,
            'knowledge_content': knowledge_content,
            'knowledge_source': knowledge_source,
            'knowledge_summary': knowledge_summary
        }
    
    # === 引导模式节点函数 ===
    def _guide_with_rag(self, state: GuideState) -> GuideState:
        """引导模式 - 执行RAG并生成缓存内容"""
        info(f"引导模式执行RAG: {state['query']}")
        
        # 执行唯一一次RAG检索
        knowledge_points = self.rag_service.search_knowledge(
            query=state['query'],
            user_id=state['user_id'],
            top_k=5
        )
        
        # 构建完整的缓存数据结构
        knowledge_content = "\n".join([
            f"{kp.get('title', '')}\n{kp.get('content', '')}" 
            for kp in knowledge_points
        ])
        # 使用_build_knowledge_source构建详细的知识来源（包含文件名和source信息）
        knowledge_source = self._build_knowledge_source(knowledge_points)
        
        # 生成AI知识点总结
        knowledge_summary = self._generate_knowledge_summary(
            state['query'], knowledge_points
        )
        
        # 构建详细的元数据信息
        detailed_metadata = []
        for kp in knowledge_points:
            detailed_metadata.append({
                'knowledge_id': kp.get('knowledge_id', ''),
                'title': kp.get('title', ''),
                'file_name': kp.get('file_name', ''),
                'chapter': kp.get('chapter', ''),
                'difficulty': kp.get('difficulty', ''),
                'source': kp.get('source', ''),
                'score': kp.get('score', 0.0),
                'tags': kp.get('tags', []),
                'content': kp.get('content', '')[:200]  # 简短内容预览
            })
        
        # 从知识点获取标题（优先使用file_name，其次是title）
        source_title = ''
        if knowledge_points:
            source_title = knowledge_points[0].get('file_name', '') or knowledge_points[0].get('title', '')
        
        cached_knowledge = {
            'original_question': state['query'],
            'knowledge_content': knowledge_content,
            'knowledge_source': knowledge_source,
            'knowledge_summary': knowledge_summary,
            # 详细元数据字段
            'chapter': knowledge_points[0].get('chapter', '') if knowledge_points else '',
            'difficulty': knowledge_points[0].get('difficulty', '') if knowledge_points else '',
            'file_name': source_title,  # 使用文件名或标题
            'knowledge_id': knowledge_points[0].get('knowledge_id', '') if knowledge_points else '',
            'match_score': knowledge_points[0].get('score', 0.0) if knowledge_points else 0.0,
            'metadata_json': json.dumps(detailed_metadata, ensure_ascii=False),
            # 表中已有的字段
            'error_context': state.get('error_context', state['query']),  # 错误上下文（默认使用用户问题）
            'tags': ','.join(knowledge_points[0].get('tags', [])) if knowledge_points else '',  # 标签（逗号分隔）
            'related_knowledge': knowledge_content,  # 相关知识（使用知识点内容）
            'answer_analysis': knowledge_summary,  # 答案分析（使用AI总结）
            'type': knowledge_points[0].get('type', knowledge_points[0].get('difficulty', 'other')) if knowledge_points else 'other'  # 题目类型（优先从type获取，其次用difficulty）
        }
        
        # 生成第一个引导问题
        response = self._generate_guiding_question(
            user_input=state['query'],
            knowledge=knowledge_content
        )
        
        return {
            **state,
            'response': response,
            'knowledge_points': knowledge_points,
            'cached_knowledge': cached_knowledge
        }
    
    async def _guide_with_rag_stream(self, state: GuideState) -> AsyncGenerator[dict, None]:
        """引导模式 - 流式版本，执行RAG"""
        info(f"引导模式执行RAG(流式): {state['query']}")
        
        # 执行异步RAG检索
        knowledge_points = await self.rag_service.search_knowledge_async(
            query=state['query'],
            user_id=state['user_id'],
            top_k=5
        )
        
        # 构建完整的缓存数据结构
        knowledge_content = "\n".join([
            f"{kp.get('title', '')}\n{kp.get('content', '')}" 
            for kp in knowledge_points
        ])
        # 使用_build_knowledge_source构建详细的知识来源（包含文件名和source信息）
        knowledge_source = self._build_knowledge_source(knowledge_points)
        
        # 生成AI知识点总结
        knowledge_summary = await self._generate_knowledge_summary_async(
            state['query'], knowledge_points
        )
        
        # 构建详细的元数据信息
        detailed_metadata = []
        for kp in knowledge_points:
            detailed_metadata.append({
                'knowledge_id': kp.get('knowledge_id', ''),
                'title': kp.get('title', ''),
                'file_name': kp.get('file_name', ''),
                'chapter': kp.get('chapter', ''),
                'difficulty': kp.get('difficulty', ''),
                'source': kp.get('source', ''),
                'score': kp.get('score', 0.0),
                'tags': kp.get('tags', []),
                'content': kp.get('content', '')[:200]  # 简短内容预览
            })
        
        # 从知识点获取标题（优先使用file_name，其次是title）
        source_title = ''
        if knowledge_points:
            source_title = knowledge_points[0].get('file_name', '') or knowledge_points[0].get('title', '')
        
        cached_knowledge = {
            'original_question': state['query'],
            'knowledge_content': knowledge_content,
            'knowledge_source': knowledge_source,
            'knowledge_summary': knowledge_summary,
            # 详细元数据字段
            'chapter': knowledge_points[0].get('chapter', '') if knowledge_points else '',
            'difficulty': knowledge_points[0].get('difficulty', '') if knowledge_points else '',
            'file_name': source_title,  # 使用文件名或标题
            'knowledge_id': knowledge_points[0].get('knowledge_id', '') if knowledge_points else '',
            'match_score': knowledge_points[0].get('score', 0.0) if knowledge_points else 0.0,
            'metadata_json': json.dumps(detailed_metadata, ensure_ascii=False),
            # 表中已有的字段
            'error_context': state.get('error_context', state['query']),  # 错误上下文（默认使用用户问题）
            'tags': ','.join(knowledge_points[0].get('tags', [])) if knowledge_points else '',  # 标签（逗号分隔）
            'related_knowledge': knowledge_content,  # 相关知识（使用知识点内容）
            'answer_analysis': knowledge_summary,  # 答案分析（使用AI总结）
            'type': knowledge_points[0].get('type', knowledge_points[0].get('difficulty', 'other')) if knowledge_points else 'other'  # 题目类型（优先从type获取，其次用difficulty）
        }
        
        # 构建prompt
        prompt_template = prompt_templates.guiding_first_question()
        prompt = prompt_template.format(user_input=state['query'], knowledge=knowledge_content)
        
        # 使用LLM的astream逐token生成
        full_response = ""
        async for chunk in self.llm_service.generate_stream_async(prompt):
            full_response += chunk
            yield {
                **state,
                'response': full_response,
                'knowledge_points': knowledge_points,
                'cached_knowledge': cached_knowledge,
                '_is_streaming': True
            }
        
        # 最后一次yield完整状态
        yield {
            **state,
            'response': full_response,
            'knowledge_points': knowledge_points,
            'cached_knowledge': cached_knowledge,
            '_is_streaming': False
        }
    
    def _guide_with_cache(self, state: GuideState) -> GuideState:
        """引导模式 - 使用缓存内容"""
        info(f"引导模式使用缓存: {state['query']}")
        
        cached_knowledge = state.get('cached_knowledge', {})
        knowledge_content = cached_knowledge.get('knowledgeContent', '')
        
        # 使用缓存的知识点生成下一个问题
        response = self._generate_next_question(
            user_response=state['query'],
            cache_knowledge=knowledge_content,
            history=state['history']
        )
        
        return {
            **state,
            'response': response,
            'cached_knowledge': cached_knowledge
        }
    
    async def _guide_with_cache_stream(self, state: GuideState) -> AsyncGenerator[dict, None]:
        """引导模式 - 流式版本，使用缓存"""
        info(f"引导模式使用缓存(流式): {state['query']}")
        
        cached_knowledge = state.get('cached_knowledge', {})
        knowledge_content = cached_knowledge.get('knowledgeContent', '')
        
        # 构建prompt
        history_messages = prompt_builder.build_chat_history_messages(state['history'])
        prompt_template = prompt_templates.guiding_next_question()
        prompt = prompt_template.format(
            chat_history=history_messages,
            user_response=state['query'],
            cache_knowledge=knowledge_content
        )
        
        # 使用LLM的astream逐token生成
        full_response = ""
        async for chunk in self.llm_service.generate_stream_async(prompt):
            full_response += chunk
            yield {
                **state,
                'response': full_response,
                'cached_knowledge': cached_knowledge,
                '_is_streaming': True
            }
        
        # 最后一次yield完整状态
        yield {
            **state,
            'response': full_response,
            'cached_knowledge': cached_knowledge,
            '_is_streaming': False
        }
    
    def _build_guide_graph_stream(self) -> StateGraph:
        """构建引导模式的流式LangGraph"""
        graph = StateGraph(self.GuideState)
        
        # 添加流式节点
        graph.add_node("route_by_cache", self._route_by_cache)
        graph.add_node("guide_with_rag", self._guide_with_rag_stream)
        graph.add_node("guide_with_cache", self._guide_with_cache_stream)
        
        # 设置入口点
        graph.set_entry_point("route_by_cache")
        
        # 添加条件边
        graph.add_conditional_edges(
            "route_by_cache",
            lambda state: "with_rag" if state['need_rag'] else "with_cache",
            {
                "with_rag": "guide_with_rag",
                "with_cache": "guide_with_cache"
            }
        )
        
        # 所有路径直接结束
        graph.add_edge("guide_with_rag", END)
        graph.add_edge("guide_with_cache", END)
        
        return graph.compile()
    
    # === 辅助方法 ===
    def _generate_normal_response(self, user_input: str, knowledge_points: List[Dict], 
                                  history: List[Dict]) -> str:
        """生成普通模式的回答"""
        knowledge_str = prompt_builder.build_knowledge_summary(knowledge_points)
        prompt_template = prompt_templates.normal_answer()
        
        history_messages = self._convert_history_messages(history)
        
        messages = prompt_template.format_messages(
            knowledge_str=knowledge_str, 
            user_input=user_input,
            chat_history=history_messages
        )
        prompt = "\n".join([f"{msg.type}: {msg.content}" for msg in messages])
        
        return self.llm_service.generate(prompt)
    
    async def _generate_normal_response_async(self, user_input: str, knowledge_points: List[Dict], 
                                              history: List[Dict]) -> str:
        """异步生成普通模式的回答"""
        knowledge_str = prompt_builder.build_knowledge_summary(knowledge_points)
        prompt_template = prompt_templates.normal_answer()
        
        history_messages = self._convert_history_messages(history)
        
        messages = prompt_template.format_messages(
            knowledge_str=knowledge_str, 
            user_input=user_input,
            chat_history=history_messages
        )
        prompt = "\n".join([f"{msg.type}: {msg.content}" for msg in messages])
        
        return await self.llm_service.generate_async(prompt)
    
    def _generate_guiding_question(self, user_input: str, knowledge: str) -> str:
        """生成第一个引导问题"""
        prompt_template = prompt_templates.guiding_first_question()
        prompt = prompt_template.format(user_input=user_input, knowledge=knowledge)
        return self.llm_service.generate(prompt)
    
    async def _generate_guiding_question_async(self, user_input: str, knowledge: str) -> str:
        """异步生成第一个引导问题"""
        prompt_template = prompt_templates.guiding_first_question()
        prompt = prompt_template.format(user_input=user_input, knowledge=knowledge)
        return await self.llm_service.generate_async(prompt)
    
    def _generate_next_question(self, user_response: str, cache_knowledge: str, 
                               history: List[Dict]) -> str:
        """生成下一个递进的引导问题"""
        history_messages = prompt_builder.build_chat_history_messages(history)
        prompt_template = prompt_templates.guiding_next_question()
        prompt = prompt_template.format(
            chat_history=history_messages,
            user_response=user_response,
            cache_knowledge=cache_knowledge
        )
        return self.llm_service.generate(prompt)
    
    async def _generate_next_question_async(self, user_response: str, cache_knowledge: str, 
                                            history: List[Dict]) -> str:
        """异步生成下一个递进的引导问题"""
        history_messages = prompt_builder.build_chat_history_messages(history)
        prompt_template = prompt_templates.guiding_next_question()
        prompt = prompt_template.format(
            chat_history=history_messages,
            user_response=user_response,
            cache_knowledge=cache_knowledge
        )
        return await self.llm_service.generate_async(prompt)
    
    def _generate_knowledge_summary(self, query: str, knowledge_points: List[Dict]) -> str:
        """生成AI知识点总结"""
        knowledge_str = prompt_builder.build_knowledge_summary(knowledge_points)
        prompt = f"请根据以下用户提问和相关知识点，生成一个简洁的知识点总结：\n\n用户提问：{query}\n\n相关知识点：\n{knowledge_str}"
        return self.llm_service.generate(prompt)
    
    async def _generate_knowledge_summary_async(self, query: str, knowledge_points: List[Dict]) -> str:
        """异步生成AI知识点总结"""
        knowledge_str = prompt_builder.build_knowledge_summary(knowledge_points)
        prompt = f"请根据以下用户提问和相关知识点，生成一个简洁的知识点总结：\n\n用户提问：{query}\n\n相关知识点：\n{knowledge_str}"
        return await self.llm_service.generate_async(prompt)
    
    def _convert_history_messages(self, history: List[Dict]) -> List:
        """将历史消息转换为LangChain格式"""
        messages = []
        for msg in history:
            role = msg.get('role', msg.get('sender', '')).lower()
            content = msg.get('content', msg.get('message', ''))
            if role == 'user':
                messages.append(HumanMessage(content=content))
            elif role == 'assistant':
                messages.append(AIMessage(content=content))
        return messages
    
    def _validate_chat_history(self, data) -> List[Dict]:
        """验证并清洗对话历史数据"""
        result = []
        if isinstance(data, list):
            for item in data:
                if isinstance(item, dict):
                    if 'role' in item and 'content' in item:
                        result.append(item)
                    elif 'sender' in item and 'message' in item:
                        result.append({
                            'role': item['sender'],
                            'content': item['message']
                        })
                elif isinstance(item, str):
                    try:
                        parsed = json.loads(item)
                        if isinstance(parsed, dict):
                            if 'role' in parsed and 'content' in parsed:
                                result.append(parsed)
                            elif 'sender' in parsed and 'message' in parsed:
                                result.append({
                                    'role': parsed['sender'],
                                    'content': parsed['message']
                                })
                    except:
                        continue
        return result
    
    def _fetch_chat_history(self, session_id: str) -> List[Dict]:
        """从Java后端获取对话历史"""
        try:
            info(f"开始获取聊天历史: session_id={session_id}")
            messages = self.java_api_service.get_conversations(session_id)
            data = messages.get("data", {}) if messages else {}
            message_list = data.get("messages", [])
            validated_history = self._validate_chat_history(message_list)
            
            max_history_rounds = 4
            max_history_messages = max_history_rounds * 2
            if len(validated_history) > max_history_messages:
                validated_history = validated_history[-max_history_messages:]
            
            return validated_history
        except Exception as e:
            error(f"获取聊天历史失败: {str(e)}")
            return []
    
    async def _fetch_chat_history_async(self, session_id: str) -> List[Dict]:
        """从Java后端获取对话历史（异步）"""
        try:
            info(f"开始异步获取聊天历史: session_id={session_id}")
            messages = await self.java_api_service.get_conversations_async(session_id)
            data = messages.get("data", {}) if messages else {}
            message_list = data.get("messages", [])
            validated_history = self._validate_chat_history(message_list)
            
            max_history_rounds = 4
            max_history_messages = max_history_rounds * 2
            if len(validated_history) > max_history_messages:
                validated_history = validated_history[-max_history_messages:]
            
            return validated_history
        except Exception as e:
            error(f"异步获取聊天历史失败: {str(e)}")
            return []
    
    def _save_messages(self, session_id: str, user_id: str, user_msg: str, ai_msg: str):
        """保存消息到Java后端"""
        try:
            messages = [
                {"content": user_msg, "role": "user"},
                {"content": ai_msg, "role": "agent"}
            ]
            self.java_api_service.create_conversation({
                "user_id": user_id,
                "session_id": session_id,
                "messages": messages
            })
        except Exception as e:
            error(f"保存消息失败: {str(e)}")
    
    async def _save_messages_async(self, session_id: str, user_id: str, user_msg: str, ai_msg: str):
        """保存消息到Java后端（异步）"""
        try:
            messages = [
                {"content": user_msg, "role": "user"},
                {"content": ai_msg, "role": "agent"}
            ]
            await self.java_api_service.create_conversation_async({
                "user_id": user_id,
                "session_id": session_id,
                "messages": messages
            })
        except Exception as e:
            error(f"异步保存消息失败: {str(e)}")
    
    # === 对外接口 - 统一聊天 ===
    async def chat(self, user_id: str, session_id: str, mode: str, query: str, 
                  history: Optional[List[Dict]] = None, 
                  cached_knowledge: Optional[Dict] = None) -> Dict[str, Any]:
        """统一聊天接口 - 根据模式选择处理方式"""
        info(f"聊天请求: user_id={user_id}, session_id={session_id}, mode={mode}")
        
        # 从Java后端获取对话历史（如果没有提供）
        if not history:
            history = await self._fetch_chat_history_async(session_id)
        
        if mode == 'normal':
            return await self._chat_normal(user_id, session_id, query, history)
        elif mode == 'guide':
            return await self._chat_guide(user_id, session_id, query, history, cached_knowledge)
        else:
            return {
                'response': f"不支持的模式: {mode}",
                'session_id': session_id,
                'mode': mode
            }
    
    async def _chat_normal(self, user_id: str, session_id: str, query: str, 
                          history: List[Dict]) -> Dict[str, Any]:
        """处理普通模式聊天"""
        try:
            initial_state: self.NormalState = {
                'user_id': user_id,
                'query': query,
                'history': history or [],
                'response': '',
                'knowledge_points': [],
                'knowledge_content': '',
                'knowledge_source': '',
                'knowledge_summary': ''
            }
            
            result = await self.normal_graph.ainvoke(initial_state)
            
            # 保存聊天消息
            await self._save_messages_async(session_id, user_id, query, result['response'])
            
            return {
                'response': result['response'],
                'session_id': session_id,
                'mode': 'normal'
            }
        except Exception as e:
            error(f"普通模式处理失败: {str(e)}")
            return {
                'response': f"处理失败: {str(e)}",
                'session_id': session_id,
                'mode': 'normal'
            }
    
    async def _chat_guide(self, user_id: str, session_id: str, query: str, 
                         history: List[Dict], cached_knowledge: Optional[Dict]) -> Dict[str, Any]:
        """处理引导模式聊天"""
        try:
            initial_state: self.GuideState = {
                'user_id': user_id,
                'query': query,
                'history': history or [],
                'cached_knowledge': cached_knowledge,
                'response': '',
                'knowledge_points': [],
                'need_rag': False
            }
            
            result = await self.guide_graph.ainvoke(initial_state)
            
            # 保存聊天消息
            await self._save_messages_async(session_id, user_id, query, result['response'])
            
            return {
                'response': result['response'],
                'session_id': session_id,
                'mode': 'guide',
                'cached_knowledge': result.get('cached_knowledge')
            }
        except Exception as e:
            error(f"引导模式处理失败: {str(e)}")
            return {
                'response': f"处理失败: {str(e)}",
                'session_id': session_id,
                'mode': 'guide'
            }
    
    # === 流式对外接口 ===
    async def chat_stream(self, user_id: str, session_id: str, mode: str, query: str, 
                         history: Optional[List[Dict]] = None, 
                         cached_knowledge: Optional[Dict] = None) -> AsyncGenerator[Dict, None]:
        """统一流式聊天接口"""
        info(f"流式聊天请求: user_id={user_id}, session_id={session_id}, mode={mode}")
        
        # 从Java后端获取对话历史（如果没有提供）
        if not history:
            history = await self._fetch_chat_history_async(session_id)
        
        if mode == 'normal':
            async for chunk in self._chat_normal_stream(user_id, session_id, query, history):
                yield chunk
        elif mode == 'guide':
            async for chunk in self._chat_guide_stream(user_id, session_id, query, history, cached_knowledge):
                yield chunk
        else:
            yield {
                'type': 'error',
                'data': f"不支持的模式: {mode}"
            }
    
    async def _chat_normal_stream(self, user_id: str, session_id: str, query: str, 
                                 history: List[Dict]) -> AsyncGenerator[Dict, None]:
        """普通模式流式处理 - 使用astream_events实现真正的流式输出"""
        try:
            info(f"=== 普通模式流式处理开始 ===")
            info(f"用户ID: {user_id}, 会话ID: {session_id}")
            info(f"用户提问: {query[:50]}..." if len(query) > 50 else f"用户提问: {query}")
            
            initial_state: self.NormalState = {
                'user_id': user_id,
                'query': query,
                'history': history or [],
                'response': '',
                'knowledge_points': [],
                'knowledge_content': '',
                'knowledge_source': '',
                'knowledge_summary': ''
            }
            
            full_response = ""
            chunk_count = 0
            # 跟踪Graph输出中的知识元数据
            final_knowledge_points = []
            final_knowledge_source = ""
            final_knowledge_content = ""
            final_knowledge_summary = ""

            # 使用astream_events获取细粒度事件
            async for event in self.normal_graph_stream.astream_events(initial_state, version="v1"):
                event_type = event.get("event")
                info(f"收到事件类型: {event_type}")

                # 处理LLM流式输出事件
                if event_type == "on_chat_model_stream":
                    data = event.get("data")
                    info(f"on_chat_model_stream数据类型: {type(data).__name__}")
                    info(f"on_chat_model_stream数据内容: {str(data)[:100]}")

                    # 提取token - 支持多种数据结构
                    token = ""
                    if data is not None:
                        # 情况1: dict类型，包含chunk键（LangGraph标准格式）
                        if isinstance(data, dict) and 'chunk' in data:
                            chunk = data['chunk']
                            # chunk可能是AIMessageChunk对象或dict
                            if hasattr(chunk, 'content') and chunk.content:
                                token = str(chunk.content)
                            elif isinstance(chunk, dict) and chunk.get('content'):
                                token = str(chunk['content'])
                        # 情况2: AIMessageChunk对象
                        elif hasattr(data, 'content') and data.content:
                            token = str(data.content)
                        # 情况3: dict类型，直接包含content
                        elif isinstance(data, dict):
                            if 'content' in data and data['content']:
                                token = str(data['content'])
                            elif 'message' in data and isinstance(data['message'], dict):
                                token = str(data['message'].get('content', ''))
                        # 情况4: 直接是字符串
                        elif isinstance(data, str):
                            token = data

                    # 去除首尾空格，避免chunk之间出现多余空格
                    token = token.strip()

                    if token:
                        full_response += token
                        chunk_count += 1
                        info(f"发送流式token #{chunk_count}, 长度: {len(token)}, 内容: {token[:20]}...")
                        yield {
                            'type': 'message',
                            'data': token
                        }
                    else:
                        info(f"未能提取到token，跳过")

                # 处理节点完成事件，提取知识元数据
                elif event_type == "node_end":
                    node_name = event.get("name")
                    info(f"节点完成: {node_name}")
                    if node_name == "normal_answer":
                        output = event.get("output", {})
                        full_response = output.get("response", full_response)
                        final_knowledge_points = output.get("knowledge_points", [])
                        final_knowledge_source = output.get("knowledge_source", "")
                        final_knowledge_content = output.get("knowledge_content", "")
                        final_knowledge_summary = output.get("knowledge_summary", "")

            # 流式结束，保存消息和错题
            info(f"=== 普通模式流式处理结束 ===")
            info(f"完整响应长度: {len(full_response)}")

            await self._save_messages_async(session_id, user_id, query, full_response)
            info("消息保存成功")

            end_data = {
                'type': 'end',
                'status': 'completed',
                'knowledge_source': final_knowledge_source,
                'knowledge_content': final_knowledge_content,
                'knowledge_summary': final_knowledge_summary
            }
            yield end_data
            
        except Exception as e:
            error(f"普通模式流式处理失败: {str(e)}")
            yield {
                'type': 'error',
                'data': f"处理失败: {str(e)}"
            }
    
    async def _chat_guide_stream(self, user_id: str, session_id: str, query: str, 
                                history: List[Dict], cached_knowledge: Optional[Dict]) -> AsyncGenerator[Dict, None]:
        """引导模式流式处理 - 先同步获取缓存，再流式输出"""
        try:
            info(f"=== 引导模式流式处理开始 ===")
            info(f"用户ID: {user_id}, 会话ID: {session_id}")
            info(f"用户提问: {query[:50]}..." if len(query) > 50 else f"用户提问: {query}")
            info(f"缓存类型: {type(cached_knowledge).__name__}")
            info(f"缓存值: {cached_knowledge}")
            info(f"缓存是否为None: {cached_knowledge is None}")
            if cached_knowledge:
                info(f"缓存键: {list(cached_knowledge.keys())}")
                info(f"缓存值详情:")
                for k, v in cached_knowledge.items():
                    info(f"  {k}: {type(v).__name__} = '{str(v)[:50]}...'")
                info(f"缓存有有效值: {any(cached_knowledge.values())}")
            info(f"历史消息数量: {len(history) if history else 0}")
            
            full_response = ""
            final_cached_knowledge = cached_knowledge
            
            # 步骤1: 如果没有缓存，先同步执行RAG获取缓存知识
            if not cached_knowledge or not any(cached_knowledge.values()):
                info("=== 执行同步RAG获取缓存知识 ===")
                
                # 执行异步RAG检索
                knowledge_points = await self.rag_service.search_knowledge_async(
                    query=query,
                    user_id=user_id,
                    top_k=5
                )
                
                # 构建完整的缓存数据结构
                knowledge_content = "\n".join([
                    f"{kp.get('title', '')}\n{kp.get('content', '')}" 
                    for kp in knowledge_points
                ])
                knowledge_source = self._build_knowledge_source(knowledge_points)
                
                # 生成AI知识点总结
                knowledge_summary = await self._generate_knowledge_summary_async(
                    query, knowledge_points
                )
                
                # 构建缓存知识（使用驼峰命名，与Java后端保持一致）
                # 从知识点获取标题（优先使用file_name，其次是title）
                source_title = ''
                if knowledge_points:
                    source_title = knowledge_points[0].get('file_name', '') or knowledge_points[0].get('title', '')

                final_cached_knowledge = {
                    'originalQuestion': query,
                    'knowledgeContent': knowledge_content,
                    'knowledgeSource': knowledge_source,
                    'knowledgeSummary': knowledge_summary,
                    # 详细元数据字段（Java后端 saveFromCache 需要）
                    'chapter': knowledge_points[0].get('chapter', '') if knowledge_points else '',
                    'difficulty': knowledge_points[0].get('difficulty', '') if knowledge_points else '',
                    'file_name': source_title,
                    'knowledge_id': knowledge_points[0].get('knowledge_id', '') if knowledge_points else '',
                    'match_score': knowledge_points[0].get('score', 0.0) if knowledge_points else 0.0,
                    'metadata_json': json.dumps([{
                        'knowledge_id': kp.get('knowledge_id', ''),
                        'title': kp.get('title', ''),
                        'file_name': kp.get('file_name', ''),
                        'chapter': kp.get('chapter', ''),
                        'difficulty': kp.get('difficulty', ''),
                        'source': kp.get('source', ''),
                        'score': kp.get('score', 0.0),
                        'tags': kp.get('tags', []),
                        'content': kp.get('content', '')[:200]
                    } for kp in knowledge_points], ensure_ascii=False),
                    'error_context': query,
                    'tags': ','.join(knowledge_points[0].get('tags', [])) if knowledge_points else '',
                    'related_knowledge': knowledge_content,
                    'answer_analysis': knowledge_summary,
                    'type': knowledge_points[0].get('type', knowledge_points[0].get('difficulty', 'other')) if knowledge_points else 'other'
                }
                
                info(f"=== 同步RAG完成，缓存知识包含: {list(final_cached_knowledge.keys())} ===")
                
                # 构建第一个引导问题的prompt
                prompt_template = prompt_templates.guiding_first_question()
                prompt = prompt_template.format(user_input=query, knowledge=knowledge_content)
            else:
                info("=== 使用已有缓存，构建后续问题prompt ===")
                
                # 使用缓存的知识点生成下一个问题（注意：缓存使用驼峰命名）
                knowledge_content = cached_knowledge.get('knowledgeContent', '')
                history_messages = prompt_builder.build_chat_history_messages(history or [])
                prompt_template = prompt_templates.guiding_next_question()
                prompt = prompt_template.format(
                    chat_history=history_messages,
                    user_response=query,
                    cache_knowledge=knowledge_content
                )
            
            # 步骤2: 进行流式输出
            info("=== 开始流式输出 ===")
            chunk_count = 0
            
            async for chunk in self.llm_service.generate_stream_async(prompt):
                chunk = chunk.strip()
                if chunk:
                    full_response += chunk
                    chunk_count += 1
                    info(f"发送流式token #{chunk_count}, 长度: {len(chunk)}")
                    yield {
                        'type': 'message',
                        'data': chunk
                    }
            
            info(f"=== 流式输出完成，总长度: {len(full_response)} ===")
            
            # 流式结束，保存消息
            info(f"=== 引导模式流式处理结束 ===")
            info(f"完整响应长度: {len(full_response)}")
            
            info(f"开始保存消息到Java后端...")
            await self._save_messages_async(session_id, user_id, query, full_response)
            info(f"消息保存成功")
            
            result = {
                'type': 'end',
                'status': 'guiding'  # 添加学习状态，告知前端当前处于引导中状态
            }
            if final_cached_knowledge:
                info(f"生成缓存知识: {list(final_cached_knowledge.keys())}")
                result['cached_knowledge'] = final_cached_knowledge
            yield result
            
        except Exception as e:
            error(f"引导模式流式处理失败: {str(e)}")
            yield {
                'type': 'error',
                'data': f"处理失败: {str(e)}"
            }


# 全局Agent服务实例
agent_service: Optional[AgentService] = None


def get_agent_service() -> AgentService:
    """获取Agent服务实例"""
    global agent_service
    
    if agent_service is None:
        agent_service = AgentService()
    
    return agent_service

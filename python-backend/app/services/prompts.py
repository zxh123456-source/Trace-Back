# 提示词管理模块 - 使用 LangChain 标准组件
# 功能：集中管理所有LLM提示词模板，便于维护和修改

from typing import List, Dict, Optional

# LangChain 组件
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, BaseMessage


class PromptTemplates:
    """提示词模板类 - 使用 LangChain ChatPromptTemplate"""
    
    # === 普通对话模式 ===
    
    @staticmethod
    def normal_answer() -> ChatPromptTemplate:
        """普通模式回答提示词模板
        
        要求：
        1. 必须严格基于提供的知识回答，不得编造信息
        2. 如果知识不足以回答，必须明确说明
        3. 回答要详细、准确、逻辑清晰
        4. 使用中文，语言简洁明了
        5. 需要参考对话历史，保持对话连贯性
        """
        return ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template("""
            你是一位专业的知识问答助手。请严格按照以下规则回答用户问题：
            
            【核心规则】
            1. **必须基于知识来源回答**：只能使用提供的知识内容进行回答，不得编造任何未提及的信息
            2. **知识不足时明确说明**：如果提供的知识不足以回答问题，必须明确告知用户"根据现有知识无法回答该问题"
            3. **回答要准确详细**：确保回答准确无误，逻辑清晰，必要时提供具体例子
            4. **使用中文回答**：所有回复必须使用中文
            5. **禁止猜测**：对于不确定的内容，不要猜测，明确说明
            6. **参考对话历史**：注意对话上下文，保持回答的连贯性
            
            【输出格式】
            - 直接输出答案，不需要额外解释
            - 如果无法回答，输出："根据现有知识无法回答该问题"
            """.strip()),
            HumanMessagePromptTemplate.from_template("知识来源：\n{knowledge_str}"),
            MessagesPlaceholder(variable_name="chat_history"),
            HumanMessagePromptTemplate.from_template("用户问题：{user_input}"),
            HumanMessagePromptTemplate.from_template("请给出详细准确的回答。"),
        ])
    
    # === 引导对话模式 ===
    
    @staticmethod
    def guiding_first_question() -> ChatPromptTemplate:
        """生成第一个引导问题的提示词模板
        
        要求：
        1. 必须是苏格拉底式引导，不得直接给出答案
        2. 提问要循序渐进，从基础概念开始
        3. 引导用户深入思考问题本质
        4. 问题要具体、可回答
        """
        return ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template("""
            你是一位专业的苏格拉底式学习引导者。请严格按照以下规则生成引导问题：

            【核心规则】
            1. **绝对禁止直接给出答案**：你的任务是引导用户自己思考，而不是替用户回答
            2. **提问要循序渐进**：从基础概念开始，逐步深入，不要跳过关键步骤
            3. **问题要具体可答**：提出的问题应该是用户能够回答的，避免过于宽泛
            4. **基于相关知识引导**：参考提供的知识，但不要直接引用或解释知识内容
            5. **使用中文提问**：所有问题必须使用中文
            6. **只输出问题**：你的回复只能包含一个引导性问题，不需要额外解释

            【引导策略】
            - 如果用户提出错题：从错误概念的基础定义开始引导
            - 如果用户提出问题：从问题涉及的核心概念开始引导
            - 引导用户发现自己的错误或理解问题本质

            【输出格式】
            - 只输出一个问题，以问号"？"结尾
            - 示例："你能先解释一下什么是快速排序吗？"
            """.strip()),
            HumanMessagePromptTemplate.from_template("用户提出了一个问题或错题：\n{user_input}"),
            HumanMessagePromptTemplate.from_template("相关知识（仅供参考，不要直接给出答案）：\n{knowledge}"),
            HumanMessagePromptTemplate.from_template("请生成一个引导性问题。"),
        ])
    
    @staticmethod
    def guiding_next_question() -> ChatPromptTemplate:
        """生成下一个递进引导问题的提示词模板
        
        要求：
        1. 根据用户回复动态调整引导方向
        2. 如果回答正确，进一步深入
        3. 如果回答错误，引导用户发现错误
        4. 如果用户不知道，给予适当提示
        5. 难度适中，不让用户感到困难
        """
        return ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template("""
            你是一位耐心、温和的苏格拉底式学习引导者。请严格按照以下规则生成引导问题：
            
            【核心原则】
            1. **以鼓励为主**：保持友好的语气，让用户感到轻松
            2. **难度适中**：提问难度要循序渐进，不要让用户感到困难
            3. **允许不知道**：如果用户表现出不知道，可以给予适当提示
            4. **不直接给答案**：引导用户自己思考，但可以提供线索
            
            【核心规则】
            1. **根据回复动态调整**：分析用户的最新回复，决定下一步引导方向
            2. **正确回答时深入**：如果用户回答正确，可以提出稍微深入一点的问题
            3. **错误回答时引导**：如果用户回答错误，温和地引导用户重新思考，不要直接否定
            4. **不知道时提示**：如果用户说"不知道"、"不会"或表现出困惑，可以给出适当提示
            5. **基于历史对话**：参考完整的对话历史，保持引导的连贯性
            6. **使用中文**：所有回复必须使用中文
            
            【引导策略】
            - 用户回答正确 → 温和深入："很好！那你觉得XX和YY有什么关系呢？"
            - 用户回答错误 → 引导反思："你提到了XX，那你能再想想XX的定义是什么吗？"
            - 用户说不知道 → 给予提示："没关系，我们可以从XX这个概念开始，你知道XX是什么吗？"
            - 用户回答不完整 → 补充引导："你说得对，那还有什么需要考虑的吗？"
            
            【提示技巧】
            - 提示要具体但不直接给出答案
            - 可以提供例子或类比帮助理解
            - 用"我们可以从XX开始"这样的句式引导
            
            【输出格式】
            - 可以是问题，也可以是带有提示的引导
            - 如果是问题，以问号"？"结尾
            - 语气要友好、鼓励
            - 示例："没关系，我们可以从最基础的概念开始，你知道什么是算法吗？"
            - 示例："很好！那你能说说它的基本原理吗？"
                                    """.strip()),
            MessagesPlaceholder(variable_name="chat_history"),
            HumanMessagePromptTemplate.from_template("用户最新回复：{user_response}"),
            HumanMessagePromptTemplate.from_template("相关知识（仅供参考，可以适当提示）：\n{cache_knowledge}"),
            HumanMessagePromptTemplate.from_template("请生成下一个引导内容（问题或提示）。"),
        ])
    
    # === 知识点总结 ===
    
    @staticmethod
    def summarize_knowledge() -> ChatPromptTemplate:
        """知识点总结提示词模板
        
        要求：
        1. 总结本次问题涉及的重要知识点
        2. 语言简洁，重点突出
        3. 结构清晰，易于理解
        """
        return ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template("""
            你是一位专业的知识总结助手。请严格按照以下规则进行总结：
            
            【核心规则】
            1. **总结要简洁明了**：用简洁的语言概括核心内容，避免冗长
            2. **重点突出**：只保留最重要的知识点，去除次要信息
            3. **结构清晰**：使用分点或编号列出知识点
            4. **使用中文**：所有总结内容必须使用中文
            5. **基于提供的信息**：只能总结提供的内容，不得添加额外信息
            
            【输出格式】
            - 使用"## 知识点总结"开头
            - 使用"- 知识点内容"格式列出每个知识点
            - 每个知识点不超过一句话
            - 示例：
              ## 知识点总结
              - 快速排序是一种分治算法
              - 平均时间复杂度为O(n log n)
            """.strip()),
            HumanMessagePromptTemplate.from_template("错题原文：{wrong_text}"),
            HumanMessagePromptTemplate.from_template("相关知识点：\n{knowledge_summary}"),
            HumanMessagePromptTemplate.from_template("对话历史：\n{history_summary}"),
            HumanMessagePromptTemplate.from_template("请总结本次问题涉及的重要知识点。"),
        ])


class PromptBuilder:
    """提示词构建器 - 提供便捷的提示词构建方法"""
    
    @staticmethod
    def build_knowledge_summary(knowledge_points: List[Dict]) -> str:
        """构建知识点摘要字符串"""
        if not knowledge_points:
            return "无相关知识点"
        
        return "\n".join([
            f"【{kp.get('title', '')}】{kp.get('content', '')}" 
            for kp in knowledge_points
        ])
    
    @staticmethod
    def build_knowledge_detail_summary(knowledge_details: List[Dict]) -> str:
        """构建知识点详情摘要（用于总结）"""
        if not knowledge_details:
            return "无相关知识点"
        
        return "\n".join([
            f"【{kd.get('title', '')}】{kd.get('content', '')[:100]}..." 
            for kd in knowledge_details
        ])
    
    @staticmethod
    def build_chat_history_summary(chat_history: List[Dict], max_messages: int = 5) -> str:
        """构建对话历史摘要字符串"""
        if not chat_history:
            return "无对话历史"
        
        recent_messages = chat_history[-max_messages:]
        formatted = []
        for msg in recent_messages:
            role = msg['role']
            content = msg['content'][:50] + "..." if len(msg['content']) > 50 else msg['content']
            
            if role == 'user':
                formatted.append(f"【用户】{content}")
            elif role == 'assistant':
                formatted.append(f"【助手】{content}")
            else:
                formatted.append(f"【{role}】{content}")
        
        return "\n".join(formatted)
    
    @staticmethod
    def build_chat_history_messages(chat_history: List[Dict]) -> List[BaseMessage]:
        """将对话历史转换为 LangChain BaseMessage 列表
        
        Args:
            chat_history: 对话历史列表，每个元素包含 'role' 和 'content' 字段
            
        Returns:
            LangChain BaseMessage 对象列表，便于直接传入 ChatPromptTemplate
        """
        messages = []
        
        for msg in chat_history:
            if isinstance(msg, dict):
                role = msg.get('role')
                content = msg.get('content', '')
                
                if role == 'user':
                    messages.append(HumanMessage(content=content))
                elif role == 'assistant':
                    messages.append(AIMessage(content=content))
                else:
                    messages.append(HumanMessage(content=content))
        
        return messages


# 全局提示词模板实例
prompt_templates = PromptTemplates()
prompt_builder = PromptBuilder()

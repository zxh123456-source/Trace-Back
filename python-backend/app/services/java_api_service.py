import os
from app.utils.logger import logger, info, error, warning
import aiohttp


class JavaApiService:
    def __init__(self, base_url=None):
        self.base_url = base_url or os.getenv("JAVA_BACKEND_URL", "http://localhost:8081/api")
        self.headers = {
            "Content-Type": "application/json"
        }
        info(f"Java API服务初始化完成，基础URL: {self.base_url}")
    
    async def _call_api_async(self, endpoint, method="GET", data=None, timeout=30):
        """异步内部API调用方法"""
        url = f"{self.base_url}{endpoint}"
        try:
            info(f"异步Java API调用: {method} {url}, 数据大小: {len(str(data)) if data else 0} bytes")
            
            async with aiohttp.ClientSession(headers=self.headers) as session:
                if method == "GET":
                    async with session.get(url, params=data, timeout=timeout) as response:
                        response.raise_for_status()
                        result = await response.json()
                elif method == "POST":
                    async with session.post(url, json=data, timeout=timeout) as response:
                        response.raise_for_status()
                        result = await response.json()
                elif method == "PUT":
                    async with session.put(url, json=data, timeout=timeout) as response:
                        response.raise_for_status()
                        result = await response.json()
                elif method == "DELETE":
                    async with session.delete(url, timeout=timeout) as response:
                        response.raise_for_status()
                        result = await response.json()
            
            info(f"异步Java API调用成功: {method} {url}, 状态码: {response.status}")
            return result
        except aiohttp.ClientError as e:
            error(f"异步Java API调用失败: {method} {url}, 错误: {str(e)}")
            return None
    
    def _call_api(self, endpoint, method="GET", data=None, timeout=30):
        """同步内部API调用方法（保留兼容）"""
        import requests
        url = f"{self.base_url}{endpoint}"
        try:
            info(f"Java API调用: {method} {url}, 数据大小: {len(str(data)) if data else 0} bytes")
            
            if method == "GET":
                response = requests.get(url, headers=self.headers, params=data, timeout=timeout)
            elif method == "POST":
                response = requests.post(url, headers=self.headers, json=data, timeout=timeout)
            elif method == "PUT":
                response = requests.put(url, headers=self.headers, json=data, timeout=timeout)
            elif method == "DELETE":
                response = requests.delete(url, headers=self.headers, timeout=timeout)
            
            response.raise_for_status()
            result = response.json()
            info(f"Java API调用成功: {method} {url}, 状态码: {response.status_code}")
            return result
        except requests.RequestException as e:
            error(f"Java API调用失败: {method} {url}, 错误: {str(e)}")
            return None
    
    # 用户相关接口 - 异步版本
    async def get_user_info_async(self, user_id):
        """异步获取用户信息"""
        return await self._call_api_async(f"/users/{user_id}")
    
    async def register_user_async(self, user_data):
        """异步用户注册"""
        return await self._call_api_async("/users/register", method="POST", data=user_data)
    
    async def login_user_async(self, login_data):
        """异步用户登录"""
        return await self._call_api_async("/users/login", method="POST", data=login_data)
    
    # 用户相关接口 - 同步版本（保留兼容）
    def get_user_info(self, user_id):
        """获取用户信息"""
        return self._call_api(f"/users/{user_id}")
    
    def register_user(self, user_data):
        """用户注册"""
        return self._call_api("/users/register", method="POST", data=user_data)
    
    def login_user(self, login_data):
        """用户登录"""
        return self._call_api("/users/login", method="POST", data=login_data)
    
    # 错题相关接口 - 异步版本
    async def get_mistake_async(self, mistake_id):
        """异步获取错题详情"""
        return await self._call_api_async(f"/mistakes/{mistake_id}")
    
    async def get_user_mistakes_async(self, user_id, page=None, page_size=None, tag=None):
        """异步获取用户的错题列表"""
        params = {"userId": user_id}
        if page:
            params["page"] = page
        if page_size:
            params["pageSize"] = page_size
        if tag:
            params["status"] = tag
        return await self._call_api_async("/mistakes/list", method="GET", data=params)
    
    async def create_mistake_async(self, mistake_data):
        """异步创建错题"""
        return await self._call_api_async("/mistakes", method="POST", data=mistake_data)
    
    async def save_mistake_from_python(self, mistake_data):
        """Python后端保存错题（普通模式）"""
        return await self._call_api_async("/mistakes/from-python", method="POST", data=mistake_data)
    
    async def update_mistake_async(self, mistake_id, mistake_data):
        """异步更新错题"""
        return await self._call_api_async(f"/mistakes/{mistake_id}", method="PUT", data=mistake_data)
    
    async def delete_mistake_async(self, mistake_id):
        """异步删除错题"""
        return await self._call_api_async(f"/mistakes/{mistake_id}", method="DELETE")
    
    # 错题相关接口 - 同步版本（保留兼容）
    def get_mistake(self, mistake_id):
        """获取错题详情"""
        return self._call_api(f"/mistakes/{mistake_id}")
    
    def get_user_mistakes(self, user_id, page=None, page_size=None, tag=None):
        """获取用户的错题列表"""
        params = {"userId": user_id}
        if page:
            params["page"] = page
        if page_size:
            params["pageSize"] = page_size
        if tag:
            params["status"] = tag
        return self._call_api("/mistakes/list", method="GET", data=params)
    
    def create_mistake(self, mistake_data):
        """创建错题"""
        return self._call_api("/mistakes", method="POST", data=mistake_data)
    
    def update_mistake(self, mistake_id, mistake_data):
        """更新错题"""
        return self._call_api(f"/mistakes/{mistake_id}", method="PUT", data=mistake_data)
    
    def delete_mistake(self, mistake_id):
        """删除错题"""
        return self._call_api(f"/mistakes/{mistake_id}", method="DELETE")
    
    # 会话相关接口 - 异步版本
    async def get_session_async(self, session_id):
        """异步获取会话详情"""
        return await self._call_api_async(f"/sessions/{session_id}")
    
    async def get_user_sessions_async(self, user_id, page=None, page_size=None):
        """异步获取用户的会话列表"""
        params = {"user_id": user_id}
        if page:
            params["page"] = page
        if page_size:
            params["page_size"] = page_size
        return await self._call_api_async("/sessions", method="GET", data=params)
    
    async def create_session_async(self, session_data):
        """异步创建会话"""
        return await self._call_api_async("/sessions", method="POST", data=session_data)
    
    async def update_session_async(self, session_id, session_data):
        """异步更新会话"""
        return await self._call_api_async(f"/sessions/{session_id}", method="PUT", data=session_data)
    
    async def delete_session_async(self, session_id):
        """异步删除会话"""
        return await self._call_api_async(f"/sessions/{session_id}", method="DELETE")
    
    # 会话相关接口 - 同步版本（保留兼容）
    def get_session(self, session_id):
        """获取会话详情"""
        return self._call_api(f"/sessions/{session_id}")
    
    def get_user_sessions(self, user_id, page=None, page_size=None):
        """获取用户的会话列表"""
        params = {"user_id": user_id}
        if page:
            params["page"] = page
        if page_size:
            params["page_size"] = page_size
        return self._call_api("/sessions", method="GET", data=params)
    
    def create_session(self, session_data):
        """创建会话"""
        return self._call_api("/sessions", method="POST", data=session_data)
    
    def update_session(self, session_id, session_data):
        """更新会话"""
        return self._call_api(f"/sessions/{session_id}", method="PUT", data=session_data)
    
    def delete_session(self, session_id):
        """删除会话"""
        return self._call_api(f"/sessions/{session_id}", method="DELETE")
    
    # 对话相关接口 - 异步版本
    async def get_conversations_async(self, session_id, page=None, page_size=None):
        """异步获取会话的对话记录"""
        params = {"session_id": session_id}  # 使用下划线命名，与前端保持一致
        if page:
            params["page"] = page
        if page_size:
            params["page_size"] = page_size  # 使用下划线命名
        info(f"获取对话历史参数: {params}")
        # 使用GET请求，参数放在URL中（与前端保持一致）
        return await self._call_api_async("/messages", method="GET", data=params)
    
    async def create_conversation_async(self, conversation_data):
        """异步创建对话记录（批量保存）"""
        return await self._call_api_async("/messages/batch", method="POST", data=conversation_data)
    
    async def delete_conversation_async(self, conversation_id):
        """异步删除对话记录"""
        return await self._call_api_async(f"/messages/{conversation_id}", method="DELETE")
    
    # 对话相关接口 - 同步版本（保留兼容）
    def get_conversations(self, session_id, page=None, page_size=None):
        """获取会话的对话记录"""
        params = {"session_id": session_id}  # 使用下划线命名，与前端保持一致
        if page:
            params["page"] = page
        if page_size:
            params["page_size"] = page_size  # 使用下划线命名
        info(f"获取对话历史参数: {params}")
        # 使用GET请求，参数放在URL中（与前端保持一致）
        return self._call_api("/messages", method="GET", data=params)
    
    def create_conversation(self, conversation_data):
        """创建对话记录（批量保存）"""
        return self._call_api("/messages/batch", method="POST", data=conversation_data)
    
    def delete_conversation(self, conversation_id):
        """删除对话记录"""
        return self._call_api(f"/messages/{conversation_id}", method="DELETE")
    
    # 文件管理接口 - 异步版本
    async def upload_file_async(self, file_data, files=None):
        """异步上传文件"""
        if files:
            try:
                url = f"{self.base_url}/files/upload"
                async with aiohttp.ClientSession() as session:
                    async with session.post(url, data=file_data, files=files, timeout=60) as response:
                        response.raise_for_status()
                        return await response.json()
            except aiohttp.ClientError as e:
                logger.error(f"异步文件上传失败: {e}")
                return None
        else:
            return await self._call_api_async("/files/upload", method="POST", data=file_data)
    
    async def get_user_files_async(self, user_id, page=None, page_size=None):
        """异步获取用户的文件列表"""
        params = {"user_id": user_id}
        if page:
            params["page"] = page
        if page_size:
            params["page_size"] = page_size
        return await self._call_api_async("/files", method="GET", data=params)
    
    # 文件管理接口 - 同步版本（保留兼容）
    def upload_file(self, file_data, files=None):
        """上传文件"""
        import requests
        if files:
            try:
                url = f"{self.base_url}/files/upload"
                response = requests.post(url, data=file_data, files=files, timeout=60)
                response.raise_for_status()
                return response.json()
            except requests.RequestException as e:
                logger.error(f"文件上传失败: {e}")
                return None
        else:
            return self._call_api("/files/upload", method="POST", data=file_data)
    
    def get_user_files(self, user_id, page=None, page_size=None):
        """获取用户的文件列表"""
        params = {"user_id": user_id}
        if page:
            params["page"] = page
        if page_size:
            params["page_size"] = page_size
        return self._call_api("/files", method="GET", data=params)
    
    def get_file_info(self, file_id):
        """获取文件信息"""
        return self._call_api(f"/files/{file_id}", method="GET")
    
    def get_file_content(self, file_id):
        """获取文件内容"""
        return self._call_api(f"/files/{file_id}/content", method="GET")
    
    async def get_file_info_async(self, file_id):
        """异步获取文件信息"""
        return await self._call_api_async(f"/files/{file_id}", method="GET")
    
    async def get_file_content_async(self, file_id):
        """异步获取文件内容"""
        return await self._call_api_async(f"/files/{file_id}/content", method="GET")

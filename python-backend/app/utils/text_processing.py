"""文本处理模块 - 实现文本清洗、分块和元数据添加"""
from typing import List, Dict, Any, Optional
from llama_index.core.schema import Document
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core import SimpleDirectoryReader
from app.utils.logger import logger, info, error, warning
from app.utils.exceptions import TextProcessingException
from llama_index.readers.file import PyMuPDFReader,DocxReader
import re
import html
import datetime
import os

# 尝试导入 PaddleOCR（可选依赖）
has_ocr = False
_paddleocr_imported = False
ocr = None

try:
    # 禁用 OneDNN 以解决兼容性问题
    os.environ['PADDLE_DISABLE_ONEDNN'] = '1'
    info("已设置 PADDLE_DISABLE_ONEDNN=1")
    
    from paddleocr import PaddleOCR
    info("PaddleOCR 导入成功")
    _paddleocr_imported = True
    has_ocr = True
except ImportError as e:
    has_ocr = False
    warning(f"PaddleOCR 未安装，无法处理扫描版 PDF: {str(e)}")
except Exception as e:
    has_ocr = False
    warning(f"PaddleOCR 导入失败: {str(e)}")


def get_ocr_instance():
    """获取OCR实例（懒加载）"""
    global ocr
    if ocr is None and _paddleocr_imported:
        try:
            info("正在初始化 PaddleOCR (CPU模式)...")
            # 设置环境变量强制使用CPU
            os.environ['CUDA_VISIBLE_DEVICES'] = ''
            ocr = PaddleOCR(
                use_angle_cls=False,  # 禁用角度检测，减少计算
                lang='ch',
            )
            info("PaddleOCR 初始化成功")
        except Exception as e:
            warning(f"PaddleOCR 初始化失败: {str(e)}")
            return None
    return ocr


info(f"OCR 状态: {'可用' if has_ocr else '不可用'}")


class TextProcessor:
    """文本处理器"""
    
    def __init__(self):
        """初始化文本处理器"""
        self.splitter = SentenceSplitter(
            chunk_size=2048,  # 分块大小（增大以容纳元数据）
            chunk_overlap=200,  # 重叠大小
            paragraph_separator="\n\n"
        )
        self.difficulty_levels = ["简单", "中等", "困难"]
    
    def clean_text(self, text: str) -> str:
        """清洗文本
        
        Args:
            text: 原始文本
            
        Returns:
            清洗后的文本
        """
        try:
            # 处理None或空文本
            if text is None:
                return ""
            
            # 移除HTML标签
            text = re.sub(r'<[^>]+>', '', text)
            
            # 解码HTML实体
            text = html.unescape(text)
            
            # 移除多余的空白字符
            text = re.sub(r'\s+', ' ', text)
            
            # 移除首尾空白
            text = text.strip()
            
            return text
            
        except Exception as e:
            error(f"文本清洗失败: {str(e)}")
            raise TextProcessingException(f"文本清洗失败: {str(e)}")
    
    def generate_knowledge_id(self, file_name: str) -> str:
        """生成知识ID
        
        Args:
            file_name: 文件名
            
        Returns:
            知识ID
        """
        timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        if file_name is None:
            file_name_clean = "unknown"
        else:
            file_name_clean = re.sub(r'[^a-zA-Z0-9]', '_', file_name)
        return f"knowledge_{timestamp}_{file_name_clean[:20]}"
    
    def extract_chapter(self, text: str) -> Optional[str]:
        """从文本中提取章节（二级标题）
        
        Args:
            text: 文本内容
            
        Returns:
            章节名称
        """
        if text is None:
            return None
        # 匹配Markdown二级标题
        match = re.search(r'^##\s+(.*?)$', text, re.MULTILINE)
        if match:
            return match.group(1).strip()
        # 匹配其他格式的二级标题
        match = re.search(r'^[=]{2,}$\n(.*?)\n', text, re.MULTILINE)
        if match:
            return match.group(1).strip()
        return None
    
    def extract_tags(self, text: str) -> List[str]:
        """从文本中提取标签（三级标题）
        
        Args:
            text: 文本内容
            
        Returns:
            标签列表
        """
        if text is None:
            return []
        tags = []
        # 匹配Markdown三级标题
        matches = re.findall(r'^###\s+(.*?)$', text, re.MULTILINE)
        for match in matches:
            tag = match.strip()
            if tag:
                tags.append(tag)
        return tags[:10]  # 最多提取10个标签
    
    def detect_difficulty(self, text: str) -> Optional[str]:
        """检测文本难度
        
        Args:
            text: 文本内容
            
        Returns:
            难度级别
        """
        if text is None:
            return None
        text_lower = text.lower()
        for level in self.difficulty_levels:
            if level in text_lower:
                return level
        return None
    
    def add_metadata(self, text: str, metadata: Dict[str, Any]) -> Document:
        """添加元数据到文本
        
        Args:
            text: 文本内容
            metadata: 元数据字典
            
        Returns:
            Document对象
        """
        try:
            # 生成knowledge_id（如果未提供）
            if "knowledge_id" not in metadata and "file_name" in metadata:
                metadata["knowledge_id"] = self.generate_knowledge_id(metadata["file_name"])
            
            # 设置source为文件名（如果未提供）
            if "source" not in metadata and "file_name" in metadata:
                metadata["source"] = metadata["file_name"] if metadata["file_name"] else "未知来源"
            
            # 提取chapter（如果未提供）
            if "chapter" not in metadata or not metadata["chapter"]:
                extracted_chapter = self.extract_chapter(text)
                metadata["chapter"] = extracted_chapter if extracted_chapter else ""
            
            # 提取tags（如果未提供）
            if "tags" not in metadata or not metadata["tags"]:
                metadata["tags"] = self.extract_tags(text)
            
            # 检测difficulty（如果未提供）
            if "difficulty" not in metadata or not metadata["difficulty"]:
                extracted_difficulty = self.detect_difficulty(text)
                metadata["difficulty"] = extracted_difficulty if extracted_difficulty else "medium"
            
            # 设置is_private为False（如果未提供）
            if "is_private" not in metadata or not metadata["is_private"]:
                metadata["is_private"] = False
            
            # 设置created_at为当前时间（如果未提供）
            if "created_at" not in metadata:
                metadata["created_at"] = datetime.datetime.now().isoformat()

            # 确保元数据包含所有必需的字段
            required_fields = [
                "knowledge_id", "title", "chapter", "difficulty", 
                "tags", "source", "page", "user_id", "is_private", "created_at"
            ]
            
            for field in required_fields:
                if field not in metadata or metadata[field] is None:
                    if field == "tags":
                        metadata[field] = []
                    elif field == "chapter":
                        metadata[field] = ""
                    elif field == "difficulty":
                        metadata[field] = "medium"
                    elif field == "knowledge_id":
                        metadata[field] = f"knowledge_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}_unknown"
                    elif field == "title":
                        metadata[field] = "未知标题"
                    elif field == "source":
                        metadata[field] = "未知来源"
                    elif field == "page":
                        metadata[field] = 0
                    elif field == "user_id":
                        metadata[field] = "unknown_user"
                    elif field == "is_private":
                        metadata[field] = False
                    elif field == "created_at":
                        metadata[field] = datetime.datetime.now().isoformat()
                    else:
                        metadata[field] = ""
            
            # 创建Document对象
            document = Document(
                text=text,
                metadata=metadata
            )
            
            return document
            
        except Exception as e:
            error(f"添加元数据失败: {str(e)}")
            raise TextProcessingException(f"添加元数据失败: {str(e)}")
    
    def split_text(self, document: Document) -> List[Document]:
        """使用LlamaIndex进行文本分块
        
        Args:
            document: 原始Document对象
            
        Returns:
            分块后的Document列表
        """
        try:
            # 进行分块
            nodes = self.splitter.get_nodes_from_documents([document])  # 分块文档
            
            # 转换回Document对象（处理可能的None值）
            documents = []
            for node in nodes:
                doc = Document(
                    text=node.text if node.text else "",
                    metadata=node.metadata
                )
                documents.append(doc)
            
            info(f"文本分块完成，生成 {len(documents)} 个块")
            return documents
            
        except Exception as e:
            error(f"文本分块失败: {str(e)}")
            raise TextProcessingException(f"文本分块失败: {str(e)}")
    
    def process_text(self, text: str, metadata: Dict[str, Any]) -> List[Document]:
        """处理文本并返回分块
        
        Args:
            text: 原始文本
            metadata: 元数据
            
        Returns:
            分块后的Document列表
        """
        try:
            # 1. 清洗文本
            cleaned_text = self.clean_text(text)
            
            if not cleaned_text:
                warning("清洗后的文本为空，跳过处理")
                return []
            
            # 2. 添加元数据
            document = self.add_metadata(cleaned_text, metadata)
            
            # 3. 分块
            chunks = self.split_text(document)
            
            info(f"文本处理完成，共生成 {len(chunks)} 个块")
            return chunks
            
        except Exception as e:
            error(f"处理文本失败: {str(e)}")
            raise TextProcessingException(f"处理文本失败: {str(e)}")
    
    def load_document(self, file_path: str) -> Optional[str]:
        """加载文档内容
        
        Args:
            file_path: 文件路径
            
        Returns:
            文件内容
        """
        try:
            file_extension = os.path.splitext(file_path)[1].lower()
            
            # 检查文件格式
            allowed_extensions = [".txt", ".pdf", ".md", ".docx"]
            if file_extension not in allowed_extensions:
                raise TextProcessingException(f"不支持的文件格式: {file_extension}")
            
            # 使用SimpleDirectoryReader加载文档
            reader = SimpleDirectoryReader(
                input_files=[file_path]
            )
            documents = reader.load_data()
            
            if not documents:
                return None
            
            # 合并所有文档内容（处理可能的None值）
            content = "\n".join([doc.text if doc.text else "" for doc in documents])
            return content
            
        except Exception as e:
            error(f"加载文档失败: {str(e)}")
            raise TextProcessingException(f"加载文档失败: {str(e)}")
    
    def process_file(self, file_path: str, metadata: Dict[str, Any]) -> List[Document]:
        """处理文件并返回分块
        
        Args:
            file_path: 文件路径
            metadata: 元数据
            
        Returns:
            分块后的Document列表
        """
        try:
            # 添加文件名到元数据
            metadata["file_name"] = os.path.basename(file_path)
            
            file_extension = os.path.splitext(file_path)[1].lower()
            
            if file_extension == ".pdf":
                # 加载PDF文件并按页分组
                loader = PyMuPDFReader()
                page_docs = loader.load_data(file_path)
                
                info(f"PDF文件加载成功，共 {len(page_docs)} 页")
                
                # 检查是否成功提取到文本（处理可能的None值）
                total_text_length = sum(len(doc.text) if doc.text else 0 for doc in page_docs)
                if total_text_length == 0:
                    warning(f"PDF文本提取失败，未提取到任何文本内容")
                    info(f"文件可能为扫描版或图像版PDF，将尝试OCR处理")
                else:
                    info(f"PDF文本提取成功，总文本长度: {total_text_length} 字符")
                
                # 按页分组处理
                STEP = 10
                all_chunks = []
                
                for i in range(0, len(page_docs), STEP):
                    # 取出分组页面 + 合并文本（处理可能的None值）
                    group_pages = page_docs[i:i+STEP]
                    combined_text = "\n".join([doc.text if doc.text else "" for doc in group_pages])
                    
                    # 生成分组专属元数据
                    start_page = i + 1
                    end_page = min(i + STEP, len(page_docs))
                    group_metadata = metadata.copy()
                    group_metadata["page"] = f"{start_page}-{end_page}"
                    group_metadata["start_page"] = start_page
                    group_metadata["end_page"] = end_page
                    
                    # 处理文本并添加到结果
                    chunks = self.process_text(combined_text, group_metadata)
                    all_chunks.extend(chunks)
                
                info(f"PDF文本处理完成，生成 {len(all_chunks)} 个文本块")
                
                # 如果没有提取到文本且有OCR，尝试OCR处理
                if not all_chunks and has_ocr:
                    info("尝试使用 PaddleOCR 处理扫描版 PDF")
                    try:
                        from PIL import Image
                        import fitz  # PyMuPDF
                        import numpy as np
                        
                        # 获取OCR实例（懒加载）
                        ocr_instance = get_ocr_instance()
                        if ocr_instance is None:
                            warning("OCR实例获取失败，跳过OCR处理")
                        else:
                            # 使用with语句确保PDF文档正确关闭
                            with fitz.open(file_path) as doc:
                                info(f"PDF文件打开成功，共 {len(doc)} 页")
                                
                                # 提取文本并按阅读顺序拼接
                                full_text = []
                                successful_pages = 0
                                total_text_length = 0
                                
                                for page_num in range(len(doc)):
                                    try:
                                        info(f"正在OCR识别第 {page_num+1}/{len(doc)} 页...")
                                        
                                        # 转换页面为图片（使用灰度模式减少内存）
                                        page = doc.load_page(page_num)
                                        pix = page.get_pixmap(colorspace=fitz.csGRAY)  # 使用灰度
                                        img = Image.frombytes("L", [pix.width, pix.height], pix.samples)
                                        
                                        # 压缩图像尺寸（降低分辨率）
                                        max_size = 1024
                                        if max(img.width, img.height) > max_size:
                                            ratio = max_size / max(img.width, img.height)
                                            new_width = int(img.width * ratio)
                                            new_height = int(img.height * ratio)
                                            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                                            info(f"图像压缩: {pix.width}x{pix.height} -> {new_width}x{new_height}")
                                        
                                        # 将PIL Image转为numpy数组 (PaddleOCR要求)
                                        img_np = np.array(img)
                                        
                                        # 执行OCR
                                        result = ocr_instance.ocr(img_np)
                                        
                                        # 提取文本
                                        page_text = []
                                        if result and isinstance(result, list) and len(result) > 0:
                                            for line in result[0]:
                                                # line结构: [box_coords, (text, confidence)]
                                                if isinstance(line, list) and len(line) >= 2:
                                                    # 检查line[1]是否是包含文本的元组/列表
                                                    if isinstance(line[1], (tuple, list)) and len(line[1]) >= 1:
                                                        text = line[1][0]
                                                        page_text.append(text)
                                        
                                        page_text_str = "\n".join(page_text)
                                        page_text_len = len(page_text_str)
                                        
                                        if page_text_len > 0:
                                            successful_pages += 1
                                            total_text_length += page_text_len
                                            info(f"第 {page_num+1} 页OCR成功，识别文本长度: {page_text_len}")
                                        else:
                                            warning(f"第 {page_num+1} 页OCR结果为空")
                                        
                                        # 添加页标识
                                        full_text.append(f"[第{page_num+1}页开始]\n{page_text_str}")
                                    except Exception as e:
                                        warning(f"OCR 处理第 {page_num+1} 页失败: {str(e)}")
                                        full_text.append(f"[第{page_num+1}页开始]\n")
                                
                                info(f"OCR处理完成，成功处理 {successful_pages}/{len(doc)} 页，总识别文本长度: {total_text_length}")
                                
                                # 重新处理OCR结果 - 检查是否有有效文本
                                if total_text_length > 0:
                                    ocr_combined_text = "\n\n".join(full_text)
                                    info(f"OCR 处理完成，总识别文本长度: {len(ocr_combined_text)} 字符")
                                    
                                    # 生成分组元数据
                                    ocr_metadata = metadata.copy()
                                    ocr_metadata["page"] = f"1-{len(doc)}"
                                    ocr_metadata["start_page"] = 1
                                    ocr_metadata["end_page"] = len(doc)
                                    ocr_metadata["ocr_processed"] = True
                                    ocr_metadata["processing_method"] = "ocr"
                                    ocr_metadata["ocr_success_pages"] = successful_pages
                                    ocr_metadata["ocr_total_pages"] = len(doc)
                                    
                                    # 处理OCR文本
                                    ocr_chunks = self.process_text(ocr_combined_text, ocr_metadata)
                                    all_chunks.extend(ocr_chunks)
                                    info(f"OCR处理后生成 {len(ocr_chunks)} 个文本块")
                                else:
                                    warning("OCR处理未识别到任何文本内容")
                            
                    except ImportError as e:
                        error(f"OCR依赖缺失: {str(e)}")
                    except Exception as e:
                        error(f"OCR 处理失败: {str(e)}")
                
                return all_chunks
            
            elif file_extension == ".docx":
                # 加载Word文档并按页分组
                loader = DocxReader()
                page_docs = loader.load_data(file_path)
                
                # 按页分组处理
                STEP = 10
                all_chunks = []
                
                for i in range(0, len(page_docs), STEP):
                    # 取出分组页面 + 合并文本（处理可能的None值）
                    group_pages = page_docs[i:i+STEP]
                    combined_text = "\n".join([doc.text if doc.text else "" for doc in group_pages])
                    
                    # 生成分组专属元数据
                    start_page = i + 1
                    end_page = min(i + STEP, len(page_docs))
                    group_metadata = metadata.copy()
                    group_metadata["page"] = f"{start_page}-{end_page}"
                    group_metadata["start_page"] = start_page
                    group_metadata["end_page"] = end_page
                    
                    # 处理文本并添加到结果
                    chunks = self.process_text(combined_text, group_metadata)
                    all_chunks.extend(chunks)
                
                return all_chunks
            
            else:
                # 加载其他格式文件
                content = self.load_document(file_path)
                if not content:
                    warning("文件内容为空，跳过处理")
                    return []
                
                # 处理并返回分块
                return self.process_text(content, metadata)
            
        except Exception as e:
            error(f"处理文件失败: {str(e)}")
            raise TextProcessingException(f"处理文件失败: {str(e)}")


def process_text_content(text: str, metadata: Dict[str, Any]) -> List[Document]:
    """处理文本内容并返回分块
    
    Args:
        text: 文本内容
        metadata: 元数据
        
    Returns:
        分块后的Document列表
    """
    processor = TextProcessor()
    return processor.process_text(text, metadata)


def process_uploaded_file(file_path: str, metadata: Dict[str, Any]) -> List[Document]:
    """处理上传的文件并返回分块
    
    Args:
        file_path: 文件路径
        metadata: 元数据
        
    Returns:
        分块后的Document列表
    """
    processor = TextProcessor()
    return processor.process_file(file_path, metadata)


def test_process_text_content():
    """测试process_text_content方法的效果"""
    # 测试文本内容
    test_text = """## 动态规划基础

    动态规划是一种通过把原问题分解为相对简单的子问题，先求解子问题，然后从这些子问题的解得到原问题解的方法。

    ### 基本概念
    - 最优子结构：原问题的最优解包含其子问题的最优解
    - 重叠子问题：在求解过程中，会重复计算相同的子问题
    - 状态转移方程：描述问题状态之间的关系

    ### 应用场景
    - 最短路径问题
    - 背包问题
    - 字符串匹配问题

    难度：中等"""
    
    # 测试元数据
    test_metadata = {
        "title": "动态规划基础",
        "user_id": "test_user",
        "is_private": False
    }
    
    print("开始测试process_text_content方法...")
    print("测试文本:")
    print(test_text)
    print("\n测试元数据:")
    print(test_metadata)
    
    # 调用方法
    documents = process_text_content(test_text, test_metadata)
    
    print("\n处理结果:")
    print(f"生成的分块数量: {len(documents)}")
    
    for i, doc in enumerate(documents):
        print(f"\n分块 {i+1}:")
        print(f"文本内容: {doc.text[:100]}...")  # 只打印前100个字符
        print(f"元数据: {doc.metadata}")
    
    print("\n测试完成！")


if __name__ == "__main__":
    test_process_text_content()
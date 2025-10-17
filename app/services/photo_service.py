"""
照片处理服务
封装 LiYing 图片处理功能
"""
import os
import sys
import json
import uuid
import time
import subprocess
from typing import Dict, List, Optional, Any
from ..config import (
    LIYING_PATH, LIYING_MAIN_SCRIPT, LIYING_DATA_DIR,
    UPLOAD_DIR, OUTPUT_DIR,
    DEFAULT_PHOTO_TYPE, DEFAULT_COMPRESS, DEFAULT_CHANGE_BACKGROUND,
    DEFAULT_SAVE_BACKGROUND, DEFAULT_ROTATE, DEFAULT_RESIZE,
    DEFAULT_LAYOUT_ONLY, DEFAULT_SHEET_ROWS, DEFAULT_SHEET_COLS,
    DEFAULT_PHOTO_SHEET_SIZE, DEFAULT_TARGET_SIZE, DEFAULT_SIZE_RANGE,
    DEFAULT_ADD_CROP_LINES
)


class PhotoService:
    """照片处理服务类"""
    
    def __init__(self):
        """初始化照片处理服务"""
        self.liying_path = LIYING_PATH
        self.liying_main_script = LIYING_MAIN_SCRIPT
        self.liying_data_dir = LIYING_DATA_DIR
        self.upload_dir = UPLOAD_DIR
        self.output_dir = OUTPUT_DIR
        
        # 确保目录存在
        os.makedirs(self.upload_dir, exist_ok=True)
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 添加 LiYing 路径到 sys.path
        liying_src_path = os.path.join(self.liying_path, 'src')
        if liying_src_path not in sys.path:
            sys.path.insert(0, liying_src_path)
    
    def get_photo_types(self) -> List[Dict[str, str]]:
        """获取支持的照片类型列表（与 Node.js 版本保持一致）"""
        size_config_path = os.path.join(self.liying_data_dir, 'size_zh.csv')
        try:
            with open(size_config_path, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = [line.strip() for line in content.split('\n') if line.strip() and not line.strip().startswith('#')]
            
            # 跳过标题行
            types = []
            for line in lines[1:]:
                parts = line.split(',')
                if len(parts) >= 4:
                    types.append({
                        'name': parts[0].strip() if parts[0] else '',
                        'width': parts[1].strip() if parts[1] else '',
                        'height': parts[2].strip() if parts[2] else '',
                        'dpi': parts[3].strip() if parts[3] else ''
                    })
            
            # 过滤掉空名称的类型
            return [t for t in types if t['name']]
            
        except Exception as e:
            print(f"读取照片类型配置失败: {e}")
            # 返回默认类型（与 Node.js 版本一致）
            return [
                {'name': '一寸', 'width': '295', 'height': '413', 'dpi': '300'},
                {'name': '二寸', 'width': '413', 'height': '626', 'dpi': '300'},
                {'name': '小一寸', 'width': '260', 'height': '378', 'dpi': '300'}
            ]
    
    def get_background_colors(self) -> List[Dict[str, str]]:
        """获取支持的背景颜色列表（与 Node.js 版本保持一致）"""
        color_config_path = os.path.join(self.liying_data_dir, 'color_zh.csv')
        try:
            with open(color_config_path, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = [line.strip() for line in content.split('\n') if line.strip() and not line.strip().startswith('#')]
            
            # 跳过标题行
            colors = []
            for line in lines[1:]:
                parts = line.split(',')
                if len(parts) >= 4:
                    colors.append({
                        'name': parts[0].strip() if parts[0] else '',
                        'rgb': f"{parts[1].strip()},{parts[2].strip()},{parts[3].strip()}" if parts[1] and parts[2] and parts[3] else ''
                    })
            
            # 过滤掉空名称的颜色
            return [c for c in colors if c['name']]
            
        except Exception as e:
            print(f"读取背景颜色配置失败: {e}")
            # 返回默认颜色（与 Node.js 版本一致）
            return [
                {'name': '白色', 'rgb': '255,255,255'},
                {'name': '红色', 'rgb': '255,0,0'},
                {'name': '蓝色', 'rgb': '67,142,219'}
            ]
    
    def process_photo(self, input_path: str, options: Dict[str, Any], base_url: str) -> Dict[str, Any]:
        """处理单张照片"""
        try:
            # 生成输出目录和文件名（类似 Node.js 版本）
            timestamp = int(time.time() * 1000)
            output_folder = os.path.join(self.output_dir, f"processed_{timestamp}")
            save_path = os.path.join(output_folder, "output.jpg")
            
            # 确保输出目录存在
            os.makedirs(output_folder, exist_ok=True)
            
            # 构建 LiYing 命令参数（使用短参数名，类似 Node.js 版本）
            cmd_args = [sys.executable, self.liying_main_script, input_path]
            
            # 添加保存路径
            cmd_args.extend(['-s', save_path])
            
            # 显式指定配置文件路径（避免语言检测问题）
            size_config_path = os.path.join(self.liying_path, 'data', 'size_zh.csv')
            color_config_path = os.path.join(self.liying_path, 'data', 'color_zh.csv')
            cmd_args.extend(['-sz', size_config_path])
            cmd_args.extend(['-cl', color_config_path])
            
            # 添加照片类型
            photo_type = options.get('photoType', DEFAULT_PHOTO_TYPE)
            cmd_args.extend(['-p', photo_type])
            
            # 添加 RGB 颜色
            if options.get('rgbList'):
                cmd_args.extend(['-b', options['rgbList']])
            
            # 智能选择表格尺寸（修复布局问题）
            photo_sheet_size = options.get('photoSheetSize')
            if not photo_sheet_size:
                if '六寸' in photo_type:
                    photo_sheet_size = '六寸'
                elif '五寸' in photo_type:
                    photo_sheet_size = '六寸'  # 五寸照片使用六寸表格，避免布局超出
                else:
                    photo_sheet_size = '五寸'
            cmd_args.extend(['-ps', photo_sheet_size])
            
            # 添加布尔标志参数（使用短参数名）
            if options.get('compress', DEFAULT_COMPRESS):
                cmd_args.append('-c')
            else:
                cmd_args.append('--no-compress')
            
            if options.get('changeBackground', DEFAULT_CHANGE_BACKGROUND) is False:
                cmd_args.append('--no-change-background')
            else:
                cmd_args.append('-bg')
            
            # 始终保存替换背景后的单张照片（类似 Node.js 版本）
            cmd_args.append('-sb')
            
            # 根据用户设置决定是否使用 layoutOnly 模式
            if options.get('layoutOnly', DEFAULT_LAYOUT_ONLY):
                cmd_args.append('-lo')
            
            # 设置照片表格为 1x1，即只生成单张照片（类似 Node.js 版本）
            sheet_rows = options.get('sheetRows') or 1
            sheet_cols = options.get('sheetCols') or 1
            cmd_args.extend(['-sr', str(sheet_rows)])
            cmd_args.extend(['-sc', str(sheet_cols)])
            
            if options.get('rotate', DEFAULT_ROTATE):
                cmd_args.append('-rt')
            
            if options.get('resize', DEFAULT_RESIZE) is False:
                cmd_args.append('--no-resize')
            else:
                cmd_args.append('-rs')
            
            # 保存调整尺寸后的单张照片（不是表格）
            cmd_args.append('-svr')
            
            if options.get('addCropLines', DEFAULT_ADD_CROP_LINES):
                cmd_args.append('-al')
            
            # 添加可选参数
            if options.get('targetSize') is not None:
                cmd_args.extend(['-ts', str(options['targetSize'])])
            
            if options.get('sizeRange'):
                cmd_args.extend(['-szr', options['sizeRange']])
            
            # 设置工作目录为 LiYing 根目录
            work_dir = self.liying_path
            
            # 设置环境变量
            env = os.environ.copy()
            env['CLI_LANGUAGE'] = 'zh'  # 设置为中文
            
            # 调试信息
            print(f"LiYing 命令参数: {cmd_args}")
            print(f"工作目录: {work_dir}")
            print(f"环境变量 CLI_LANGUAGE: {env.get('CLI_LANGUAGE')}")
            
            # 执行 LiYing 处理
            result = subprocess.run(
                cmd_args,
                cwd=work_dir,
                env=env,
                capture_output=True,
                text=True,
                timeout=300  # 5分钟超时
            )
            
            if result.returncode != 0:
                raise Exception(f"LiYing processing failed: {result.stderr}")
            
            # 查找生成的文件（类似 Node.js 版本）
            processed_images = self.find_processed_images(output_folder, base_url)
            
            return {
                'processedImages': processed_images,
                'outputPath': output_folder
            }
            
        except subprocess.TimeoutExpired:
            raise Exception("图片处理超时")
        except Exception as e:
            print(f"Error processing photo: {e}")
            raise Exception(f"图片处理失败: {str(e)}")
    
    def process_batch_photos(self, input_paths: List[str], options: Dict[str, Any], base_url: str) -> List[Dict[str, Any]]:
        """批量处理照片"""
        results = []
        
        for input_path in input_paths:
            try:
                result = self.process_photo(input_path, options, base_url)
                results.append(result)
            except Exception as e:
                print(f"Error processing {input_path}: {e}")
                results.append({
                    'error': str(e),
                    'inputPath': input_path
                })
        
        return results
    
    def find_processed_images(self, output_path: str, base_url: str = '') -> List[Dict[str, str]]:
        """查找处理后的图片（类似 Node.js 版本）"""
        try:
            if not os.path.exists(output_path):
                return []
            
            images = []
            
            if os.path.isdir(output_path):
                # 如果是目录，列出所有文件
                files = os.listdir(output_path)
                
                # 优先级：resized（调整尺寸的单张照片） > sheet（排版表格） > 其他
                resized_file = next((f for f in files if '_resized.' in f and f.lower().endswith(('.jpg', '.jpeg', '.png'))), None)
                sheet_file = next((f for f in files if '_sheet.' in f and f.lower().endswith(('.jpg', '.jpeg', '.png'))), None)
                
                if resized_file:
                    # 优先返回调整尺寸后的单张照片
                    relative_path = f"/output/{os.path.basename(output_path)}/{resized_file}"
                    images.append({
                        'filename': resized_file,
                        'url': base_url + relative_path if base_url else relative_path,
                        'path': os.path.join(output_path, resized_file)
                    })
                elif sheet_file:
                    # 如果没有 resized 文件，返回 sheet 文件
                    relative_path = f"/output/{os.path.basename(output_path)}/{sheet_file}"
                    images.append({
                        'filename': sheet_file,
                        'url': base_url + relative_path if base_url else relative_path,
                        'path': os.path.join(output_path, sheet_file)
                    })
                else:
                    # 如果都没有，返回所有图片
                    for file in files:
                        if file.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp')):
                            relative_path = f"/output/{os.path.basename(output_path)}/{file}"
                            images.append({
                                'filename': file,
                                'url': base_url + relative_path if base_url else relative_path,
                                'path': os.path.join(output_path, file)
                            })
            else:
                # 如果是文件
                relative_path = f"/output/{os.path.basename(output_path)}"
                images.append({
                    'filename': os.path.basename(output_path),
                    'url': base_url + relative_path if base_url else relative_path,
                    'path': output_path
                })
            
            return images
        except Exception as e:
            print(f"查找处理后的图片失败: {e}")
            return []

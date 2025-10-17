"""
图片处理路由
"""
import os
import uuid
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from ..services.photo_service import PhotoService
from ..config import (
    UPLOAD_DIR, MAX_FILE_SIZE, ALLOWED_EXTENSIONS, ALLOWED_MIME_TYPES,
    DEFAULT_PHOTO_TYPE, DEFAULT_COMPRESS, DEFAULT_CHANGE_BACKGROUND,
    DEFAULT_SAVE_BACKGROUND, DEFAULT_ROTATE, DEFAULT_RESIZE,
    DEFAULT_LAYOUT_ONLY, DEFAULT_ADD_CROP_LINES
)

process_bp = Blueprint('process', __name__)

# 初始化照片处理服务
photo_service = PhotoService()


def allowed_file(filename):
    """检查文件是否允许上传"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@process_bp.route('/api/process', methods=['POST'])
def process_image():
    """主要的图片处理接口"""
    try:
        # 检查是否有文件上传
        if 'image' not in request.files:
            return jsonify({
                'success': False,
                'message': '请上传图片文件'
            }), 400
        
        file = request.files['image']
        
        if file.filename == '':
            return jsonify({
                'success': False,
                'message': '请选择文件'
            }), 400
        
        if not allowed_file(file.filename):
            return jsonify({
                'success': False,
                'message': '只允许上传图片文件 (jpeg, jpg, png, gif, bmp)'
            }), 400
        
        # 检查文件大小
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)
        
        if file_size > MAX_FILE_SIZE:
            return jsonify({
                'success': False,
                'message': f'文件大小超过限制 (最大 {MAX_FILE_SIZE // (1024*1024)}MB)'
            }), 400
        
        # 保存上传的文件（使用 UUID，类似 Node.js 版本）
        name, ext = os.path.splitext(file.filename)
        unique_filename = f"{uuid.uuid4()}{ext}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)
        
        file.save(file_path)
        
        # 解析处理参数
        options = {
            'photoType': request.form.get('photoType', DEFAULT_PHOTO_TYPE),
            'backgroundColor': request.form.get('backgroundColor'),
            'rgbList': request.form.get('rgbList'),
            'compress': request.form.get('compress', str(DEFAULT_COMPRESS)).lower() == 'true',
            'changeBackground': request.form.get('changeBackground', str(DEFAULT_CHANGE_BACKGROUND)).lower() != 'false',
            'saveBackground': request.form.get('saveBackground', str(DEFAULT_SAVE_BACKGROUND)).lower() == 'true',
            'rotate': request.form.get('rotate', str(DEFAULT_ROTATE)).lower() == 'true',
            'resize': request.form.get('resize', str(DEFAULT_RESIZE)).lower() != 'false',
            'layoutOnly': request.form.get('layoutOnly', str(DEFAULT_LAYOUT_ONLY)).lower() == 'true',
            'sheetRows': request.form.get('sheetRows'),
            'sheetCols': request.form.get('sheetCols'),
            'photoSheetSize': request.form.get('photoSheetSize'),
            'targetSize': request.form.get('targetSize'),
            'sizeRange': request.form.get('sizeRange'),
            'addCropLines': request.form.get('addCropLines', str(DEFAULT_ADD_CROP_LINES)).lower() == 'true'
        }
        
        # 转换数值参数
        if options['sheetRows']:
            try:
                options['sheetRows'] = int(options['sheetRows'])
            except ValueError:
                options['sheetRows'] = None
        
        if options['sheetCols']:
            try:
                options['sheetCols'] = int(options['sheetCols'])
            except ValueError:
                options['sheetCols'] = None
        
        if options['targetSize']:
            try:
                options['targetSize'] = int(options['targetSize'])
            except ValueError:
                options['targetSize'] = None
        
        # 构造完整的 URL 前缀
        protocol = request.headers.get('X-Forwarded-Proto', request.scheme)
        host = request.headers.get('X-Forwarded-Host', request.host)
        base_url = f"{protocol}://{host}"
        
        print(f'Processing image: {unique_filename}')
        print(f'Options: {options}')
        
        # 处理图片
        result = photo_service.process_photo(file_path, options, base_url)
        
        return jsonify({
            'success': True,
            'message': '图片处理成功',
            'data': {
                'originalImage': f"{base_url}/uploads/{unique_filename}",
                'processedImages': result['processedImages'],
                'outputPath': result['outputPath']
            }
        })
        
    except Exception as error:
        print(f'处理图片时出错: {error}')
        return jsonify({
            'success': False,
            'message': '图片处理失败',
            'error': str(error)
        }), 500


@process_bp.route('/api/batch-process', methods=['POST'])
def batch_process_images():
    """批量处理接口"""
    try:
        # 检查是否有文件上传
        if 'images' not in request.files:
            return jsonify({
                'success': False,
                'message': '请上传至少一张图片'
            }), 400
        
        files = request.files.getlist('images')
        
        if not files or files[0].filename == '':
            return jsonify({
                'success': False,
                'message': '请选择至少一个文件'
            }), 400
        
        # 保存上传的文件
        saved_files = []
        for file in files:
            if file.filename == '' or not allowed_file(file.filename):
                continue
            
            # 检查文件大小
            file.seek(0, os.SEEK_END)
            file_size = file.tell()
            file.seek(0)
            
            if file_size > MAX_FILE_SIZE:
                continue
            
            name, ext = os.path.splitext(file.filename)
            unique_filename = f"{uuid.uuid4()}{ext}"
            file_path = os.path.join(UPLOAD_DIR, unique_filename)
            
            file.save(file_path)
            saved_files.append(file_path)
        
        if not saved_files:
            return jsonify({
                'success': False,
                'message': '没有有效的图片文件'
            }), 400
        
        # 解析处理参数（与 Node.js 版本保持一致）
        options = {
            'photoType': request.form.get('photoType', DEFAULT_PHOTO_TYPE),
            'backgroundColor': request.form.get('backgroundColor'),
            'rgbList': request.form.get('rgbList'),
            'compress': request.form.get('compress', str(DEFAULT_COMPRESS)).lower() == 'true',
            'changeBackground': request.form.get('changeBackground', str(DEFAULT_CHANGE_BACKGROUND)).lower() != 'false',
            'rotate': request.form.get('rotate', str(DEFAULT_ROTATE)).lower() == 'true',
            'resize': request.form.get('resize', str(DEFAULT_RESIZE)).lower() != 'false'
        }
        
        print(f'批量处理 {len(saved_files)} 张图片')
        
        # 构造完整的 URL 前缀
        protocol = request.headers.get('X-Forwarded-Proto', request.scheme)
        host = request.headers.get('X-Forwarded-Host', request.host)
        base_url = f"{protocol}://{host}"
        
        # 批量处理图片
        results = photo_service.process_batch_photos(saved_files, options, base_url)
        
        # 构建响应数据（与 Node.js 版本保持一致）
        response_data = []
        for i, result in enumerate(results):
            if 'error' in result:
                response_data.append({
                    'error': result['error'],
                    'inputPath': result['inputPath']
                })
            else:
                # 获取原始文件名（从文件路径中提取）
                original_filename = os.path.basename(saved_files[i])
                response_data.append({
                    'originalImage': f"{base_url}/uploads/{original_filename}",
                    'processedImages': result['processedImages'],
                    'outputPath': result['outputPath']
                })
        
        success_count = len([r for r in results if "error" not in r])
        return jsonify({
            'success': True,
            'message': f'成功处理 {success_count} 张图片',
            'data': response_data
        })
        
    except Exception as error:
        print(f'批量处理图片时出错: {error}')
        return jsonify({
            'success': False,
            'message': '批量处理失败',
            'error': str(error)
        }), 500

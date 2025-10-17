"""
照片类型和背景颜色路由
"""
from flask import Blueprint, jsonify
from ..services.photo_service import PhotoService

photo_types_bp = Blueprint('photo_types', __name__)

# 初始化照片处理服务
photo_service = PhotoService()


@photo_types_bp.route('/api/photo-types', methods=['GET'])
def get_photo_types():
    """获取支持的照片类型列表"""
    try:
        types = photo_service.get_photo_types()
        return jsonify({
            'success': True,
            'data': types
        })
    except Exception as error:
        return jsonify({
            'success': False,
            'message': '获取照片类型失败',
            'error': str(error)
        }), 500


@photo_types_bp.route('/api/background-colors', methods=['GET'])
def get_background_colors():
    """获取支持的背景颜色列表"""
    try:
        colors = photo_service.get_background_colors()
        return jsonify({
            'success': True,
            'data': colors
        })
    except Exception as error:
        return jsonify({
            'success': False,
            'message': '获取背景颜色失败',
            'error': str(error)
        }), 500

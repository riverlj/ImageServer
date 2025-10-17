"""
ImageServer Flask 应用初始化
"""
from flask import Flask
from flask_cors import CORS
from .config import PORT, HOST, DEBUG, PUBLIC_DIR, UPLOAD_DIR, OUTPUT_DIR, JSON_AS_ASCII, JSON_SORT_KEYS


def create_app():
    """创建 Flask 应用"""
    app = Flask(__name__, static_folder=PUBLIC_DIR)
    
    # 配置
    app.config['JSON_AS_ASCII'] = JSON_AS_ASCII
    app.config['JSON_SORT_KEYS'] = JSON_SORT_KEYS
    app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB
    
    # 启用 CORS
    CORS(app)
    
    # 注册蓝图
    from .routes.health import health_bp
    from .routes.photo_types import photo_types_bp
    from .routes.process import process_bp
    
    app.register_blueprint(health_bp)
    app.register_blueprint(photo_types_bp)
    app.register_blueprint(process_bp)
    
    # 静态文件路由
    @app.route('/uploads/<filename>')
    def uploaded_file(filename):
        """提供上传文件访问"""
        from flask import send_from_directory
        return send_from_directory(UPLOAD_DIR, filename)
    
    @app.route('/output/<path:filename>')
    def output_file(filename):
        """提供输出文件访问（支持子目录）"""
        from flask import send_from_directory
        import os
        # 支持子目录访问，如 /output/processed_123456/output_resized.jpg
        directory = os.path.dirname(filename) if os.path.dirname(filename) else OUTPUT_DIR
        file_path = os.path.basename(filename)
        
        if directory == OUTPUT_DIR or directory == '':
            # 直接访问 output 目录下的文件
            return send_from_directory(OUTPUT_DIR, file_path)
        else:
            # 访问子目录下的文件
            full_path = os.path.join(OUTPUT_DIR, directory)
            return send_from_directory(full_path, file_path)
    
    # 错误处理
    @app.errorhandler(413)
    def too_large(e):
        """文件过大错误处理"""
        return {
            'success': False,
            'message': '文件大小超过限制 (最大 10MB)'
        }, 413
    
    @app.errorhandler(404)
    def not_found(e):
        """404 错误处理"""
        return {
            'success': False,
            'message': '接口不存在'
        }, 404
    
    @app.errorhandler(500)
    def internal_error(e):
        """500 错误处理"""
        return {
            'success': False,
            'message': '服务器内部错误'
        }, 500
    
    return app

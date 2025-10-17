"""
ImageServer 主应用入口
"""
import os
import sys

# 添加项目根目录到 Python 路径
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

from app import create_app
from app.config import PORT, HOST, DEBUG

# 创建 Flask 应用
app = create_app()

if __name__ == '__main__':
    # 确保上传和输出目录存在
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('output', exist_ok=True)
    
    print(f"🚀 ImageServer 正在启动...")
    print(f"   服务地址: http://{HOST}:{PORT}")
    print(f"   健康检查: http://{HOST}:{PORT}/health")
    print(f"   调试模式: {'开启' if DEBUG else '关闭'}")
    
    # 启动应用
    app.run(
        host=HOST,
        port=PORT,
        debug=DEBUG,
        threaded=True
    )

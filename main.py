"""
ImageServer 生产环境入口
用于微信云托管部署
"""
import os
import sys

# 添加当前目录到 Python 路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from app import create_app

# 创建 Flask 应用
app = create_app()

if __name__ == '__main__':
    # 确保上传和输出目录存在
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('output', exist_ok=True)
    
    # 获取端口配置
    port = int(os.environ.get('PORT', 80))
    
    print(f"🚀 ImageServer 正在启动...")
    print(f"   端口: {port}")
    
    # 启动应用
    app.run(
        host='0.0.0.0',
        port=port,
        debug=False,
        threaded=True
    )

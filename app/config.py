"""
ImageServer 配置文件
"""
import os

# 服务配置
PORT = int(os.environ.get('PORT', 8080))  # 默认端口改为 8080
HOST = os.environ.get('HOST', '0.0.0.0')
DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'

# 文件路径配置
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIYING_PATH = os.path.join(BASE_DIR, 'libs', 'LiYing')
UPLOAD_DIR = os.path.join(BASE_DIR, 'uploads')
OUTPUT_DIR = os.path.join(BASE_DIR, 'output')
PUBLIC_DIR = os.path.join(BASE_DIR, 'public')

# 文件上传配置
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'gif', 'bmp'}
ALLOWED_MIME_TYPES = {
    'image/jpeg', 'image/jpg', 'image/png', 
    'image/gif', 'image/bmp'
}

# LiYing 配置
LIYING_MAIN_SCRIPT = os.path.join(LIYING_PATH, 'src', 'main.py')
LIYING_DATA_DIR = os.path.join(LIYING_PATH, 'data')

# 默认处理参数
DEFAULT_PHOTO_TYPE = '一寸'
DEFAULT_COMPRESS = True
DEFAULT_CHANGE_BACKGROUND = True
DEFAULT_SAVE_BACKGROUND = False
DEFAULT_ROTATE = True
DEFAULT_RESIZE = True
DEFAULT_LAYOUT_ONLY = False
DEFAULT_SHEET_ROWS = None
DEFAULT_SHEET_COLS = None
DEFAULT_PHOTO_SHEET_SIZE = None
DEFAULT_TARGET_SIZE = None
DEFAULT_SIZE_RANGE = None
DEFAULT_ADD_CROP_LINES = False

# 响应配置
JSON_AS_ASCII = False
JSON_SORT_KEYS = False

# ImageServer - Python 版本

基于 Flask 的立影证件照处理服务，专为微信云托管设计。

## 项目结构

```
ImageServer/
├── Dockerfile                 # Docker 配置文件
├── main.py                   # 生产环境入口
├── requirements.txt          # Python 依赖
├── README.md                # 项目文档
├── app/                     # Flask 应用
│   ├── __init__.py         # 应用初始化
│   ├── main.py            # 开发环境入口
│   ├── config.py          # 配置文件
│   ├── routes/            # 路由模块
│   │   ├── __init__.py
│   │   ├── health.py      # 健康检查
│   │   ├── photo_types.py # 照片类型和背景颜色
│   │   └── process.py     # 图片处理
│   └── services/          # 业务服务
│       ├── __init__.py
│       └── photo_service.py # 照片处理服务
├── libs/                   # 第三方库
│   └── LiYing/            # 立影图片处理库
├── uploads/               # 上传文件目录
├── output/                # 输出文件目录
└── public/                # 静态文件
```

## 功能特性

- ✅ 证件照智能裁剪和校正
- ✅ 背景替换和颜色调整
- ✅ 多种证件照尺寸支持
- ✅ 批量图片处理
- ✅ 照片排版生成
- ✅ 图片压缩优化
- ✅ RESTful API 接口
- ✅ 跨域支持 (CORS)
- ✅ 文件上传限制
- ✅ 错误处理和日志记录

## API 接口

### 健康检查
```
GET /health
```

### 获取照片类型
```
GET /api/photo-types
```

### 获取背景颜色
```
GET /api/background-colors
```

### 单图处理
```
POST /api/process
Content-Type: multipart/form-data

参数:
- image: 图片文件
- photoType: 照片类型 (默认: "一寸")
- backgroundColor: 背景颜色
- rgbList: RGB 颜色值 (格式: "255,0,0")
- compress: 是否压缩 (默认: true)
- changeBackground: 是否更换背景 (默认: true)
- saveBackground: 是否保存背景图 (默认: false)
- rotate: 是否旋转 (默认: true)
- resize: 是否调整尺寸 (默认: true)
- layoutOnly: 仅排版 (默认: false)
- sheetRows: 排版行数
- sheetCols: 排版列数
- photoSheetSize: 照片排版尺寸
- targetSize: 目标文件大小 (KB)
- sizeRange: 文件大小范围 (格式: "10,20")
- addCropLines: 添加裁剪线 (默认: false)
```

### 批量处理
```
POST /api/batch-process
Content-Type: multipart/form-data

参数:
- images: 图片文件数组 (最多10个)
- 其他参数同单图处理
```

## 本地开发

### 环境要求

- Python 3.8+
- pip

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行服务

```bash
# 开发模式 (默认端口 8080)
python app/main.py

# 生产模式 (默认端口 80)
python main.py
```

服务将在 `http://localhost:8080` 启动。

## Docker 部署

### 构建镜像

```bash
docker build -t imageserver .
```

### 运行容器

```bash
docker run -p 80:80 imageserver
```

## 微信云托管部署

### 1. 准备代码包

将整个 `ImageServer` 目录打包为 ZIP 文件。

### 2. 上传到微信云托管

1. 登录微信云托管控制台
2. 选择对应的服务
3. 创建新版本
4. 选择"代码部署"
5. 上传 ZIP 包
6. 选择 Dockerfile 构建

### 3. 环境变量配置

在微信云托管中配置以下环境变量（可选）：

- `PORT`: 服务端口 (默认: 80)
- `DEBUG`: 调试模式 (默认: false)

### 4. 部署验证

部署成功后，可以通过以下方式验证：

```bash
# 健康检查
curl https://your-domain/health

# 获取照片类型
curl https://your-domain/api/photo-types

# 获取背景颜色
curl https://your-domain/api/background-colors
```

## 使用示例

### Python 客户端示例

```python
import requests

# 上传并处理图片
with open('test.jpg', 'rb') as f:
    files = {'image': f}
    data = {
        'photoType': '一寸',
        'compress': 'true',
        'changeBackground': 'true',
        'rgbList': '255,255,255'  # 白色背景
    }
    
    response = requests.post('http://localhost/api/process', 
                           files=files, data=data)
    result = response.json()
    
    if result['success']:
        print("处理成功!")
        print("原始图片:", result['data']['originalImage'])
        print("处理后图片:", result['data']['processedImages'])
    else:
        print("处理失败:", result['message'])
```

### JavaScript 客户端示例

```javascript
// 上传并处理图片
const formData = new FormData();
formData.append('image', fileInput.files[0]);
formData.append('photoType', '一寸');
formData.append('compress', 'true');
formData.append('changeBackground', 'true');
formData.append('rgbList', '255,255,255');

fetch('/api/process', {
    method: 'POST',
    body: formData
})
.then(response => response.json())
.then(data => {
    if (data.success) {
        console.log('处理成功!');
        console.log('处理后图片:', data.data.processedImages);
    } else {
        console.log('处理失败:', data.message);
    }
});
```

## 技术栈

- **Web 框架**: Flask
- **图片处理**: LiYing (基于 OpenCV, ONNX Runtime)
- **文件上传**: Werkzeug
- **跨域支持**: Flask-CORS
- **容器化**: Docker
- **部署平台**: 微信云托管

## 注意事项

1. **文件大小限制**: 单个文件最大 10MB
2. **支持格式**: JPEG, JPG, PNG, GIF, BMP
3. **处理超时**: 单张图片处理超时时间为 5 分钟
4. **并发处理**: 支持多线程并发处理
5. **存储要求**: 需要足够的磁盘空间存储上传和处理后的图片

## 故障排除

### 常见问题

1. **依赖安装失败**
   ```bash
   # 升级 pip
   pip install --upgrade pip
   
   # 使用国内镜像
   pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
   ```

2. **图片处理失败**
   - 检查图片格式是否支持
   - 检查文件大小是否超限
   - 查看服务器日志获取详细错误信息

3. **Docker 构建失败**
   - 检查 Dockerfile 语法
   - 确保所有依赖文件都存在
   - 检查网络连接

### 日志查看

```bash
# 查看应用日志
docker logs <container_id>

# 实时查看日志
docker logs -f <container_id>
```

## 更新日志

### v1.0.0 (2025-01-16)
- 初始版本发布
- 支持基本的证件照处理功能
- 支持微信云托管部署
- 完整的 API 接口

## 许可证

MIT License

## 联系方式

如有问题或建议，请提交 Issue 或联系开发团队。

# 微信云托管专用 Python Flask 镜像
FROM python:3.8-slim

# 设置工作目录
WORKDIR /app

# 设置环境变量
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONPATH=/app
ENV PORT=80

# 安装系统依赖（OpenCV 所需的所有库）
RUN apt-get update && apt-get install -y \
    # 基础依赖
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    # OpenGL 相关（解决 libGL.so.1 问题）
    libgl1-mesa-glx \
    libgl1-mesa-dri \
    libglib2.0-0 \
    # GTK 相关
    libgtk-3-0 \
    libgdk-pixbuf2.0-0 \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    libatk1.0-0 \
    libcairo-gobject2 \
    libgtk-3-0 \
    # 多媒体库
    libavcodec-dev \
    libavformat-dev \
    libswscale-dev \
    libv4l-dev \
    libxvidcore-dev \
    libx264-dev \
    # 图像处理库
    libjpeg-dev \
    libpng-dev \
    libtiff-dev \
    libwebp-dev \
    # 数学库
    libatlas-base-dev \
    gfortran \
    # 工具
    wget \
    unzip \
    # 清理
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# 复制 Python 依赖文件
COPY requirements.txt /app/

# 安装 Python 依赖
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY ./app /app/app
COPY ./libs /app/libs
COPY ./public /app/public
COPY ./main.py /app/

# 创建必要的目录
RUN mkdir -p /app/uploads /app/output

# 设置权限
RUN chmod -R 755 /app

# 暴露端口
EXPOSE 80

# 启动命令
CMD ["python", "main.py"]

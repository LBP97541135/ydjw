# 元道经纬 AI 水印修改系统 (Yuan Dao Jingwei AI Watermark System)

这是一个基于 Streamlit 和豆包 Seedream 大模型的 AI 图像处理工具，专门用于修改元道经纬相机的图层水印内容。

## 功能特点

- **智能修图**：利用大模型能力，通过提示词精准修改水印中的时间和地点。
- **本地/手机适配**：支持 PC 端预览和安卓手机扫码访问，支持手机相机直接拍摄上传。
- **保持原址**：可选功能，仅修改时间而保持原始地理位置文字不变。
- **无 AI 标识**：后台已配置去除生成图中的“AI生成”字样。
- **高清输出**：支持最高 2K 尺寸的结果图生成。

## 快速开始

### 1. 克隆项目
```bash
git clone https://github.com/LBP97541135/ydjw.git
cd ydjw
```

### 2. 安装依赖
建议使用虚拟环境：
```bash
python3 -m venv venv
source venv/bin/activate  # Mac/Linux
pip install -r requirements.txt
```

### 3. 配置 API Key
在火山引擎申请 Ark API Key，并在启动前设置：
```bash
export ARK_API_KEY='您的API密钥'
```
或者启动后在 Web 界面侧边栏手动输入。

### 4. 运行
```bash
streamlit run app.py
```

## 免责声明
本工具仅供学习和技术研究使用，请勿用于任何非法用途或篡改真实考勤记录。

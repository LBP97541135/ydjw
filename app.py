import streamlit as st
import os
import base64
import mimetypes
from openai import OpenAI
import time

# 设置页面配置
st.set_page_config(
    page_title="元道经纬 AI 水印修改系统",
    page_icon="📸",
    layout="wide"
)

# 自定义 CSS 样式
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
        background-color: #007bff;
        color: white;
    }
    .success-text {
        color: #28a745;
        font-weight: bold;
    }
    </style>
    """, unsafe_allow_html=True)

def encode_image_to_base64(uploaded_file):
    """将 Streamlit 上传的文件对象转换为 Base64 Data URL"""
    if uploaded_file is not None:
        file_bytes = uploaded_file.getvalue()
        mime_type = uploaded_file.type
        encoded_string = base64.b64encode(file_bytes).decode('utf-8')
        return f"data:{mime_type};base64,{encoded_string}"
    return None

def get_client():
    # 优先顺序：1. 侧边栏手动输入 2. 环境变量 3. 硬编码默认 Key (请在发布前妥善处理敏感信息)
    api_key = st.session_state.get("ark_api_key") or os.environ.get("ARK_API_KEY")
    
    # 如果没有找到 Key，提示用户输入
    if not api_key:
        st.warning("⚠️ 请在左侧边栏输入您的 ARK_API_KEY 以开始使用。")
        st.stop()
        
    return OpenAI(
        base_url="https://ark.cn-beijing.volces.com/api/v3",
        api_key=api_key,
    )

def main():
    st.title("📸 元道经纬 AI 水印修改系统")
    
    # 侧边栏配置
    with st.sidebar:
        st.header("⚙️ 系统配置")
        user_key = st.text_input("输入 ARK_API_KEY", type="password", help="请输入您的火山引擎 Ark API Key")
        if user_key:
            st.session_state["ark_api_key"] = user_key
            st.success("API Key 已就绪")
        elif os.environ.get("ARK_API_KEY"):
            st.success("✅ 后端 API 已通过环境变量接入")
        else:
            st.warning("请先输入 API Key 以开始使用")
        
        st.markdown("---")
        st.header("📱 移动端访问")
        import socket
        try:
            hostname = socket.gethostname()
            local_ip = socket.gethostbyname(hostname)
            # 兜底方案，如果获取到的是 127.0.0.1，尝试遍历网卡
            if local_ip == "127.0.0.1":
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(("8.8.8.8", 80))
                local_ip = s.getsockname()[0]
                s.close()
            
            st.write("请确保手机与电脑在**同一局域网**，扫码或访问：")
            st.code(f"http://{local_ip}:8502")
            # 使用一个公开的二维码生成服务
            qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=http://{local_ip}:8502"
            st.image(qr_url, caption="扫码在安卓手机打开")
        except:
            st.info("无法获取局域网 IP，请手动查看电脑 IP 地址")

        st.markdown("---")
        st.info("提示：您可以将 `export ARK_API_KEY='您的密钥'` 加入到系统的 `.bashrc` 或 `.zshrc` 中以实现自动加载。")

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.header("1. 上传图片")
        
        tab1, tab2 = st.tabs(["📁 文件上传", "📸 相机拍摄"])
        
        with tab1:
            wm_file = st.file_uploader("选择【有水印】的图片", type=["jpg", "jpeg", "png"], key="wm_upload")
            no_wm_file = st.file_uploader("选择【原图】(无水印)", type=["jpg", "jpeg", "png"], key="no_wm_upload")
        
        with tab2:
            st.info("提示：您可以直接调用安卓手机相机拍摄")
            cam_wm = st.camera_input("拍摄【有水印】的图片")
            cam_no_wm = st.camera_input("拍摄【无水印】的原图")
            
            # 逻辑：如果相机有输入，则覆盖文件上传
            if cam_wm: wm_file = cam_wm
            if cam_no_wm: no_wm_file = cam_no_wm

        if wm_file:
            st.image(wm_file, caption="有水印图预览", use_container_width=True)

        if no_wm_file:
            st.image(no_wm_file, caption="原图预览", use_container_width=True)

    with col2:
        st.header("2. 修改信息")
        
        # 时间选择器优化
        st.subheader("📅 选择目标时间")
        d = st.date_input("选择日期")
        t = st.time_input("选择时间")
        # 组合成标准格式
        target_time = f"{d.strftime('%Y-%m-%d')} {t.strftime('%H:%M:%S')}"
        st.info(f"选定时间: {target_time}")

        st.markdown("---")
        st.subheader("📍 地理位置设置")
        keep_original_location = st.checkbox("保持图片原有地址 (不修改地址)", value=False)
        
        if keep_original_location:
            target_location = "保持原图地址不变"
            st.text_area("目标地点", value=target_location, disabled=True)
        else:
            target_location = st.text_area("输入新地点", placeholder="请输入详细的地理位置信息...")
        
        size_option = st.selectbox("输出尺寸", ["2K", "1K", "Square"])
        size_map = {
            "2K": "2048x2048",
            "1K": "1024x1024",
            "Square": "1024x1024"
        }

        st.markdown("---")
        if st.button("🚀 开始 AI 智能修改"):
            if not wm_file or not no_wm_file or not target_time or not target_location:
                st.warning("⚠️ 请完整填写所有信息并上传图片！")
            else:
                with st.spinner("正在呼叫豆包 Seedream 大模型，处理中..."):
                    try:
                        client = get_client()
                        
                        # 转换图片
                        wm_base64 = encode_image_to_base64(wm_file)
                        no_wm_base64 = encode_image_to_base64(no_wm_file)
                        
                        # 根据是否保持原地址调整提示词
                        if keep_original_location:
                            prompt = f"这是两张图片，一个是有水印的图片，一个没有水印的原图。我希望你可以帮我修改图片，【必须保持原图中的地理位置文字完全不变】，仅将水印中的时间修改为：{target_time}。注意：请直接输出修改后的结果图，不要在图中添加任何'AI生成'或类似的额外水印文字。"
                        else:
                            prompt = f"这是两张图片，一个是有水印的图片，一个没有水印的原图。我希望你可以帮我修改图片，将水印的时间修改为：{target_time}，并将地理位置修改为：{target_location}。注意：请直接输出修改后的结果图，不要在图中添加任何'AI生成'或类似的额外水印文字。"
                        
                        extra_body = {
                            "image": [wm_base64, no_wm_base64],
                            "watermark": False,
                            "sequential_image_generation": "disabled",
                        }

                        response = client.images.generate(
                            model="doubao-seedream-4-5-251128",
                            prompt=prompt,
                            size=size_option, # Seedream 支持 2K, 1K 等
                            response_format="url",
                            extra_body=extra_body,
                        )
                        
                        result_url = response.data[0].url
                        
                        st.success("🎉 修改成功！")
                        st.balloons()
                        
                        st.markdown("### 成品展示")
                        st.image(result_url, caption="AI 生成结果", use_container_width=True)
                        st.markdown(f"[🔗 点击下载高清大图]({result_url})")
                        
                    except Exception as e:
                        st.error(f"❌ 处理失败: {str(e)}")

    st.markdown("---")
    st.caption("Powered by Doubao Seedream & Trae AI")

if __name__ == "__main__":
    main()

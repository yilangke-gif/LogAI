import streamlit as st
from log_analyzer import quick_rule_check, ai_analyze

st.set_page_config(
    page_title="LogAI - 智能日志分析",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ LogAI：AI + 规则日志安全分析工具")
st.markdown("---")

# 侧边栏说明
with st.sidebar:
    st.header("📖 使用说明")
    st.markdown("""
    1. 在下方输入框中粘贴一行Web日志
    2. 点击「开始分析」按钮
    3. 查看AI分析结果
    
    **支持的日志格式：**
    - Nginx access log
    - Apache access log
    - 任意格式的HTTP日志
    """)
    
    st.header("💰 关于API")
    st.info("使用 DeepSeek API，已充值，可正常使用")

# 主界面
col1, col2 = st.columns([2, 1])

with col1:
    log_input = st.text_area(
        "📝 输入Web日志",
        height=200,
        placeholder='例如：192.168.1.100 - - [10/May/2025:13:30:00] "GET /login.php?id=1\' OR \'1\'=\'1 HTTP/1.1" 200 1234'
    )

with col2:
    st.markdown("### 📋 测试样例")
    test_log = '192.168.1.100 - - [10/May/2025:13:30:00] "GET /login.php?id=1\' OR \'1\'=\'1 HTTP/1.1" 200 1234'
    if st.button("📋 填入测试日志"):
        log_input = test_log
        st.rerun()

# 分析按钮
if st.button("🔍 开始分析", type="primary", use_container_width=True):
    if not log_input:
        st.warning("⚠️ 请输入日志内容")
    else:
        with st.spinner("分析中..."):
            # 规则预判
            rule_result = quick_rule_check(log_input)
            if rule_result:
                st.info(f"⚡ 规则预判：疑似 {rule_result}")
            
            # AI分析
            ai_result = ai_analyze(log_input)
            
            st.success("✅ 分析完成")
            st.markdown("### 🤖 AI分析结果")
            st.code(ai_result, language="markdown")
# 在 app.py 添加一个批量分析页面
st.sidebar.title("📁 批量分析")
uploaded_file = st.sidebar.file_uploader("上传日志文件", type=["log", "txt"])

if uploaded_file is not None:
    if st.sidebar.button("开始批量分析"):
        # 保存上传的文件
        with open("temp.log", "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        # 调用批量分析
        from batch_analyzer import batch_analyze
        results, report = batch_analyze("temp.log")
        
        st.sidebar.success("分析完成！")
        st.download_button("下载报告", report, file_name="report.txt")
# 底部说明
st.markdown("---")
st.caption("LogAI v1.0 | 基于 DeepSeek API 的智能日志分析工具")
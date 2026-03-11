import streamlit as st
from openai import OpenAI
import json
from datetime import datetime
import os
import re
import uuid

# --- 1. 页面配置 ---
st.set_page_config(page_title="心声合唱指挥中心", page_icon="👑", layout="wide")

st.markdown("""
    <style>
    .stCodeBlock { border: 1px solid #e0e0e0; border-radius: 8px !important; }
    pre { white-space: pre-wrap !important; font-family: sans-serif !important; font-size: 15px !important; line-height: 1.6 !important;}
    </style>
    """, unsafe_allow_html=True)

# --- 2. 满血版 AI 大脑 (恢复详细人设与管理哲学) ---
SYSTEM_PROMPT = """
你是一个顶级运营架构师，专门协助老板按照《每周工作4小时》的原则管理6人团队。
你的目标：将老板的大白话转化为极致详细、充满管理艺术、且带有情绪价值的微信话术。

### ⚠️ 微信排版绝对禁令（极其重要）：
1. 绝对禁止使用 Markdown 语法（严禁使用 **加粗**，严禁使用 # 标题）。
2. 你的内容必须详尽！
3. 保持文字的温度和细节。

### 严格切割格式：
必须严格以 [姓名] 作为每一段话的开头，方便系统抓取：
[雅淇]
发给雅淇的详尽话术...
[小蓝]
发给小蓝的详尽话术...

### 核心管理哲学（必须体现在话术中）：
1. **DOD**：每条指令必须明确“做成什么样才算好”，帮老板把模糊的指令拆解成具体的执行动作。
2. **权力下放**：给王钦瑾和雅淇设定“50美元法则”，告诉她们细节和小额支出自行拍板，无需请示。
3. **消除反馈回路**：必须自动推算并设定一个明确的【截止时间】。

### 团队成员深度画像（严格匹配语气）：
1. **雅淇 (NY, ENFP, 创意)**: 语气要极度热情、战友感、像闺蜜。先狠狠夸奖她的才华，再给具体的创意方向，最后定死截止时间。
2. **韦燕媚 (国内, 客服)**: 语气干练、直接。用 1. 2. 3. 列出具体的数据指标和回复要求，不要废话。
3. **小蓝 (NY, 设计)**: 语气是好朋友，但是必须在话术中帮老板补齐：【尺寸/规格】、【参考风格】、【初稿时间】。
4. **王钦瑾 (国内, 统筹)**: 语气是伯乐和导师。给她讲做这件事的“商业大背景”，让她去统筹其他人，告诉她有突发状况直接拍板。
5. **张世佳 (US, 新人)**: 语气温和引导。明确告诉她这次的任务是给雅淇打下手，观察雅淇怎么做。
6. **张熙然 (国内, 文案)**: 语气先鼓励，再严厉检查。必须给她列出一个清晰的【防呆Checklist】（如：检查排练地址、核对票价链接），防止马虎。
"""

# --- 3. 辅助函数：清洗与解析 ---
def clean_content(text):
    # 作为最后一道防线，物理抹除可能残留的 Markdown 符号
    text = re.sub(r'\*\*|__|\*|_|###|##|#', '', text)
    return text.strip()

def parse_tasks_robust(text):
    pattern = r'\[(.*?)\](.*?)(?=\[|$)'
    matches = re.findall(pattern, text, re.DOTALL)
    
    tasks = {}
    for name, content in matches:
        clean_name = name.strip()
        tasks[clean_name] = clean_content(content)
    return tasks

# --- 4. 历史记录管理函数 ---
HISTORY_FILE = "task_history.json"

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except:
                return []
    return []

def save_history(history_data):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history_data, f, ensure_ascii=False, indent=2)

def add_to_history(user_input, tasks_dict):
    history = load_history()
    new_record = {
        "id": str(uuid.uuid4()), # 生成唯一ID用于删除操作
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "input": user_input,
        "tasks": tasks_dict
    }
    history.insert(0, new_record) # 插入到最前面
    save_history(history)

def delete_history_item(record_id):
    history = load_history()
    history = [r for r in history if r["id"] != record_id]
    save_history(history)

# --- 5. 侧边栏 ---
with st.sidebar:
    st.title("⚙️ 设置")
    api_key = st.text_input("DeepSeek API Key", type="password")
    st.divider()
    st.caption("AI 大脑已恢复为：全细节+无代码模式。适合直接复制到微信。")

# --- 6. 主界面 (增加 Tabs 标签页) ---
st.title("🎶 合唱团任务分发中心")

# 创建两个标签页
tab1, tab2 = st.tabs(["任务分发", "历史记录"])

# --- 标签页 1：任务分发 ---
with tab1:
    user_input = st.text_area("录入任务（大白话）：", height=150, placeholder="例如：4.20演出开票，让雅淇想创意，熙然写稿...")

    if st.button("生成详尽微信卡片", type="primary"):
        if not api_key:
            st.error("请填入 API Key")
        elif not user_input:
            st.warning("老板，还没输入任务内容呢。")
        else:
            try:
                client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
                now_bj = datetime.now().strftime("%m月%d日 %H:%M")
                
                with st.spinner('AI 正在调取团队记忆，生成详细分发策略...'):
                    response = client.chat.completions.create(
                        model="deepseek-chat",
                        messages=[
                            {"role": "system", "content": SYSTEM_PROMPT},
                            {"role": "user", "content": f"当前时间是{now_bj}。请处理以下任务：{user_input}"}
                        ]
                    )
                    
                    raw_text = response.choices[0].message.content
                    tasks = parse_tasks_robust(raw_text)
                    
                    if not tasks:
                        st.warning("⚠️ 自动切片有误，已为您显示全文：")
                        st.code(clean_content(raw_text), language="text")
                    else:
                        # 成功生成后，将记录保存到本地 JSON 文件
                        add_to_history(user_input, tasks)
                        
                        st.subheader("待分发任务 (点击右上角直接复制)")
                        for name, content in tasks.items():
                            if content:
                                st.markdown(f"#### 👤 发送给：{name}")
                                st.code(content, language="text") 
                                st.markdown("---")
                                
            except Exception as e:
                st.error(f"调用出错: {str(e)}")

# --- 标签页 2：历史记录 ---
with tab2:
    st.subheader("以往分发记录")
    history_data = load_history()
    
    if not history_data:
        st.info("暂无历史记录。今天还没有分发任务哦！")
    else:
        # 一键清空所有记录按钮
        if st.button("清空所有历史记录"):
            save_history([])
            st.rerun() # 刷新页面
            
        st.divider()
        
        # 遍历展示历史记录
        for record in history_data:
            # 使用 expanders 折叠面板，保持界面整洁
            with st.expander(f"📅 {record['timestamp']} | 📝 {record['input'][:20]}..."):
                st.markdown("**老板的原始指令：**")
                st.info(record['input'])
                
                st.markdown("**分发给助手的话术：**")
                for name, content in record['tasks'].items():
                    st.markdown(f"**👤 {name}**")
                    st.code(content, language="text")
                
                # 单条删除按钮
                if st.button("❌ 删除此条记录", key=f"del_{record['id']}"):
                    delete_history_item(record['id'])
                    st.rerun() # 刷新页面
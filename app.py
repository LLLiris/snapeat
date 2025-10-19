import streamlit as st
import time
import os
import requests
import uuid
from agents import Orchestrator
from services.pdf_service import generate_health_plan_pdf

# --- Streamlit UI ---

st.set_page_config(page_title="智能营养分析与健康顾问", layout="wide")
st.title("🥗 智能营养分析与健康顾问")

# --- 核心：使用您本地的、已成功的模型路径 ---
MODEL_PATH = r"D:\lili\graduate\snapeats\models\blip-image-captioning-base"
DB_PATH = "data/nutrition_db.csv"


# --- 初始化总控系统 (只会运行一次) ---
@st.cache_resource
def load_orchestrator(model_path, db_path):
    st.info(f"正在从本地路径加载AI模型，请稍候...")
    return Orchestrator(model_path=model_path, db_path=db_path)


orchestrator = load_orchestrator(MODEL_PATH, DB_PATH)

# --- UI 交互逻辑 ---
if 'analysis_report' not in st.session_state:
    st.session_state.analysis_report = None

if 'session_id' not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if 'personalized_plan' not in st.session_state:
    st.session_state.personalized_plan = None

if 'plan_id' not in st.session_state:
    st.session_state.plan_id = None

# 后端API配置
BACKEND_URL = "http://localhost:8000/api/v1"

def download_pdf_report(plan_id):
    """下载PDF报告"""
    try:
        response = requests.get(f"{BACKEND_URL}/plan/{plan_id}/pdf")
        if response.status_code == 200:
            return response.content
        else:
            st.error(f"下载失败: {response.text}")
            return None
    except Exception as e:
        st.error(f"下载PDF时发生错误: {str(e)}")
        return None

col1, col2 = st.columns(2)

with col1:
    st.header("第一步：上传食物图片")

    # --- 核心修复：修正示例图片路径和描述 ---
    # 假设您的 images 文件夹中有一张名为 `apple_and_milk.jpg` 的图片
    default_image_path = "images/t01e7dafd82532f330a.jpg"  # 请替换为您示例图片的文件名
    if os.path.exists(default_image_path):
        st.image(default_image_path, caption="示例图片：苹果、牛奶", width=200)  # 修正描述

    uploaded_file = st.file_uploader("您也可以上传自己的图片...", type=["jpg", "jpeg", "png"])

    # 核心修复：让用户可以输入补充说明
    user_text = st.text_input("可选补充说明", placeholder="例如：这是我的早餐，面包加牛奶")

    analyze_button = st.button("开始分析")

    if analyze_button:
        image_path_to_analyze = None
        if uploaded_file is not None:
            temp_dir = "temp_uploads"
            if not os.path.exists(temp_dir): os.makedirs(temp_dir)
            image_path_to_analyze = os.path.join(temp_dir, uploaded_file.name)
            with open(image_path_to_analyze, "wb") as f:
                f.write(uploaded_file.getbuffer())
            st.image(image_path_to_analyze, caption="您上传的图片")
        elif os.path.exists(default_image_path):
            image_path_to_analyze = default_image_path
            st.info("您没有上传图片，将使用默认的示例图片进行分析。")
        else:
            st.warning("请上传一张图片或提供默认示例图片。")

        if image_path_to_analyze:
            with st.spinner('AI即时分析中...'):
                # 核心修复：将用户输入的 user_text 传递给 Orchestrator
                report = orchestrator.run_initial_analysis(image_path_to_analyze, user_text)
                st.session_state.analysis_report = report

# --- 结果展示 (无需修改) ---
if st.session_state.analysis_report:
    report = st.session_state.analysis_report
    with col1:
        st.success("即时分析完成！")
        st.subheader("📈 基础营养分析")

        if report['identified_foods']:
            st.metric(label="识别结果 (已匹配数据库)", value=", ".join(report['identified_foods']))
        else:
            st.metric(label="识别结果", value="未能识别或匹配到任何食物")

        st.json({
            f"总热量 (kcal)": f"{report['total_nutrition']['calories_100g']:.2f}",
            f"总蛋白质 (g)": f"{report['total_nutrition']['protein_100g']:.2f}",
            f"总脂肪 (g)": f"{report['total_nutrition']['fat_100g']:.2f}",
            f"总碳水 (g)": f"{report['total_nutrition']['carbs_100g']:.2f}"
        })

    with col2:
        st.header("第二步：获取您的专属方案")
        st.info("输入您的目标，让AI为您生成完整的个性化健康报告。")

        health_goal = st.selectbox("您的主要健康目标是什么？", ("保持健康", "减脂", "增肌"))
        dietary_needs = st.multiselect("有无特殊饮食需求？", ["无", "素食", "低碳水", "无麸质"], default="无")

        if st.button("🚀 生成我的方案"):
            with st.spinner('多智能体系统正在为您深度分析...'):
                time.sleep(1)
                personalized_plan = orchestrator.generate_personalized_plan(
                    health_goal, dietary_needs, report['total_nutrition']
                )

            st.success("您的专属健康方案已生成！")
            
            # 保存方案到session state
            st.session_state.personalized_plan = personalized_plan
            
            # 创建一个模拟的plan_id用于演示
            if st.session_state.plan_id is None:
                st.session_state.plan_id = 1  # 在实际应用中，这应该来自后端API

            st.subheader("🎯 针对性营养分析")
            st.write(personalized_plan['goal_analysis'])
            st.subheader("🍽️ 个性化食谱推荐")
            for recipe in personalized_plan['recommended_recipes']: st.markdown(f"- {recipe}")
            st.subheader("🏋️ 配套运动方案")
            st.write(personalized_plan['workout_plan'])
            
            # 添加PDF下载按钮
            st.markdown("---")
            col_pdf1, col_pdf2 = st.columns([1, 2])
            
            with col_pdf1:
                if st.button("📄 下载PDF报告", type="primary"):
                    with st.spinner("正在生成PDF报告..."):
                        # 准备PDF数据
                        pdf_data = {
                            'plan_id': st.session_state.plan_id,
                            'created_at': time.strftime('%Y年%m月%d日 %H:%M'),
                            'health_goal': health_goal,
                            'dietary_needs': dietary_needs,
                            'health_analysis': personalized_plan['goal_analysis'],
                            'diet_recommendations': personalized_plan['recommended_recipes'],
                            'fitness_plan': personalized_plan['workout_plan']
                        }
                        
                        # 准备营养分析数据
                        analysis_data = {
                            'total_nutrition': report['total_nutrition'],
                            'identified_foods': report['identified_foods']
                        }
                        
                        # 生成本地PDF（临时方案）
                        try:
                            from services.pdf_service import generate_health_plan_pdf
                            pdf_bytes = generate_health_plan_pdf(pdf_data, analysis_data)
                            
                            # 提供下载
                            st.download_button(
                                label="💾 保存PDF到本地",
                                data=pdf_bytes,
                                file_name=f"健康方案报告_{time.strftime('%Y%m%d_%H%M%S')}.pdf",
                                mime="application/pdf"
                            )
                            st.success("PDF报告生成成功！点击上方按钮下载。")
                        except ImportError:
                            st.warning("PDF生成功能需要后端服务支持。请启动后端服务后重试。")
                        except Exception as e:
                            st.error(f"生成PDF时发生错误: {str(e)}")
            
            with col_pdf2:
                st.info("💡 PDF报告包含完整的营养分析、健康建议、膳食推荐和运动方案，方便您保存和分享。")
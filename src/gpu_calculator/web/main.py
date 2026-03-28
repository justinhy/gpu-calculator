"""GPU算力计算工具 - Streamlit Web UI主入口

提供用户友好的Web界面，支持模型选择、GPU选择、训练配置和结果展示。
"""

import sys
import os

# 添加src目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.dirname(os.path.dirname(current_dir))
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

import streamlit as st

# 页面配置
st.set_page_config(
    page_title="GPU算力计算工具",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 自定义CSS
st.markdown(
    """
<style>
    .stApp {
        background-color: #f5f5f5;
    }
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        color: white;
        text-align: center;
    }
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 0.5rem 0;
    }
</style>
""",
    unsafe_allow_html=True,
)


def main():
    """主函数"""

    # 侧边栏导航
    with st.sidebar:
        st.title("🎮 GPU算力计算工具")
        st.markdown("---")

        # 导航选择
        page = st.radio(
            "选择功能",
            [
                "📊 快速计算",
                "📝 模型对比",
                "💾 GPU对比",
                "📈 性能分析",
                "⚙️ 配置管理器",
            ],
            label_visibility="collapsed",
        )

        st.markdown("---")
        st.markdown("### 关于")
        st.markdown(
            """
            **版本**: v1.0  
            **说明**: Phase 1 MVP
            
            本工具帮助您：
            - 快速计算训练资源需求
            - 对比不同GPU配置
            - 优化训练方案
            """
        )

    # 主标题
    st.markdown(
        """
        <div class="main-header">
            <h1>🎮 GPU算力计算工具</h1>
            <p>智能计算GPU训练需求和性能对比</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 根据选择显示不同页面
    if page == "📊 快速计算":
        import pages.quick_calculator as page

        page.show()

    elif page == "📝 模型对比":
        import pages.model_comparison as page

        page.show()

    elif page == "💾 GPU对比":
        import pages.gpu_comparison as page

        page.show()

    elif page == "📈 性能分析":
        import pages.performance_analysis as page

        page.show()

    elif page == "⚙️ 配置管理器":
        import pages.config_manager as page

        page.show()


if __name__ == "__main__":
    main()

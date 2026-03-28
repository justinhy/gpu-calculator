"""Streamlit - 配置管理器页面

提供配置保存、加载、导出和导入功能。
"""

import streamlit as st
import json
import os
from typing import Dict, Any, List
from datetime import datetime


# 配置文件存储目录
CONFIG_DIR = "saved_configs"


def ensure_config_dir():
    """确保配置目录存在"""
    if not os.path.exists(CONFIG_DIR):
        os.makedirs(CONFIG_DIR)


def get_config_list() -> List[Dict[str, Any]]:
    """获取所有已保存的配置列表"""
    ensure_config_dir()
    configs = []

    if os.path.exists(CONFIG_DIR):
        for filename in os.listdir(CONFIG_DIR):
            if filename.endswith(".json"):
                filepath = os.path.join(CONFIG_DIR, filename)
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        config_data = json.load(f)
                        configs.append(
                            {
                                "filename": filename,
                                "name": config_data.get(
                                    "name", filename.replace(".json", "")
                                ),
                                "created_at": config_data.get("created_at", "Unknown"),
                                "description": config_data.get("description", ""),
                                "model": config_data.get("config", {})
                                .get("model_info", {})
                                .get("name", "Unknown"),
                                "gpu": config_data.get("config", {})
                                .get("gpu_info", {})
                                .get("name", "Unknown"),
                                "tokens": config_data.get("config", {}).get(
                                    "num_tokens", 0
                                ),
                                "gpus": config_data.get("config", {}).get(
                                    "num_gpus", 0
                                ),
                            }
                        )
                except Exception as e:
                    st.warning(f"无法读取配置文件 {filename}: {e}")

    # 按创建时间排序
    configs.sort(key=lambda x: x["created_at"], reverse=True)
    return configs


def save_config(
    name: str, description: str, config: Dict[str, Any], results: Dict[str, Any] = None
) -> bool:
    """保存配置到文件"""
    try:
        ensure_config_dir()

        # 创建配置数据
        config_data = {
            "name": name,
            "description": description,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "config": config,
            "results": results,
        }

        # 保存到文件
        filename = (
            f"{name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )
        filepath = os.path.join(CONFIG_DIR, filename)

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(config_data, f, indent=2, ensure_ascii=False)

        return True
    except Exception as e:
        st.error(f"保存配置失败: {e}")
        return False


def load_config(filename: str) -> Dict[str, Any]:
    """从文件加载配置"""
    try:
        ensure_config_dir()
        filepath = os.path.join(CONFIG_DIR, filename)

        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        st.error(f"加载配置失败: {e}")
        return None


def delete_config(filename: str) -> bool:
    """删除配置文件"""
    try:
        ensure_config_dir()
        filepath = os.path.join(CONFIG_DIR, filename)

        if os.path.exists(filepath):
            os.remove(filepath)
            return True
        else:
            st.error(f"配置文件不存在: {filename}")
            return False
    except Exception as e:
        st.error(f"删除配置失败: {e}")
        return False


def export_config(config_data: Dict[str, Any]) -> str:
    """导出配置为JSON字符串"""
    try:
        return json.dumps(config_data, indent=2, ensure_ascii=False)
    except Exception as e:
        st.error(f"导出配置失败: {e}")
        return None


def import_config(json_str: str) -> Dict[str, Any]:
    """从JSON字符串导入配置"""
    try:
        return json.loads(json_str)
    except Exception as e:
        st.error(f"导入配置失败: {e}")
        return None


def show():
    """显示配置管理器页面"""
    st.markdown("## ⚙️ 配置管理器")
    st.markdown("保存、加载、导出和导入训练配置。")

    # 创建标签页
    tab1, tab2, tab3, tab4 = st.tabs(
        ["📋 配置列表", "💾 保存配置", "📂 加载配置", "📤 导出/导入"]
    )

    # 标签1: 配置列表
    with tab1:
        st.markdown("### 已保存的配置")
        configs = get_config_list()

        if not configs:
            st.info("暂无已保存的配置。")
        else:
            for config in configs:
                with st.expander(
                    f"📄 {config['name']} - {config['created_at']}", expanded=False
                ):
                    col1, col2 = st.columns([3, 1])

                    with col1:
                        st.markdown(f"**描述**: {config['description'] or '无'}")
                        st.markdown(f"**模型**: {config['model']}")
                        st.markdown(f"**GPU**: {config['gpu']} × {config['gpus']}")
                        st.markdown(f"**训练Token**: {config['tokens']:,}")

                    with col2:
                        if st.button(
                            "🗑️ 删除",
                            key=f"delete_{config['filename']}",
                            type="secondary",
                        ):
                            if delete_config(config["filename"]):
                                st.success("配置已删除")
                                st.rerun()
                            else:
                                st.error("删除失败")

    # 标签2: 保存配置
    with tab2:
        st.markdown("### 保存当前配置")

        # 从会话状态获取当前配置
        if "current_config" in st.session_state:
            current_config = st.session_state.current_config
        else:
            st.warning("⚠️ 未检测到当前配置。请先在快速计算器页面进行计算。")
            return

        # 配置名称和描述
        col1, col2 = st.columns(2)
        with col1:
            config_name = st.text_input(
                "配置名称",
                value=f"{current_config.get('model_info', {}).get('name', 'Unknown')}_{current_config.get('gpu_info', {}).get('name', 'Unknown')}",
                help="配置的友好名称",
            )

        with col2:
            config_description = st.text_input("描述", value="", help="配置的简要描述")

        # 显示当前配置摘要
        st.markdown("#### 当前配置摘要")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric(
                "模型", current_config.get("model_info", {}).get("name", "Unknown")
            )
        with col2:
            st.metric(
                "GPU",
                f"{current_config.get('gpu_info', {}).get('name', 'Unknown')} × {current_config.get('num_gpus', 0)}",
            )
        with col3:
            st.metric("批次大小", f"{current_config.get('batch_size', 0)}")
        with col4:
            st.metric("精度", current_config.get("precision", "Unknown").upper())

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("训练Token", f"{current_config.get('num_tokens', 0):,}")
        with col2:
            st.metric("训练轮数", f"{current_config.get('num_epochs', 0)}")
        with col3:
            st.metric("优化器", current_config.get("optimizer", "Unknown"))

        col1, col2 = st.columns(2)
        with col1:
            st.metric(
                "并行策略", current_config.get("parallel_strategy", "Unknown").upper()
            )

        # 保存按钮
        if st.button("💾 保存配置", type="primary"):
            if not config_name:
                st.error("请输入配置名称")
            else:
                # 获取计算结果（如果存在）
                results = st.session_state.get("current_results", {})

                if save_config(
                    config_name, config_description, current_config, results
                ):
                    st.success(f"配置 '{config_name}' 已保存！")
                    # 刷新配置列表
                    st.session_state.config_list = get_config_list()
                else:
                    st.error("保存失败")

    # 标签3: 加载配置
    with tab3:
        st.markdown("### 加载已保存的配置")

        configs = get_config_list()

        if not configs:
            st.info("暂无已保存的配置。")
        else:
            # 配置选择
            config_options = {
                f"{config['name']} - {config['created_at']}": config["filename"]
                for config in configs
            }

            selected_config_key = st.selectbox(
                "选择要加载的配置", list(config_options.keys())
            )

            if selected_config_key:
                selected_filename = config_options[selected_config_key]

                # 显示配置详情
                config_data = load_config(selected_filename)
                if config_data:
                    st.markdown("#### 配置详情")
                    config = config_data.get("config", {})

                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown("**模型配置**")
                        model_info = config.get("model_info", {})
                        st.text(f"名称: {model_info.get('name', 'Unknown')}")
                        st.text(f"参数量: {model_info.get('parameters_billion', 0)}B")

                    with col2:
                        st.markdown("**GPU配置**")
                        gpu_info = config.get("gpu_info", {})
                        st.text(f"名称: {gpu_info.get('name', 'Unknown')}")
                        st.text(f"显存: {gpu_info.get('vram_gb', 0)}GB")

                    st.markdown("**训练参数**")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.text(f"训练Token: {config.get('num_tokens', 0):,}")
                        st.text(f"批次大小: {config.get('batch_size', 0)}")
                    with col2:
                        st.text(f"训练轮数: {config.get('num_epochs', 0)}")
                        st.text(f"GPU数量: {config.get('num_gpus', 0)}")
                    with col3:
                        st.text(f"优化器: {config.get('optimizer', 'Unknown')}")
                        st.text(f"精度: {config.get('precision', 'Unknown')}")
                        st.text(
                            f"并行策略: {config.get('parallel_strategy', 'Unknown')}"
                        )

                    # 加载按钮
                    if st.button("📂 加载到快速计算器", type="primary"):
                        # 保存配置到会话状态
                        st.session_state.loaded_config = config

                        # 保存结果（如果存在）
                        if "results" in config_data:
                            st.session_state.loaded_results = config_data["results"]

                        st.success(
                            f"配置 '{config_data.get('name', selected_filename)}' 已加载！"
                        )
                        st.info("👉 请切换到【快速计算】页面使用此配置")

    # 标签4: 导出/导入
    with tab4:
        col1, col2 = st.columns(2)

        # 导出
        with col1:
            st.markdown("### 📤 导出配置")

            if "current_config" in st.session_state:
                current_config = st.session_state.current_config

                # 导出选项
                include_results = st.checkbox("包含计算结果", value=True)

                if st.button("📤 导出为JSON", type="primary"):
                    export_data = {
                        "config": current_config,
                    }

                    if include_results and "current_results" in st.session_state:
                        export_data["results"] = st.session_state.current_results

                    json_str = export_config(export_data)
                    if json_str:
                        st.download_button(
                            label="⬇️ 下载配置文件",
                            data=json_str,
                            file_name=f"gpu_calc_config_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json",
                        )
            else:
                st.warning("⚠️ 未检测到当前配置。请先在快速计算器页面进行计算。")

        # 导入
        with col2:
            st.markdown("### 📥 导入配置")

            uploaded_file = st.file_uploader(
                "上传配置文件 (JSON)", type=["json"], help="上传之前导出的配置文件"
            )

            if uploaded_file:
                try:
                    json_str = uploaded_file.read().decode("utf-8")
                    config_data = import_config(json_str)

                    if config_data:
                        # 显示配置摘要
                        st.markdown("#### 配置摘要")
                        config = config_data.get("config", {})

                        col1, col2 = st.columns(2)
                        with col1:
                            st.text(
                                f"模型: {config.get('model_info', {}).get('name', 'Unknown')}"
                            )
                            st.text(
                                f"GPU: {config.get('gpu_info', {}).get('name', 'Unknown')} × {config.get('num_gpus', 0)}"
                            )
                        with col2:
                            st.text(f"训练Token: {config.get('num_tokens', 0):,}")
                            st.text(f"精度: {config.get('precision', 'Unknown')}")

                        # 导入按钮
                        if st.button("📥 导入并加载", type="primary"):
                            st.session_state.loaded_config = config

                            if "results" in config_data:
                                st.session_state.loaded_results = config_data["results"]

                            st.success("配置已导入并加载！")
                            st.info("👉 请切换到【快速计算】页面使用此配置")
                except Exception as e:
                    st.error(f"导入失败: {e}")


def get_current_config() -> Dict[str, Any]:
    """获取当前配置（从会话状态）"""
    return st.session_state.get("current_config", {})


def get_loaded_config() -> Dict[str, Any]:
    """获取已加载的配置（从会话状态）"""
    return st.session_state.get("loaded_config", {})


def set_current_config(config: Dict[str, Any]):
    """设置当前配置（保存到会话状态）"""
    st.session_state.current_config = config


def set_current_results(results: Dict[str, Any]):
    """设置当前计算结果（保存到会话状态）"""
    st.session_state.current_results = results

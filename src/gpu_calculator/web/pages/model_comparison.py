"""Streamlit - 模型对比页面

提供模型参数对比功能。
"""

import streamlit as st
from typing import Dict, Any, List

# 导入工具
from utils.state_manager import (
    get_session_state,
    set_training_config,
)


def load_model_data() -> Dict[str, Dict[str, Any]]:
    """加载模型数据"""
    from models.base_models import get_base_models
    return get_base_models()


def load_gpu_data() -> List[Dict[str, Any]]:
    """加载GPU数据"""
    try:
        from gpu_calculator.database import GPUManager
        gpu_manager = GPUManager()
        gpus = gpu_manager.get_all_gpus()
        gpu_list = []

        for gpu in gpus:
            gpu_dict = {
                "gpu_id": gpu.gpu_id,
                "name": gpu.name,
                "vram_gb": gpu.memory.vram_gb if hasattr(gpu.memory, "vram_gb") else 0.0,
                "fp16_tflops": gpu.compute_performance.fp16_tflops
                if hasattr(gpu.compute_performance, "fp16_tflops")
                else None,
                "interconnect_type": gpu.interconnect.interconnect_type
                if hasattr(gpu.interconnect, "interconnect_type")
                else "",
                "interconnect_bandwidth_gbps": gpu.interconnect.interconnect_bandwidth_gbps
                if hasattr(gpu.interconnect, "interconnect_bandwidth_gbps")
                else 0.0,
            }
            gpu_list.append(gpu_dict)

        gpu_manager.close()
        return gpu_list
    except Exception as e:
        st.error(f"加载GPU数据失败: {e}")
        return []


def show():
    """显示模型对比页面"""
    st.markdown("## 📝 模型对比")

    # 初始化数据
    model_data = load_model_data()
    gpu_data = load_gpu_data()

    # 选择要对比的模型
    st.markdown("---")
    st.markdown("### 选择要对比的模型")

    # 模型选项
    model_options = {
        f"{data['name']} ({data['parameters_billion']}B)": model_id
        for model_id, data in model_data.items()
    }

    selected_models = st.multiselect(
        "选择模型（最多4个）",
        list(model_options.keys()),
        default=list(model_options.keys())[:2],
        max_selections=4,
    )

    if not selected_models:
        st.warning("请至少选择一个模型进行对比。")
        return

    # 获取选中的模型信息
    selected_model_ids = [model_options[name] for name in selected_models]
    model_list = [
        model_data[model_id] for model_id in selected_model_ids
    ]

    # 显示模型对比表格
    st.markdown("---")
    st.markdown("### 模型规格对比")

    # 准备对比数据
    comparison_data = {
        "模型名称": [],
        "系列": [],
        "参数量（B）": [],
        "层数": [],
        "隐藏层维度": [],
        "词表大小": [],
        "序列长度": [],
    }

    for model in model_list:
        comparison_data["模型名称"].append(model["name"])
        comparison_data["系列"].append(model["family"])
        comparison_data["参数量（B）"].append(
            model["parameters_billion"]
        )
        comparison_data["层数"].append(
            model["hyperparameters"]["num_layers"]
        )
        comparison_data["隐藏层维度"].append(
            model["hyperparameters"]["hidden_size"]
        )
        comparison_data["词表大小"].append(
            model["hyperparameters"]["vocab_size"]
        )
        comparison_data["序列长度"].append(
            model["hyperparameters"]["max_position_embeddings"]
        )

    # 显示对比表格
    st.dataframe(
        comparison_data,
        use_container_width=True,
        hide_index=True,
        column_config={
            "模型名称": st.column_config.TextColumn("模型名称", width="large"),
            "系列": st.column_config.TextColumn("系列", width="medium"),
            "参数量（B）": st.column_config.NumberColumn("参数量（B）", format="%.0f"),
            "层数": st.column_config.NumberColumn("层数", format="%d"),
            "隐藏层维度": st.column_config.NumberColumn("隐藏层维度", format="%d"),
            "词表大小": st.column_config.NumberColumn("词表大小", format="%d"),
            "序列长度": st.column_config.NumberColumn("序列长度", format="%d"),
        },
    )

    # 显示推荐训练配置
    st.markdown("---")
    st.markdown("### 推荐训练配置")

    for model in model_list:
        with st.expander(f"### {model['name']}"):
            st.markdown(
                f"""
                **模型规格**：
                - 参数量：{model['parameters_billion']}B
                - 层数：{model['hyperparameters']['num_layers']}
                - 隐藏层维度：{model['hyperparameters']['hidden_size']}
                - 注意力头数：{model['hyperparameters']['num_attention_heads']}
                - 序列长度：{model['hyperparameters']['max_position_embeddings']}

                **推荐配置**：
                - 批次大小：{model['training_config']['batch_size']}
                - 学习率：{model['training_config']['learning_rate']}
                - 优化器：{model['training_config']['optimizer']}
                """
            )

            # 推荐GPU
            recommended_vram = model["resource_requirements"]["recommended_gpu_memory_gb"]
            recommended_tflops = model["resource_requirements"]["recommended_tflops"]

            st.markdown(f"**推荐硬件**：")
            st.metric("推荐显存", f"{recommended_vram_gb:.0f} GB")
            st.metric("推荐TFLOPS", f"{recommended_tflops:.0f} TFLOPS")

            # 兼容GPU列表
            compatible_gpus = [
                gpu
                for gpu in gpu_data
                if gpu["vram_gb"] >= recommended_vram_gb / 2
             ]

            if compatible_gpus:
                st.markdown("**兼容GPU**：")
                compatible_gpu_names = [gpu["name"] for gpu in compatible_gpus]
                st.write(", ".join(compatible_gpu_names))
            else:
                st.warning("没有找到兼容的GPU。")

    # 快速计算对比
    st.markdown("---")
    st.markdown("### 快速计算对比")

    col1, col2 = st.columns(2)

    with col1:
        num_tokens = st.number_input(
            "训练Token数量",
            min_value=1_000_000_000,
            max_value=10_000_000_000_000,
            value=2_000_000_000_000,  # 默认2T
            step=100_000_000_000,
            format="%.0f",
        )

    with col2:
        precision = st.selectbox(
            "精度",
            ["fp16", "bf16", "fp32"],
            index=1,  # 默认bf16
        )

    # 计算按钮
    if st.button("🚀 计算对比", type="primary"):
        calculate_and_display_comparison(
            model_list,
            num_tokens,
            precision,
        )


def calculate_and_display_comparison(
    model_list: List[Dict[str, Any]],
    num_tokens: int,
    precision: str,
):
    """计算并显示对比结果"""
    st.markdown("---")
    st.markdown("## 📈 计算结果")

    from algorithms import calculate_flops_transformer, Precision

    # 计算每个模型的FLOPs
    results = []
    for model in model_list:
        result = calculate_flops_transformer(
            parameters_billion=model["parameters_billion"],
            num_tokens=num_tokens,
            Precision(precision),
        )

        results.append(
            {
                "model": model["name"],
                "flops": result["total_flops"],
                "actual_flops": result["actual_flops"],
            }
        )

    # 创建对比表格
    comparison_results = {
        "模型名称": [],
        "总FLOPs": [],
        "考虑精度加速后FLOPs": [],
        "相对比例": [],
    }

    base_flops = results[0]["flops"]
    for result in results:
        comparison_results["模型名称"].append(result["model"])
        comparison_results["总FLOPs"].append(f"{result['flops']:.2e}")
        comparison_results["考虑精度加速后FLOPs"].append(
            f"{result['actual_flops']:.2e}"
        )
        comparison_results["相对比例"].append(
            f"{result['flops'] / base_flops:.2f}x"
        )

    # 显示对比表格
    st.dataframe(
        comparison_results,
        use_container_width=True,
        hide_index=True,
        column_config={
            "模型名称": st.column_config.TextColumn("模型名称", width="medium"),
            "总FLOPs": st.column_config.TextColumn("总FLOPs", width="large"),
            "考虑精度加速后FLOPs": st.column_config.TextColumn(
                "考虑精度加速后FLOPs", width="large"
            ),
            "相对比例": st.column_config.TextColumn("相对比例", width="small"),
        },
    )

    # 显示可视化对比图
    from components.charts import create_training_time_chart

    # 计算不同GPU上的训练时间（使用H100和RTX 4090）
    gpu_data = load_gpu_data()
    if gpu_data:
        h100 = next((gpu for gpu in gpu_data if "H100" in gpu["name"]), None)
        rtx4090 = next((gpu for gpu in gpu_data if "RTX 4090" in gpu["name"]), None)

        training_times_h100 = []
        training_times_rtx4090 = []

        if h100:
            h100_flops = h100["fp16_tflops"] * 1e12
            for result in results:
                time_hours = result["actual_flops"] / (h100_flops * 0.35) / 3600
                training_times_h100.append(time_hours)

        if rtx4090:
            rtx4090_flops = rtx4090["fp16_tflops"] * 1e12
            for result in results:
                time_hours = result["actual_flops"] / (rtx4090_flops * 0.3) / 3600
                training_times_rtx4090.append(time_hours)

        # 显示训练时间对比
        if h100 and training_times_h100:
            st.markdown("### 训练时间对比（H100）")

            comparison_time_results = {
                "模型名称": [],
                "训练时间（小时）": [],
                "训练时间（天）": [],
            }

            for i, model in enumerate(model_list):
                comparison_time_results["模型名称"].append(model["name"])
                comparison_time_results["训练时间（小时）"].append(
                    f"{training_times_h100[i]:.2f}"
                )
                comparison_time_results["训练时间（天）"].append(
                    f"{training_times_h100[i] / 24:.2f}"
                )

            st.dataframe(
                comparison_time_results,
                use_container_width=True,
                hide_index=True,
            )

        if rtx4090 and training_times_rtx4090:
            st.markdown("### 训练时间对比（RTX 4090）")

            comparison_time_results = {
                "模型名称": [],
                "训练时间（小时）": [],
                "训练时间（天）": [],
            }

            for i, model in enumerate(model_list):
                comparison_time_results["模型名称"].append(model["name"])
                comparison_time_results["训练时间（小时）"].append(
                    f"{training_times_rtx90[i]:.2f}"
                )
                comparison_time_results["训练时间（天）"].append(
                    f"{training_times_rtx90[i] / 24:.2f}"
                )

            st.dataframe(
                comparison_time_results,
                use_container_width=True,
                hide_index=True,
            )

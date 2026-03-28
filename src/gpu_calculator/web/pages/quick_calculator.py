"""Streamlit - 快速计算页面

提供模型选择、GPU选择、训练配置和快速计算功能。
"""

import streamlit as st
from typing import Dict, Any, List

# 导入算法模块
from algorithms import (
    calculate_flops_transformer,
    calculate_flops_general,
    calculate_total_memory,
    calculate_training_time,
    estimate_communication_efficiency,
    check_bandwidth_feasibility,
    ModelType as FlopsModelType,
    Precision as FlopsPrecision,
    OptimizerType,
    MemoryOptimization,
    ParallelStrategy,
)

# 导入模型和GPU数据
from models.base_models import get_base_models
from gpu_calculator.database import GPUManager


def load_model_data() -> Dict[str, Dict[str, Any]]:
    """加载模型数据"""
    return get_base_models()


def load_gpu_data() -> List[Dict[str, Any]]:
    """加载GPU数据"""
    try:
        gpu_manager = GPUManager()
        gpus = gpu_manager.get_all_gpus()
        gpu_list = []

        for gpu in gpus:
            # 转换GPU对象为字典
            gpu_dict = {
                "gpu_id": gpu.gpu_id,
                "name": gpu.name,
                "name_en": gpu.name_en,
                "vram_gb": gpu.memory.vram_gb
                if hasattr(gpu.memory, "vram_gb")
                else 0.0,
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
    """显示快速计算页面"""
    st.markdown("## 📊 快速计算")
    st.markdown("快速计算GPU训练所需的资源、时间和可行性。")

    # 检查是否有已加载的配置
    loaded_config = st.session_state.get("loaded_config")

    if loaded_config:
        st.info(
            f"💡 已加载配置: {loaded_config.get('model_info', {}).get('name', 'Unknown')} + {loaded_config.get('gpu_info', {}).get('name', 'Unknown')} × {loaded_config.get('num_gpus', 0)}"
        )
        if st.button("🔄 清除加载的配置", key="clear_loaded_config"):
            if "loaded_config" in st.session_state:
                del st.session_state.loaded_config
            if "loaded_results" in st.session_state:
                del st.session_state.loaded_results
            st.rerun()

        st.markdown("---")

    # 初始化数据
    model_data = load_model_data()
    gpu_data = load_gpu_data()

    # 分步骤计算
    st.markdown("---")
    st.markdown("### 步骤1: 选择模型")
    model_options = {
        f"{data['name']} ({data['parameters_billion']}B)": model_id
        for model_id, data in model_data.items()
    }
    selected_model_name = st.selectbox(
        "选择模型",
        list(model_options.keys()),
        index=0,
    )
    selected_model_id = model_options[selected_model_name]
    model_info = model_data[selected_model_id]

    st.markdown("---")
    st.markdown("### 步骤2: 选择GPU")
    gpu_options = {
        f"{gpu['name']} ({gpu['vram_gb']}GB, FP16: {gpu['fp16_tflops']}TFLOPS)": gpu[
            "gpu_id"
        ]
        for gpu in gpu_data
    }
    selected_gpu_name = st.selectbox(
        "选择GPU",
        list(gpu_options.keys()),
        index=0,
    )
    selected_gpu_id = gpu_options[selected_gpu_name]
    gpu_info = next(gpu for gpu in gpu_data if gpu["gpu_id"] == selected_gpu_id)

    st.markdown("---")
    st.markdown("### 步骤3: 配置训练参数")

    col1, col2, col3 = st.columns(3)

    with col1:
        num_tokens = st.number_input(
            "训练Token数量",
            min_value=1_000_000_000,
            max_value=10_000_000_000_000,
            value=2_000_000_000_000,
            step=100_000_000_000,
            format="%.0f",
            help="例如：2万亿 = 2,000,000,000,000",
        )

    with col2:
        batch_size = st.number_input(
            "批次大小",
            min_value=1,
            max_value=1024,
            value=1,
            step=1,
            help="每批次处理的样本数",
        )

    with col3:
        num_epochs = st.number_input(
            "训练轮数",
            min_value=1,
            max_value=100,
            value=1,
            step=1,
            help="训练的轮数",
        )

    col1, col2, col3 = st.columns(3)

    with col1:
        optimizer = st.selectbox(
            "优化器",
            ["adamw", "adam", "sgd"],
            index=0,
        )

    with col2:
        precision = st.selectbox(
            "精度",
            ["fp16", "bf16", "fp32"],
            index=1,  # 默认bf16
        )

    with col3:
        parallel_strategy = st.selectbox(
            "并行策略",
            ["dp", "tp", "pp", "hybrid"],
            index=0,
        )

    num_gpus = st.slider(
        "GPU数量",
        min_value=1,
        max_value=1024,
        value=1,
        step=1,
    )

    # 计算按钮
    if st.button("🚀 开始计算", type="primary"):
        calculate_and_display_results(
            model_info,
            gpu_info,
            num_tokens,
            batch_size,
            num_epochs,
            optimizer,
            precision,
            parallel_strategy,
            num_gpus,
        )


def calculate_and_display_results(
    model_info: Dict[str, Any],
    gpu_info: Dict[str, Any],
    num_tokens: int,
    batch_size: int,
    num_epochs: int,
    optimizer: str,
    precision: str,
    parallel_strategy: str,
    num_gpus: int,
):
    """计算并显示结果"""
    st.markdown("---")
    st.markdown("## 📈 计算结果")

    # 创建进度条
    progress_bar = st.progress(0)
    progress_bar.progress(25)

    # 1. 计算FLOPs
    with st.expander("### 1. FLOPs计算", expanded=True):
        flops_result = calculate_flops_transformer(
            parameters_billion=model_info["parameters_billion"],
            num_tokens=num_tokens,
            precision=FlopsPrecision(precision),
        )

        st.metric(
            "总FLOPs",
            f"{flops_result['total_flops']:.2e}",
            f"({flops_result['actual_flops']:.2e} 考虑精度加速)",
        )
        st.metric("公式", flops_result["formula"])

        progress_bar.progress(50)

    # 2. 计算显存
    with st.expander("### 2. 显存估算", expanded=True):
        memory_result = calculate_total_memory(
            parameters_billion=model_info["parameters_billion"],
            batch_size=batch_size,
            optimizer=OptimizerType(optimizer),
            param_precision=FlopsPrecision(precision),
            optimizer_precision="fp32",  # 优化器通常使用fp32
            sequence_length=model_info["hyperparameters"]["max_position_embeddings"],
            hidden_size=model_info["hyperparameters"]["hidden_size"],
            num_layers=model_info["hyperparameters"]["num_layers"],
            optimization=None,
        )

        st.metric(
            "总显存需求",
            f"{memory_result['total_memory_gb']:.2f} GB",
            f"包括参数、梯度、优化器和激活值",
        )

        # 显示详细分解
        st.markdown("#### 显存分解")
        breakdown = memory_result["breakdown"]
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric(
                "参数",
                f"{breakdown['parameters_gb']:.2f} GB",
                f"{breakdown['parameters_pct']:.1f}%",
            )
        with col2:
            st.metric(
                "梯度",
                f"{breakdown['gradients_gb']:.2f} GB",
                f"{breakdown['gradients_pct']:.1f}%",
            )
        with col3:
            st.metric(
                "优化器",
                f"{breakdown['optimizer_gb']:.2f} GB",
                f"{breakdown['optimizer_pct']:.1f}%",
            )

        col1, col2 = st.columns(2)
        with col1:
            st.metric(
                "激活值",
                f"{breakdown['activations_gb']:.2f} GB",
                f"{breakdown['activations_pct']:.1f}%",
            )
        with col2:
            st.metric(
                "开销",
                f"{breakdown['overhead_gb']:.2f} GB",
                f"{breakdown['overhead_pct']:.1f}%",
            )

        # 检查显存可行性
        memory_feasible = (
            memory_result["total_memory_gb"] <= gpu_info["vram_gb"] * num_gpus
        )
        if memory_feasible:
            st.success(
                f"✅ 显存充足！{gpu_info['name']}×{num_gpus}的{gpu_info['vram_gb'] * num_gpus:.0f}GB显存可以满足需求。"
            )
        else:
            st.error(
                f"❌ 显存不足！{gpu_info['name']}×{num_gpus}的{gpu_info['vram_gb'] * num_gpus:.0f}GB显存不足以存储{memory_result['total_memory_gb']:.2f}GB。"
            )

        progress_bar.progress(75)

    # 3. 计算训练时间
    with st.expander("### 3. 训练时间估算", expanded=True):
        # 计算通信开销
        if num_gpus > 1 and parallel_strategy != "dp":
            comm_result = estimate_communication_efficiency(
                parameters_billion=model_info["parameters_billion"],
                total_flops=flops_result["total_flops"],
                num_gpus=num_gpus,
                gpu_tflops=gpu_info["fp16_tflops"] * 1e12
                if gpu_info["fp16_tflops"]
                else 1e12,
                strategy=ParallelStrategy(parallel_strategy),
                interconnect_type="nvlink"
                if "nvlink" in gpu_info["interconnect_type"].lower()
                else "pcie",
                bandwidth_gbps=gpu_info["interconnect_bandwidth_gbps"],
            )
            communication_overhead_ratio = comm_result.get(
                "communication_overhead_ratio", 0.0
            )
        else:
            communication_overhead_ratio = 0.0

        time_result = calculate_training_time(
            total_flops=flops_result["total_flops"],
            gpu_tflops=gpu_info["fp16_tflops"] * 1e12
            if gpu_info["fp16_tflops"]
            else 1e12,
            num_gpus=num_gpus,
            model_type=ModelType.LLM,
            precision=FlopsPrecision(precision),
            utilization_level="medium",
            communication_overhead_ratio=communication_overhead_ratio,
        )

        st.metric(
            "训练时间",
            f"{time_result['hours']:.2f} 小时",
            f"≈ {time_result['days']:.2f} 天",
        )
        st.metric(
            "效率", f"{(1 - communication_overhead_ratio) * 100:.1f}%", f"考虑通信开销"
        )

        # 显示详细分解
        st.markdown("#### 时间分解")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("纯计算时间", f"{time_result['computation_time_hours']:.2f} 小时")
        with col2:
            st.metric("通信时间", f"{time_result['communication_time_hours']:.2f} 小时")

        progress_bar.progress(100)

    # 4. 带宽可行性检查
    with st.expander("### 4. 带宽可行性", expanded=True):
        if num_gpus > 1:
            bandwidth_result = check_bandwidth_feasibility(
                interconnect_type="nvlink"
                if "nvlink" in gpu_info["interconnect_type"].lower()
                else "pcie",
                bandwidth_gbps=gpu_info["interconnect_bandwidth_gpus"],
                parallel_strategy=ParallelStrategy(parallel_strategy),
                num_gpus=num_gpus,
                model_parameters_billion=model_info["parameters_billion"],
            )

            if bandwidth_result["feasible"]:
                st.success(
                    f"✅ 带宽可行！{gpu_info['interconnect_type']}({gpu_info['interconnect_bandwidth_gbps']}GB/s) + {parallel_strategy}策略可行。"
                )
                st.metric("效率", f"{bandwidth_result['efficiency'] * 100:.1f}%")
            else:
                st.warning(
                    f"⚠️ 带宽可能不足！{gpu_info['interconnect_type']}({gpu_info['interconnect_bandwidth_gbps']}GB/s) + {parallel_strategy}策略可能导致效率低于50%。"
                )
                st.metric("效率", f"{bandwidth_result['efficiency'] * 100:.1f}%")
                st.info(f"建议：考虑使用更高带宽的GPU或调整并行策略。")
        else:
            st.info("单GPU训练，无需检查带宽。")

    # 5. 推荐和总结
    st.markdown("---")
    st.markdown("## 💡 推荐和总结")

    # 保存当前配置到会话状态
    current_config = {
        "model_info": model_info,
        "gpu_info": gpu_info,
        "num_tokens": num_tokens,
        "batch_size": batch_size,
        "num_epochs": num_epochs,
        "optimizer": optimizer,
        "precision": precision,
        "parallel_strategy": parallel_strategy,
        "num_gpus": num_gpus,
    }

    # 保存计算结果到会话状态
    current_results = {
        "flops": flops_result,
        "memory": memory_result,
        "time": time_result,
        "bandwidth": bandwidth_result if num_gpus > 1 else None,
    }

    # 保存到会话状态
    st.session_state.current_config = current_config
    st.session_state.current_results = current_results

    st.markdown(
        f"""
        **配置总结**：
        - 模型：{model_info["name"]} ({model_info["parameters_billion"]}B参数）
        - GPU：{gpu_info["name"]} × {num_gpus}
        - 训练配置：{batch_size}批次/轮 × {num_epochs}轮，{precision}精度，{optimizer}优化器
        - 并行策略：{parallel_strategy.upper()}
        - 训练token：{num_tokens:.0f}

        **资源需求**：
        - 显存需求：{memory_result["total_memory_gb"]:.2f}GB
        - 训练时间：{time_result["hours"]:.2f}小时（{time_result["days"]:.2f}天）
        """
    )

    # 保存配置按钮
    st.markdown("---")
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("💾 保存此配置", type="secondary", key="save_config_button"):
            st.info("👉 请切换到【配置管理器】页面保存此配置")
            st.markdown(
                """
                **步骤**：
                1. 点击左侧导航栏的【配置管理器】
                2. 进入【保存配置】标签
                3. 输入配置名称和描述
                4. 点击【保存配置】按钮
                """
            )

    with col2:
        if st.button("📤 导出配置", type="secondary", key="export_config_button"):
            st.info("👉 请切换到【配置管理器】页面导出此配置")
            st.markdown(
                """
                **步骤**：
                1. 点击左侧导航栏的【配置管理器】
                2. 进入【导出/导入】标签
                3. 点击【导出为JSON】按钮
                4. 下载配置文件
                """
            )

"""Streamlit - GPU对比页面

提供GPU性能对比功能。
"""

import streamlit as st
from typing import Dict, Any, List

# 导入工具
from utils.state_manager import (
    get_compared_gpus,
    clear_compared_gpus,
    add_compared_gpu,
)
from components.charts import (
    create_gpu_comparison_chart,
    create_training_time_chart,
    create_memory_usage_chart,
    create_efficiency_comparison_chart,
)


def load_gpu_data() -> List[Dict[str, Any]]:
    """加载GPU数据"""
    try:
        from gpu_calculator.database import GPUManager

        gpu_manager = GPUManager()
        gpus = gpu_manager.get_all_gpus()
        gpu_list = []

        for gpu in gpus:
            # 潬换GPU对象为字典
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
                "power_tdp_watts": gpu.power.tdp_watts
                if hasattr(gpu.power, "tdp_watts")
                else 0,
            }
            gpu_list.append(gpu_dict)

        gpu_manager.close()
        return gpu_list
    except Exception as e:
        st.error(f"加载GPU数据失败: {e}")
        return []


def show():
    """显示GPU对比页面"""
    st.markdown("## 💾 GPU对比")

    # 初始化数据
    gpu_data = load_gpu_data()

    # 价格区域选择
    from models.gpu_pricing import PricingRegion

    st.markdown("---")
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("### 成本设置")
    with col2:
        price_region = st.selectbox(
            "价格区域",
            [e.value for e in PricingRegion],
            index=0,
            format_func=lambda x: x.replace("_", " ").title(),
        )

    region = PricingRegion(price_region)

    # 清空对比列表
    if st.button("🗑️ 清空对比列表"):
        clear_compared_gpus()
        st.rerun()

    # 第一部分：选择要对比的GPU
    st.markdown("---")
    st.markdown("### 选择要对比的GPU（最多4个）")

    gpu_options = {
        f"{gpu['name']} ({gpu['vram_gb']}GB, FP16: {gpu['fp16_tflops']}TFLOPS)": gpu[
            "gpu_id"
        ]
        for gpu in gpu_data
    }

    selected_gpus = st.multiselect(
        "选择GPU",
        list(gpu_options.keys()),
        default=list(gpu_options.keys())[:2],
        max_selections=4,
    )

    if selected_gpus:
        selected_gpu_ids = [gpu_options[name] for name in selected_gpus]
        for gpu_id in selected_gpu_ids:
            gpu_info = next(gpu for gpu in gpu_data if gpu["gpu_id"] == gpu_id)
            add_compared_gpu(gpu_info)

    # 第二部分：显示对比列表
    st.markdown("---")
    compared_gpus = get_compared_gpus()

    if compared_gpus:
        st.markdown("### 对比列表")

        # 创建对比表格
        comparison_table = {
            "名称": [],
            "显存 (GB)": [],
            "FP16性能 (TFLOPS)": [],
            "互联类型": [],
            "互联带宽 (GB/s)": [],
            "TDP (W)": [],
            "小时价格($)": [],
            "月价格($)": [],
        }

        # 导入价格模块
        from models.gpu_pricing import get_gpu_pricing

        for gpu in compared_gpus:
            comparison_table["名称"].append(gpu["name"])
            comparison_table["显存 (GB)"].append(f"{gpu['vram_gb']:.0f}")
            comparison_table["FP16性能 (TFLOPS)"].append(
                f"{gpu['fp16_tflops']:.1f}" if gpu["fp16_tflops"] else "N/A"
            )
            comparison_table["互联类型"].append(gpu["interconnect_type"])
            comparison_table["互联带宽 (GB/s)"].append(
                f"{gpu['interconnect_bandwidth_gbps']:.0f}"
                if gpu["interconnect_bandwidth_gbps"] > 0
                else "N/A"
            )
            comparison_table["TDP (W)"].append(gpu["power_tdp_watts"])

            # 获取价格
            pricing = get_gpu_pricing(gpu["gpu_id"], region)
            if pricing and pricing.hourly_price_usd:
                comparison_table["小时价格($)"].append(
                    f"${pricing.hourly_price_usd:.2f}"
                )
                comparison_table["月价格($)"].append(
                    f"${pricing.monthly_price_usd:.0f}"
                )
            else:
                comparison_table["小时价格($)"].append("N/A")
                comparison_table["月价格($)"].append("N/A")

        st.dataframe(
            comparison_table,
            use_container_width=True,
            hide_index=True,
        )

        # 删除GPU按钮
        for i, gpu in enumerate(compared_gpus):
            if st.button(f"🗑️ 移除 {gpu['name']}", key=f"remove_{i}"):
                compared_gpus.pop(i)
                clear_compared_gpus()
                for gpu in compared_gpus:
                    add_compared_gpu(gpu)
                st.rerun()
                break

    # 第三部分：性能对比图表
    if compared_gpus and len(compared_gpus) >= 2:
        st.markdown("---")
        st.markdown("### 性能对比图表")

        tab1, tab2, tab3, tab4 = st.tabs(
            ["整体对比", "训练时间对比", "显存使用对比", "成本对比"]
        )

        with tab1:
            # 整体对比图
            fig = create_gpu_comparison_chart(compared_gpus)
            st.plotly_chart(fig, use_container_width=True)

        with tab2:
            # 训练时间对比图（假设LLaMA 70B，2T tokens）
            num_tokens = 2_000_000_000_000
            training_times = []
            for gpu in compared_gpus:
                if gpu["fp16_tflops"]:
                    # 简化计算
                    gpu_tflops = gpu["fp16_tflops"] * 1e12
                    total_flops = 6 * 70e9 * num_tokens
                    hours = total_flops / (gpu_tflops * 0.35) / 3600
                    training_times.append(hours)
                else:
                    training_times.append(None)

            fig = create_training_time_chart(compared_gpus, training_times)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("部分GPU缺少性能数据，无法生成训练时间对比图。")

        with tab3:
            # 显存使用对比图（假设LLaMA 70B，batch_size=1）
            memory_usage = []
            for gpu in compared_gpus:
                # 简化计算：70B参数约140GB
                base_memory = 140.0
                if gpu["vram_gb"] >= base_memory:
                    memory_usage.append(base_memory)
                else:
                    memory_usage.append(gpu["vram_gb"])

            fig = create_memory_usage_chart(compared_gpus, memory_usage)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("无法生成显存使用对比图。")

        with tab4:
            # 成本对比图
            from models.gpu_pricing import get_gpu_pricing, calculate_training_cost

            st.markdown("#### 云服务成本对比")

            # 训练时长设置
            training_hours = st.slider(
                "训练时长（小时）",
                min_value=1,
                max_value=10000,
                value=100,
                step=1,
            )
            num_gpus = st.slider(
                "GPU数量",
                min_value=1,
                max_value=128,
                value=1,
                step=1,
            )

            # 计算成本
            gpu_names = []
            hourly_costs = []
            total_costs = []

            for gpu in compared_gpus:
                gpu_names.append(gpu["name"])
                pricing = get_gpu_pricing(gpu["gpu_id"], region)

                if pricing and pricing.hourly_price_usd:
                    cost = calculate_training_cost(
                        gpu_id=gpu["gpu_id"],
                        num_gpus=num_gpus,
                        training_hours=training_hours,
                        region=region,
                    )
                    hourly_costs.append(cost.get("hourly_cost_usd", 0))
                    total_costs.append(cost.get("total_cost_usd", 0))
                else:
                    hourly_costs.append(0)
                    total_costs.append(0)

            # 创建成本对比图
            fig = {
                "data": [
                    {
                        "x": gpu_names,
                        "y": total_costs,
                        "type": "bar",
                        "name": "总成本",
                        "marker": {"color": "#667eea"},
                    }
                ],
                "layout": {
                    "title": f"训练成本对比（{training_hours}小时 × {num_gpus}GPU）",
                    "xaxis": {"title": "GPU"},
                    "yaxis": {"title": "成本（美元）"},
                    "hovermode": "x unified",
                },
            }

            st.plotly_chart(fig, use_container_width=True)

            # 成本明细表
            cost_table = {
                "GPU": gpu_names,
                "小时成本 ($)": [f"${c:.2f}" for c in hourly_costs],
                f"{training_hours}小时成本 ($)": [f"${c:.2f}" for c in total_costs],
            }
            st.dataframe(cost_table, use_container_width=True, hide_index=True)

    # 第四部分：快速性能评估
    if compared_gpus and len(compared_gpus) >= 2:
        st.markdown("---")
        st.markdown("### 快速性能评估")

        # 计算各项评分
        for gpu in compared_gpus:
            with st.expander(f"### {gpu['name']}"):
                st.markdown("#### 性能评分")

                # 基于FP16性能
                if gpu["fp16_tflops"]:
                    flops_score = min(
                        100, gpu["fp16_tflops"] / 20
                    )  # 2000 TFLOPS = 100分
                    st.metric("FP16性能评分", f"{flops_score:.0f} / 100")
                else:
                    st.info("缺少FP16性能数据，无法计算性能评分。")

                # 基于显存
                if gpu["vram_gb"]:
                    memory_score = min(
                        100, gpu["vram_gb"] / 1.41 * 100
                    )  # 141GB = 100分
                    st.metric("显存评分", f"{memory_score:.0f} / 100")

                # 基于带宽
                if gpu["interconnect_bandwidth_gbps"] > 0:
                    bandwidth_score = min(
                        100, gpu["interconnect_bandwidth_gbps"] / 9.0 * 100
                    )  # 900GB/s = 100分
                    st.metric("带宽评分", f"{bandwidth_score:.0f} / 100")

                # 综合评分
                if (
                    gpu["fp16_tflops"]
                    and gpu["vram_gb"]
                    and gpu["interconnect_bandwidth_gbps"] > 0
                ):
                    overall_score = (
                        flops_score * 0.4 + memory_score * 0.3 + bandwidth_score * 0.3
                    )
                    st.metric("综合评分", f"{overall_score:.1f} / 100")

                # 推荐场景
                st.markdown("**推荐场景**：")
                if gpu["vram_gb"] >= 80 and gpu["fp16_tflops"] >= 600:
                    st.success("✅ 大模型训练")
                elif gpu["vram_gb"] >= 24 and gpu["fp16_tslops"] >= 100:
                    st.success("✅ 中等模型训练")
                elif gpu["vram_gb"] >= 16:
                    st.info("ℹ️ 小模型训练或推理")
                else:
                    st.warning("⚠️ 仅推理用途")

                # 带宽场景推荐
                if gpu["interconnect_bandwidth_gbps"] >= 600:
                    st.success("✅ 适合多卡并行训练")
                elif gpu["interconnect_bandwidth_gbps"] >= 400:
                    st.info("ℹ️ 中等规模多卡训练")
                elif gpu["interconnect_bandwidth_gbps"] > 0:
                    st.warning("⚠️ 适合单卡训练或小规模多卡")
                else:
                    st.error("❌ 不适合多卡训练")

    # 第五部分：成本估算（简化）
    if compared_gpus and len(compared_gpus) >= 2:
        st.markdown("---")
        st.markdown("### 成本估算（简化的）")

        st.info("注意：以下成本为云服务商参考价格，实际价格可能不同。")

        cost_table = {
            "GPU名称": [],
            "AWS ($/小时）": [],
            "GCP ($/小时）": [],
            "Azure ($/小时）": [],
        }

        for gpu in compared_gpus:
            cost_table["GPU名称"].append(gpu["name"])

            # 简化成本估算
            if gpu["fp16_tflops"] and gpu["fp16_tflops"] >= 600:
                # 高性能GPU，假设每小时成本
                aws_cost = 3.91 if "H100" in gpu["name"] else 3.00
                gcp_cost = 3.00 if "H100" in gpu["name"] else 2.50
                azure_cost = 3.82 if "H100" in gpu["name"] else 3.50
            elif gpu["fp16_tslops"] and gpu["fp16_tflops"] >= 300:
                # 中等性能GPU
                aws_cost = 3.50 if "A100" in gpu["name"] else 2.00
                gcp_cost = 3.00 if "A100" in gpu["name"] else 2.00
                azure_cost = 3.50 if "A100" in gpu["name"] else 3.00
            else:
                # 低性能GPU
                aws_cost = 1.50
                gcp_cost = 1.00
                azure_cost = 1.20

            cost_table["AWS ($/小时）"].append(f"{aws_cost:.2f}")
            cost_table["GCP ($/小时）"].append(f"{gcp_cost:.2f}")
            cost_table["Azure ($/小时）"].append(f"{azure_cost:.2f}")

        st.dataframe(
            cost_table,
            use_container_width=True,
            hide_index=True,
        )

        # 成本估算示例
        st.markdown("**成本估算示例（训练LLaMA 70B 2T tokens，8卡）**")

        col1, col2 = st.columns(2)

        with col1:
            selected_gpu_for_cost = st.selectbox(
                "选择GPU用于成本计算",
                [gpu["name"] for gpu in compared_gpus],
                index=0,
            )

        with col2:
            num_gpus = st.number_input(
                "GPU数量",
                min_value=1,
                max_value=1024,
                value=8,
                step=1,
            )

        if st.button("💰 计算成本"):
            gpu_info = next(
                (gpu for gpu in compared_gpus if gpu["name"] == selected_gpu_for_cost),
                None,
            )

            if gpu_info and gpu_info["fp16_tflops"]:
                # 计算训练时间
                total_flops = 6 * 70e9 * 2e12
                gpu_tflops = gpu_info["fp16_tflops"] * 1e12
                training_hours = total_flops / (num_gpus * gpu_tflops * 0.35) / 3600

                # 计算成本（使用AWS价格作为示例）
                if gpu_info["fp16_tflops"] >= 600:
                    cost_per_hour = 3.91
                elif gpu_info["fp16_tflops"] >= 300:
                    cost_per_hour = 3.50
                else:
                    cost_per_hour = 1.50

                total_cost = training_hours * cost_per_hour * num_gpus

                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        "训练时间",
                        f"{training_hours:.1f} 小时",
                        f"≈ {training_hours / 24:.1f} 天",
                    )
                    st.metric("单GPU/小时成本", f"${cost_per_hour:.2f}")

                with col2:
                    st.metric("总成本", f"${total_cost:,.2f}", f"×{num_gpus}张GPU")

                # 显示成本分解
                st.markdown("**成本分解**：")
                st.markdown(
                    f"""
                    - 训练时间：{training_hours:.1f}小时
                    - 单GPU/小时成本：${cost_per_hour:.2f}
                    - GPU数量：{num_gpus}张
                    - 总成本：${total_cost:,.2f}

                    **说明**：
                    - 成本基于云服务商参考价格
                    - 实际价格可能有所不同
                    - 不包含网络、存储等额外成本
                    """
                )
            else:
                st.warning("请选择有性能数据的GPU。")

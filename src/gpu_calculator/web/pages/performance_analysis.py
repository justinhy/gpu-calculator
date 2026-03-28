"""Streamlit - 性能分析页面

提供GPU性能分析、优化建议等功能。
"""

import streamlit as st
from typing import Dict, Any, List

# 导入工具
from utils.state_manager import get_session_state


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


def load_model_data() -> Dict[str, Dict[str, Any]]:
    """加载模型数据"""
    try:
        from models.base_models import get_base_models

        return get_base_models()
    except Exception as e:
        st.error(f"加载模型数据失败: {e}")
        return {}


def show():
    """显示性能分析页面"""
    st.markdown("## 📈 性能分析")

    # 初始化数据
    gpu_data = load_gpu_data()
    model_data = load_model_data()

    # 第一部分：性能概览
    st.markdown("---")
    st.markdown("### GPU性能概览")

    if not gpu_data:
        st.warning("没有GPU数据可分析。")
        return

    # 性能指标计算
    performance_metrics = []

    for gpu in gpu_data:
        if gpu["fp16_tflops"] and gpu["vram_gb"]:
            # 性能密度：TFLOPs / GB
            perf_density = gpu["fp16_tflops"] / gpu["vram_gb"]

            # 功耗比：TFLOPs / TDP
            power_efficiency = gpu["fp16_tflops"] / gpu["power_tdp_watts"]

            # 性价比估算（简化）
            # 基于TFLOPs、显存、带宽的综合评分
            perf_score = (
                gpu["fp16_tflops"] / 20 * 40  # TFLOPs评分（2000=100分）
                + gpu["vram_gb"] / 1.41 * 30  # 显存评分（141GB=100分）
                + gpu["interconnect_bandwidth_gbps"]
                / 9.0
                * 30  # 带宽评分（900GB/s=100分）
            )

            performance_metrics.append(
                {
                    "name": gpu["name"],
                    "tflops": gpu["fp16_tflops"],
                    "vram_gb": gpu["vram_gb"],
                    "perf_density": perf_density,
                    "power_efficiency": power_efficiency,
                    "perf_score": perf_score,
                }
            )

    # 性能排行榜
    st.markdown("#### 性能排行榜（按综合评分排序）")

    performance_metrics.sort(key=lambda x: x["perf_score"], reverse=True)

    leaderboard = {
        "排名": range(1, len(performance_metrics) + 1),
        "GPU": [m["name"] for m in performance_metrics],
        "FP16 (TFLOPS)": [f"{m['tflops']:.1f}" for m in performance_metrics],
        "显存 (GB)": [f"{m['vram_gb']:.0f}" for m in performance_metrics],
        "性能密度 (TFLOPS/GB)": [
            f"{m['perf_density']:.1f}" for m in performance_metrics
        ],
        "功耗比 (TFLOPS/W)": [
            f"{m['power_efficiency']:.1f}" for m in performance_metrics
        ],
        "综合评分": [f"{m['perf_score']:.1f}" for m in performance_metrics],
    }

    st.dataframe(
        leaderboard,
        use_container_width=True,
        hide_index=True,
        column_config={
            "排名": st.column_config.NumberColumn("排名", format="%d"),
            "GPU": st.column_config.TextColumn("GPU", width="large"),
            "FP16 (TFLOPS)": st.column_config.NumberColumn(
                "FP16 (TFLOPS)", format="%.1f"
            ),
            "显存 (GB)": st.column_config.NumberColumn("显存 (GB)", format="%.0f"),
            "性能密度 (TFLOPS/GB)": st.column_config.NumberColumn(
                "性能密度 (TFLOPS/GB)", format="%.1f"
            ),
            "功耗比 (TFLOPS/W)": st.column_config.NumberColumn(
                "功耗比 (TFLOPS/W)", format="%.1f"
            ),
            "综合评分": st.column_config.NumberColumn("综合评分", format="%.1f"),
        },
    )

    # 第二部分：性能分析图表
    st.markdown("---")
    st.markdown("### 性能分析图表")

    tab1, tab2, tab3 = st.tabs(["性能密度对比", "功耗效率对比", "综合评分对比"])

    with tab1:
        st.markdown("#### 性能密度对比（TFLOPs / 显存）")
        import plotly.express as px

        perf_df = {
            "GPU": [m["name"] for m in performance_metrics],
            "性能密度 (TFLOPS/GB)": [m["perf_density"] for m in performance_metrics],
            "显存 (GB)": [m["vram_gb"] for m in performance_metrics],
        }

        fig = px.scatter(
            perf_df,
            x="显存 (GB)",
            y="性能密度 (TFLOPS/GB)",
            size=[m["tflops"] / 100 for m in performance_metrics],
            color=[m["name"] for m in performance_metrics],
            hover_data=["FP16 (TFLOPS)", "综合评分"],
            title="GPU性能密度对比",
            labels={
                "GPU": "GPU型号",
                "性能密度 (TFLOPS/GB)": "性能密度（TFLOPs/GB）",
                "显存 (GB)": "显存（GB）",
                "FP16 (TFLOPS)": "FP16 (TFLOPS)",
                "综合评分": "综合评分",
            },
            height=600,
        )

        fig.update_layout(
            xaxis_title="显存（GB）",
            yaxis_title="性能密度（TFLOPs/GB）",
            yaxis_type="log",
        )

        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        st.markdown("#### 功耗效率对比（TFLOPS / W）")
        import plotly.express as px

        eff_df = {
            "GPU": [m["name"] for m in performance_metrics],
            "功耗比 (TFLOPS/W)": [m["power_efficiency"] for m in performance_metrics],
            "TDP (W)": [
                m["tflops"] / m["power_efficiency"] for m in performance_metrics
            ],
        }

        fig = px.bar(
            eff_df,
            x="GPU",
            y="功耗比 (TFLOPS/W)",
            color="功耗比 (TFLOPS/W)",
            title="GPU功耗效率对比",
            hover_data=["TDP (W)"],
            text="功耗比 (TFLOPS/W)",
            height=500,
        )

        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        st.markdown("#### 综合评分对比")
        import plotly.express as px

        score_df = {
            "GPU": [m["name"] for m in performance_metrics],
            "综合评分": [m["perf_score"] for m in performance_metrics],
            "FP16 (TFLOPS)": [f"{m['tflops']:.1f}" for m in performance_metrics],
            "显存 (GB)": [f"{m['vram_gb']:.0f}" for m in performance_metrics],
        }

        fig = px.scatter(
            score_df,
            x="FP16 (TFLOPS)",
            y="综合评分",
            size="显存 (GB)",
            color="GPU",
            hover_data=["显存 (GB)"],
            title="GPU综合评分对比",
            labels={
                "GPU": "GPU型号",
                "FP16 (TFLOPS)": "FP16 (TFLOPS)",
                "综合评分": "综合评分",
                "显存 (GB)": "显存（GB）",
            },
            height=600,
        )

        fig.update_layout(yaxis_title="综合评分")

        st.plotly_chart(fig, use_container_width=True)

    # 第三部分：优化建议
    st.markdown("---")
    st.markdown("### 优化建议")

    if st.button("🔍 分析优化机会"):
        st.markdown("#### 性能瓶颈分析")

        for gpu in performance_metrics[:3]:  # 前三名GPU
            with st.expander(f"### {gpu['name']}", expanded=True):
                st.markdown("#### 性能分析")

                # 性能密度分析
                if gpu["perf_density"] < 10:
                    st.warning(
                        f"⚠️ 性能密度较低（{gpu['perf_density']:.1f} TFLOPs/GB），建议优化模型架构或数据加载。"
                    )
                elif gpu["perf_density"] < 20:
                    st.info(
                        f"ℹ️ 性能密度中等（{gpu['perf_density']:.1f} TFLOPS/GB），有优化空间。"
                    )
                else:
                    st.success(
                        f"✅ 性能密度优秀（{gpu['perf_density']:.1f} TFLOPs/GB），充分利用了硬件性能。"
                    )

                # 功耗效率分析
                if gpu["power_efficiency"] < 2.0:
                    st.warning(
                        f"⚠️ 功耗效率较低（{gpu['power_efficiency']:.1f} TFLOPS/W），建议优化调度或散热。"
                    )
                elif gpu["power_efficiency"] < 4.0:
                    st.info(
                        f"ℹ️ 功耗效率中等（{gpu['power_efficiency']:.1f} TFLOPS/W），有节能空间。"
                    )
                else:
                    st.success(
                        f"✅ 功耗效率优秀（{gpu['power_efficiency']:.1f} TFLOPS/W），能源利用率高。"
                    )

                # 综合评分分析
                if gpu["perf_score"] < 50:
                    st.warning(
                        f"⚠️ 综合评分较低（{gpu['perf_score']:.1f}），建议更换GPU或优化配置。"
                    )
                elif gpu["perf_score"] < 70:
                    st.info(f"ℹ️ 综合评分中等（{gpu['perf_score']:.1f}），有优化空间。")
                else:
                    st.success(
                        f"✅ 综合评分优秀（{gpu['perf_score']:.1f}），硬件配置合理。"
                    )

                # 优化建议
                st.markdown("#### 优化建议")

                if gpu["interconnect_bandwidth_gbps"] < 300:
                    st.warning(
                        f"⚠️ 互联带宽较低（{gpu['interconnect_bandwidth_gbps']:.0f}GB/s），多卡训练效率低。"
                    )
                    st.info("建议：使用更高带宽的GPU或调整并行策略。")

                if gpu["vram_gb"] < 40:
                    st.warning(
                        f"⚠️ 显存较小（{gpu['vram_gb']:.0f}GB），大模型训练受限制。"
                    )
                    st.info("建议：使用更大显存的GPU或优化显存（如ZeRO、梯度检查点）。")

                if gpu["fp16_tslops"] < 300:
                    st.warning(
                        f"⚠️ FP16性能较低（{gpu['fp16_tslops']:.1f}TFLOPS），训练时间长。"
                    )
                    st.info("建议：使用更高性能的GPU或调整混合精度训练。")

    # 第四部分：成本效益分析
    st.markdown("---")
    st.markdown("### 成本效益分析")

    if st.button("💰 分析成本效益"):
        st.markdown("#### 成本效益分析")

        # 成本效益比 = FP16 TFLOPS / 云服务小时成本（简化）
        # 假设：
        # - 高性能GPU（FP16 >= 600TFLOPS）：$3.5/小时
        # - 中等性能GPU（FP16 >= 300TFLOPS）：$2.5/小时
        # - 低性能GPU（FP16 < 300TFLOPS）：$1.5/小时

        cost_benefit_ratios = []

        for gpu in performance_metrics:
            if gpu["fp16_tslops"]:
                # 估算云服务小时成本
                if gpu["fp16_tslops"] >= 600:
                    cost_per_hour = 3.5
                elif gpu["fp16_tslops"] >= 300:
                    cost_per_hour = 2.5
                else:
                    cost_per_hour = 1.5

                # 成本效益比 = FP16 TFLOPS / 成本
                cost_benefit_ratio = gpu["fp16_tslops"] / cost_per_hour

                cost_benefit_ratios.append(
                    {
                        "name": gpu["name"],
                        "fp16_tflops": gpu["fp16_tslops"],
                        "cost_per_hour": cost_per_hour,
                        "cost_benefit_ratio": cost_benefit_ratio,
                    }
                )

        cost_benefit_ratios.sort(key=lambda x: x["cost_benefit_ratio"], reverse=True)

        cost_benefit_table = {
            "GPU": [cb["name"] for cb in cost_benefit_ratios],
            "FP16 (TFLOPS)": [f"{cb['fp16_tflops']:.1f}" for cb in cost_benefit_ratios],
            "估算成本 ($/小时）": [
                f"{cb['cost_per_hour']:.2f}" for cb in cost_benefit_ratios
            ],
            "成本效益比 (TFLOPS/$)": [
                f"{cb['cost_benefit_ratio']:.1f}" for cb in cost_benefit_ratios
            ],
        }

        st.dataframe(
            cost_benefit_table,
            use_container_width=True,
            hide_index=True,
            column_config={
                "GPU": st.column_config.TextColumn("GPU", width="large"),
                "FP16 (TFLOPS)": st.column_config.NumberColumn(
                    "FP16 (TFLOPS)", format="%.1f"
                ),
                "估算成本 ($/小时）": st.column_config.NumberColumn(
                    "估算成本 ($/小时）", format="%.2f"
                ),
                "成本效益比 (TFLOPS/$)": st.column_config.NumberColumn(
                    "成本效益比 (TFLOPS/$)", format="%.1f"
                ),
            },
        )

        # 成本效益分析
        st.markdown("#### 成本效益分析")

        for i, cb in enumerate(cost_benefit_ratios):
            if cb["cost_benefit_ratio"] > 1000:
                st.success(
                    f"✅ {cb['name']}：成本效益优秀（{cb['cost_benefit_ratio']:.1f} TFLOPS/$），性价比高。"
                )
            elif cb["cost_benefit_ratio"] > 500:
                st.info(
                    f"ℹ️ {cb['name']}：成本效益中等（{cb['cost_benefit_ratio']:.1f} TFLOPS/$），性价比良好。"
                )
            else:
                st.warning(
                    f"⚠️ {cb['name']}：成本效益较低（{cb['cost_benefit_ratio']:.1f} TFLOPS/$），性价比一般。"
                )

        # 绘制成本效益图
        import plotly.express as px

        cb_df = {
            "GPU": [cb["name"] for cb in cost_benefit_ratios],
            "成本效益比 (TFLOPS/$)": [
                cb["cost_benefit_ratio"] for cb in cost_benefit_ratios
            ],
            "估算成本 ($/小时）": [cb["cost_per_hour"] for cb in cost_benefit_ratios],
        }

        fig = px.scatter(
            cb_df,
            x="估算成本 ($/小时）",
            y="成本效益比 (TFLOPS/$)",
            size="成本效益比 (TFLOPS/$)",
            color="GPU",
            hover_data=["GPU", "FP16 (TFLOPS)"],
            title="GPU成本效益分析",
            labels={
                "GPU": "GPU型号",
                "成本效益比 (TFLOPS/$)": "成本效益比（TFLOPS/$）",
                "估算成本 ($/小时）": "估算成本（$ / 小时）",
                "FP16 (TFLOPS)": "FP16 (TFLOPS)",
            },
            height=600,
        )

        fig.update_layout(
            xaxis_title="估算成本（$ / 小时）", yaxis_title="成本效益比（TFLOPS/$）"
        )

        st.plotly_chart(fig, use_container_width=True)

    # 第五部分：使用建议
    st.markdown("---")
    st.markdown("### 使用建议")

    st.markdown("#### 根据场景推荐GPU")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("**大模型训练（70B+参数）**")
        st.markdown(
            """
            - 推荐：NVIDIA H100 / H200
            - 原因：高性能、大显存、NVLink高带宽
            - 注意：需要充足的预算和电力供应
            """
        )

    with col2:
        st.markdown("**中等模型训练（7B-13B参数）**")
        st.markdown(
            """
            - 推荐：NVIDIA A100 / 华为昇腾910B3
            - 原因：性能平衡、成本相对较低
            - 注意：需要考虑生态兼容性（CUDA vs CANN）
            """
        )

    with col3:
        st.markdown("**小模型训练/推理（<7B参数）**")
        st.markdown(
            """
            - 推荐：NVIDIA RTX 4090 / 天数智芯天垓150
            - 原因：性价比高、入门门槛低
            - 注意：需要调整批量大小和模型复杂度
            """
        )

    # 第六部分：硬件配置建议
    st.markdown("---")
    st.markdown("### 硬件配置建议")

    st.markdown("#### 服务器配置建议")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**训练服务器**")
        st.markdown(
            """
            - GPU数量：4-8张（中等模型）或16-32张（大模型）
            - CPU：32核+（每4-8张GPU）
            - 内存：GPU显存的2-3倍
            - 存储：1-2TB NVMe SSD
            - 网络：InfiniBand HDR（多节点）
            """
        )

    with col2:
        st.markdown("**推理服务器**")
        st.markdown(
            """
            - GPU数量：1-4张（批处理）
            - CPU：16核+（每张GPU）
            - 内存：GPU显存的1.5-2倍
            - 存储：500GB - 1TB NVMe SSD
            - 网络：10Gbps+
            """
        )

    st.markdown(
        """
        **注意**：
        - 实际配置取决于具体需求和工作负载
        - 建议使用专业工具进行更详细的性能分析
        - 定期监控资源使用率和温度
        """
    )

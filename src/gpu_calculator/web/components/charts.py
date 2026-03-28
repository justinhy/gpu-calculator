"""Streamlit Web UI - 图表组件

提供数据可视化图表。
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd


def create_gpu_comparison_chart(gpu_data):
    """创建GPU对比图表

    Args:
        gpu_data: GPU数据列表
    """
    if not gpu_data:
        st.warning("没有GPU数据可显示")
        return None

    # 转换为DataFrame
    df = pd.DataFrame(gpu_data)

    # 创建对比图
    fig = go.Figure()

    # 添加条形图
    fig.add_trace(
        go.Bar(
            name="FP16性能 (TFLOPS)",
            x=df["name"],
            y=df["fp16_tflops"],
            marker_color="rgb(55, 83, 109)",
        )
    )

    fig.add_trace(
        go.Bar(
            name="显存 (GB)",
            x=df["name"],
            y=df["vram_gb"],
            marker_color="rgb(171, 99, 250)",
        )
    )

    fig.add_trace(
        go.Bar(
            name="互联带宽 (GB/s)",
            x=df["name"],
            y=df["interconnect_bandwidth_gbps"],
            marker_color="rgb(25, 211, 248)",
        )
    )

    fig.update_layout(
        title="GPU性能对比",
        xaxis_title="GPU型号",
        yaxis_title="数值",
        barmode="group",
        height=500,
    )

    return fig


def create_training_time_chart(gpu_data, training_times):
    """创建训练时间对比图表

    Args:
        gpu_data: GPU数据列表
        training_times: 训练时间列表（小时）
    """
    if not gpu_data or not training_times:
        st.warning("没有数据可显示")
        return None

    # 创建DataFrame
    df = pd.DataFrame(
        {
            "name": [gpu["name"] for gpu in gpu_data],
            "training_time_hours": training_times,
            "training_time_days": [t / 24 for t in training_times],
        }
    )

    # 创建散点图
    fig = px.scatter(
        df,
        x="name",
        y="training_time_hours",
        size=[gpu["vram_gb"] for gpu in gpu_data],
        color=[gpu["interconnect_bandwidth_gbps"] for gpu in gpu_data],
        hover_data=["training_time_days"],
        title="训练时间对比（圆圈大小=显存，颜色=带宽）",
        labels={
            "name": "GPU",
            "training_time_hours": "训练时间（小时）",
            "training_time_days": "训练时间（天）",
            "vram_gb": "显存",
            "interconnect_bandwidth_gbps": "带宽",
        },
        height=500,
    )

    fig.update_layout(yaxis_type="log")

    return fig


def create_memory_usage_chart(gpu_data, memory_usage):
    """创建显存使用对比图表

    Args:
        gpu_data: GPU数据列表
        memory_usage: 显存使用列表（GB）
    """
    if not gpu_data or not memory_usage:
        st.warning("没有数据可显示")
        return None

    # 创建DataFrame
    df = pd.DataFrame(
        {
            "name": [gpu["name"] for gpu in gpu_data],
            "memory_usage_gb": memory_usage,
            "vram_gb": [gpu["vram_gb"] for gpu in gpu_data],
            "utilization_pct": [
                usage / gpu["vram_gb"] * 100
                for gpu, usage in zip(gpu_data, memory_usage)
            ],
        }
    )

    # 创建条形图
    fig = go.Figure()

    # 添加显存使用条形
    fig.add_trace(
        go.Bar(
            name="显存使用 (GB)",
            x=df["name"],
            y=df["memory_usage_gb"],
            marker_color="rgb(55, 83, 109)",
        )
    )

    # 添加显存总量条形
    fig.add_trace(
        go.Bar(
            name="显存总量 (GB)",
            x=df["name"],
            y=df["vram_gb"],
            marker_color="rgba(171, 99, 250, 0.3)",
        )
    )

    fig.update_layout(
        title="显存使用对比",
        xaxis_title="GPU型号",
        yaxis_title="显存（GB）",
        barmode="group",
        height=500,
    )

    return fig


def create_efficiency_comparison_chart(gpu_data, efficiencies):
    """创建效率对比图表

    Args:
        gpu_data: GPU数据列表
        efficiencies: 效率列表（百分比）
    """
    if not gpu_data or not efficiencies:
        st.warning("没有数据可显示")
        return None

    # 创建DataFrame
    df = pd.DataFrame(
        {
            "name": [gpu["name"] for gpu in gpu_data],
            "efficiency_pct": efficiencies,
            "interconnect_bandwidth_gbps": [
                gpu["interconnect_bandwidth_gbps"] for gpu in gpu_data
            ],
        }
    )

    # 创建饼图
    fig = px.pie(
        df,
        values="efficiency_pct",
        names="name",
        color="interconnect_bandwidth_gbps",
        title="GPU效率对比（按效率）",
        color_discrete_map=px.colors.qualitative.Pastel,
        hole=0.3,
    )

    fig.update_traces(
        textposition="inside",
        textinfo="label+percent",
    )

    return fig

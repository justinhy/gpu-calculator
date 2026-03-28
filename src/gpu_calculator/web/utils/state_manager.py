"""Streamlit状态管理工具

提供会话状态的保存和加载功能。
"""

import streamlit as st

# 会话状态键
SESSION_STATE_KEY = "gpu_calculator_session_state"


def get_session_state():
    """获取会话状态"""
    if SESSION_STATE_KEY not in st.session_state:
        # 初始化默认状态
        st.session_state[SESSION_STATE_KEY] = {
            "selected_model": None,
            "selected_gpu": None,
            "training_config": {
                "num_tokens": 2_000_000_000_000,  # 2T tokens
                "batch_size": 1,
                "num_epochs": 1,
                "optimizer": "adamw",
                "precision": "bf16",
                "parallel_strategy": "tp",
            },
            "calculation_results": {},
            "compared_gpus": [],
        }
    return st.session_state[SESSION_STATE_KEY]


def set_session_state(key, value):
    """设置会话状态"""
    session_state = get_session_state()
    session_state[key] = value
    st.session_state[SESSION_STATE_KEY] = session_state


def clear_session_state():
    """清空会话状态"""
    if SESSION_STATE_KEY in st.session_state:
        del st.session_state[SESSION_STATE_KEY]
    get_session_state()  # 重新初始化


def get_training_config():
    """获取训练配置"""
    return get_session_state().get("training_config", {})


def set_training_config(config):
    """设置训练配置"""
    set_session_state("training_config", config)


def get_calculation_results():
    """获取计算结果"""
    return get_session_state().get("calculation_results", {})


def set_calculation_results(results):
    """设置计算结果"""
    set_session_state("calculation_results", results)


def get_compared_gpus():
    """获取对比GPU列表"""
    return get_session_state().get("compared_gpus", [])


def add_compared_gpu(gpu_info):
    """添加GPU到对比列表"""
    compared_gpus = get_compared_gpus()
    compared_gpus.append(gpu_info)
    set_session_state("compared_gpus", compared_gpus)


def clear_compared_gpus():
    """清空对比GPU列表"""
    set_session_state("compared_gpus", [])

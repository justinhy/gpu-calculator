"""Streamlit Web UI - 页面包"""

# 导出页面
from .quick_calculator import show as show_quick_calculator
from .model_comparison import show as show_model_comparison
from .gpu_comparison import show as show_gpu_comparison
from .performance_analysis import show as show_performance_analysis

__all__ = [
    "show_quick_calculator",
    "show_model_comparison",
    "show_gpu_comparison",
    "show_performance_analysis",
]

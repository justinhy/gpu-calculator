"""GPU算力计算工具 - CLI主入口

提供命令行界面，支持单次计算、批量计算和配置管理。
"""

import sys
import os
from typing import Optional

# 添加src目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.dirname(os.path.dirname(current_dir))
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint

# 创建应用
app = typer.Typer(
    name="gpu-calc",
    help="GPU算力计算工具 - 智能计算GPU训练需求和性能对比",
    add_completion=False,
    no_args_is_help=True,
)

# 控制台
console = Console()


def show_banner():
    """显示欢迎横幅"""
    panel = Panel(
        """
[bold cyan]GPU算力计算工具[/bold cyan]
[dim]智能计算GPU训练需求和性能对比[/dim]

[green]版本[/green]: v1.0  [green]阶段[/green]: Phase 1 MVP
    """,
        border_style="cyan",
        padding=(1, 2),
    )
    console.print(panel)


@app.callback()
def main(
    verbose: bool = typer.Option(False, "--verbose", "-v", help="显示详细输出"),
    version: bool = typer.Option(False, "--version", help="显示版本信息"),
):
    """
    GPU算力计算工具 - 智能计算GPU训练需求和性能对比
    """
    if version:
        console.print("[bold green]GPU算力计算工具 v1.0[/bold green]")
        console.print("[dim]Phase 1 MVP[/dim]")
        raise typer.Exit()

    if verbose:
        import logging

        logging.basicConfig(level=logging.DEBUG)


# 导入命令模块
try:
    from commands.calculate import calculate_cmd
    app.add_typer(calculate_cmd, name="calculate", help="单次计算GPU训练资源需求")
except ImportError as e:
    console.print(f"[yellow]⚠️  无法导入calculate命令: {e}[/yellow]")

try:
    from commands.batch import batch_cmd
    app.add_typer(batch_cmd, name="batch", help="批量计算GPU训练资源需求")
except ImportError:
    # 批量命令模块还未实现，静默跳过
    pass


# 快捷命令
@app.command()
def gpu_list():
    """列出所有支持的GPU"""
    from gpu_calculator.database import GPUManager

    try:
        console.print("\n[bold cyan]支持的GPU列表[/bold cyan]\n")

        gpu_manager = GPUManager()
        gpus = gpu_manager.get_all_gpus()

        # 创建表格
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("ID", style="dim", width=30)
        table.add_column("名称", style="cyan")
        table.add_column("显存(GB)", justify="right")
        table.add_column("FP16 TFLOPS", justify="right")
        table.add_column("互联类型", style="yellow")

        for gpu in gpus:
            interconnect = (
                gpu.interconnect.interconnect_type
                if hasattr(gpu.interconnect, "interconnect_type")
                else "N/A"
            )
            bandwidth = (
                gpu.interconnect.interconnect_bandwidth_gbps
                if hasattr(gpu.interconnect, "interconnect_bandwidth_gbps")
                else 0
            )

            table.add_row(
                gpu.gpu_id,
                gpu.name,
                f"{gpu.memory.vram_gb if hasattr(gpu.memory, 'vram_gb') else 0:.0f}",
                f"{gpu.compute_performance.fp16_tflops if hasattr(gpu.compute_performance, 'fp16_tflops') else 0:.1f}",
                f"{interconnect} ({bandwidth:.0f} GB/s)",
            )

        console.print(table)
        console.print(f"\n[green]共 {len(gpus)} 款GPU[/green]\n")

        gpu_manager.close()
    except Exception as e:
        console.print(f"[red]❌ 加载GPU数据失败: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def model_list():
    """列出所有支持的模型"""
    from models.base_models import get_base_models

    try:
        console.print("\n[bold cyan]支持的模型列表[/bold cyan]\n")

        models = get_base_models()

        # 创建表格
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("ID", style="dim", width=30)
        table.add_column("名称", style="cyan")
        table.add_column("参数量(B)", justify="right")
        table.add_column("层数", justify="right")
        table.add_column("隐藏层维度", justify="right")

        for model_id, model_info in models.items():
            hyperparams = model_info.get("hyperparameters", {})
            table.add_row(
                model_id,
                model_info.get("name", "Unknown"),
                f"{model_info.get('parameters_billion', 0):.1f}",
                f"{hyperparams.get('num_layers', 0)}",
                f"{hyperparams.get('hidden_size', 0)}",
            )

        console.print(table)
        console.print(f"\n[green]共 {len(models)} 款模型[/green]\n")
    except Exception as e:
        console.print(f"[red]❌ 加载模型数据失败: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def config_list():
    """列出所有已保存的配置"""
    import json
    from pathlib import Path

    config_dir = Path("saved_configs")
    if not config_dir.exists():
        console.print("[yellow]没有已保存的配置[/yellow]")
        return

    configs = []
    for filename in config_dir.glob("*.json"):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                config_data = json.load(f)
                configs.append(
                    {
                        "filename": filename.name,
                        "name": config_data.get("name", filename.stem),
                        "created_at": config_data.get("created_at", "Unknown"),
                        "description": config_data.get("description", ""),
                    }
                )
        except Exception as e:
            console.print(f"[yellow]无法读取配置 {filename}: {e}[/yellow]")

    if not configs:
        console.print("[yellow]没有已保存的配置[/yellow]")
        return

    # 按创建时间排序
    configs.sort(key=lambda x: x["created_at"], reverse=True)

    console.print("\n[bold cyan]已保存的配置列表[/bold cyan]\n")

    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("配置名称", style="cyan")
    table.add_column("描述", style="dim")
    table.add_column("创建时间", style="yellow")

    for config in configs:
        table.add_row(
            config["name"], config["description"] or "无", config["created_at"]
        )

    console.print(table)
    console.print(f"\n[green]共 {len(configs)} 个配置[/green]\n")


if __name__ == "__main__":
    show_banner()
    app()

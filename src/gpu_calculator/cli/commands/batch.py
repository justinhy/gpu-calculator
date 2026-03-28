"""CLI批量计算命令

提供批量计算功能，支持从配置文件读取多个计算任务。
"""

import typer
from typing import Optional
from pathlib import Path
import json
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich import print as rprint

app = typer.Typer(help="批量计算GPU训练资源需求")
console = Console()


@app.command()
def from_file(
    config_file: str = typer.Argument(..., help="配置文件路径（JSON格式）"),
    output_file: Optional[str] = typer.Option(
        None, "--output", "-o", help="输出文件路径（JSON格式）"
    ),
):
    """
    从配置文件批量执行计算任务

    配置文件格式：
    {
        "tasks": [
            {
                "name": "任务名称",
                "model": "模型ID",
                "gpu": "GPU ID",
                "tokens": 2000000000000,
                "batch_size": 1,
                "epochs": 1,
                "optimizer": "adamw",
                "precision": "bf16",
                "strategy": "dp",
                "num_gpus": 1
            },
            ...
        ]
    }
    """
    # 读取配置文件
    config_path = Path(config_file)
    if not config_path.exists():
        console.print(f"[red][FAIL] 配置文件不存在: {config_file}[/red]")
        raise typer.Exit(1)

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config_data = json.load(f)
    except json.JSONDecodeError as e:
        console.print(f"[red][FAIL] 配置文件格式错误: {e}[/red]")
        raise typer.Exit(1)

    tasks = config_data.get("tasks", [])
    if not tasks:
        console.print("[yellow][WARN]  配置文件中没有任务[/yellow]")
        raise typer.Exit(0)

    console.print(f"\n[bold cyan]📋 批量计算任务[/bold cyan]")
    console.print(f"共 {len(tasks)} 个任务\n")

    # 执行批量计算
    results = []

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        console=console,
    ) as progress:
        overall_task = progress.add_task("批量计算中...", total=len(tasks))

        for i, task in enumerate(tasks, 1):
            task_name = task.get("name", f"任务{i}")
            progress.update(overall_task, description=f"执行: {task_name}...")

            try:
                result = perform_single_calculation(task)
                results.append(
                    {
                        "name": task_name,
                        "success": True,
                        "result": result,
                    }
                )
                console.print(f"   [green][OK][/green] {task_name}")
            except Exception as e:
                console.print(f"   [red][FAIL][/red] {task_name}: {e}")
                results.append(
                    {
                        "name": task_name,
                        "success": False,
                        "error": str(e),
                    }
                )

            progress.update(overall_task, advance=1)

    # 显示汇总结果
    console.print("\n[bold cyan]批量计算结果汇总[/bold cyan]\n")

    # 创建结果表格
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("任务名称", style="cyan")
    table.add_column("状态", style="bold")
    table.add_column("显存(GB)", justify="right")
    table.add_column("训练时间(小时)", justify="right")
    table.add_column("可行性", style="bold")

    for result in results:
        if result["success"]:
            r = result["result"]
            table.add_row(
                result["name"],
                "[green]成功[/green]",
                f"{r['memory_gb']:.2f}",
                f"{r['time_hours']:.2f}",
                "[green]可行[/green]" if r["feasible"] else "[red]不可行[/red]",
            )
        else:
            table.add_row(
                result["name"],
                "[red]失败[/red]",
                "-",
                "-",
                "-",
            )

    console.print(table)

    # 统计信息
    successful = sum(1 for r in results if r["success"])
    failed = len(results) - successful
    console.print(
        f"\n[green]成功: {successful}[/green] | [red]失败: {failed}[/red] | [cyan]总计: {len(results)}[/cyan]\n"
    )

    # 保存结果到文件
    if output_file:
        output_path = Path(output_file)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        console.print(f"[green][OK] 结果已保存到: {output_file}[/green]")


@app.command()
def compare_gpus(
    model: str = typer.Argument(..., help="模型ID"),
    gpu_list: str = typer.Argument(..., help="GPU ID列表，逗号分隔"),
    tokens: int = typer.Option(2000000000000, "--tokens", "-t", help="训练Token数量"),
    batch_size: int = typer.Option(1, "--batch-size", "-b", help="批次大小"),
    epochs: int = typer.Option(1, "--epochs", "-e", help="训练轮数"),
    optimizer: str = typer.Option("adamw", "--optimizer", "-o", help="优化器"),
    precision: str = typer.Option("bf16", "--precision", "-p", help="精度"),
    strategy: str = typer.Option("dp", "--strategy", "-s", help="并行策略"),
):
    """
    对比多个GPU的性能
    """
    # 解析GPU列表
    gpu_ids = [gpu.strip() for gpu in gpu_list.split(",")]

    console.print(f"\n[bold cyan]GPU性能对比[/bold cyan]")
    console.print(f"模型: {model}")
    console.print(f"GPU数量: {len(gpu_ids)}\n")

    # 执行批量计算
    results = []

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        console=console,
    ) as progress:
        overall_task = progress.add_task("计算中...", total=len(gpu_ids))

        for gpu_id in gpu_ids:
            progress.update(overall_task, description=f"计算: {gpu_id}...")

            try:
                task = {
                    "name": gpu_id,
                    "model": model,
                    "gpu": gpu_id,
                    "tokens": tokens,
                    "batch_size": batch_size,
                    "epochs": epochs,
                    "optimizer": optimizer,
                    "precision": precision,
                    "strategy": strategy,
                    "num_gpus": 1,
                }
                result = perform_single_calculation(task)
                results.append(
                    {
                        "gpu_id": gpu_id,
                        "result": result,
                    }
                )
            except Exception as e:
                console.print(f"   [yellow][WARN]  {gpu_id}: {e}[/yellow]")
                results.append(
                    {
                        "gpu_id": gpu_id,
                        "error": str(e),
                    }
                )

            progress.update(overall_task, advance=1)

    # 显示对比结果
    console.print("\n[bold cyan]对比结果[/bold cyan]\n")

    # 创建对比表格
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("GPU", style="cyan")
    table.add_column("显存(GB)", justify="right")
    table.add_column("训练时间(小时)", justify="right")
    table.add_column("效率(%)", justify="right")
    table.add_column("可行性", style="bold")

    for result in results:
        if "error" not in result:
            r = result["result"]
            table.add_row(
                result["gpu_id"],
                f"{r['memory_gb']:.2f}",
                f"{r['time_hours']:.2f}",
                f"{r['efficiency'] * 100:.1f}",
                "[green][OK][/green]" if r["feasible"] else "[red][FAIL][/red]",
            )
        else:
            table.add_row(
                result["gpu_id"],
                "[red]错误[/red]",
                result["error"][:30],
                "-",
                "[red][FAIL][/red]",
            )

    console.print(table)

    # 找出最佳GPU
    valid_results = [r for r in results if "error" not in r]
    if valid_results:
        best_gpu = min(valid_results, key=lambda x: x["result"]["time_hours"])
        console.print(
            f"\n[green]⭐ 最佳GPU: {best_gpu['gpu_id']}[/green] (训练时间: {best_gpu['result']['time_hours']:.2f} 小时)"
        )


@app.command()
def compare_configs(
    config1: str = typer.Argument(..., help="配置文件1"),
    config2: str = typer.Argument(..., help="配置文件2"),
):
    """
    对比两个配置文件
    """
    # 读取配置文件
    config1_path = Path(config1)
    config2_path = Path(config2)

    if not config1_path.exists():
        console.print(f"[red][FAIL] 配置文件1不存在: {config1}[/red]")
        raise typer.Exit(1)

    if not config2_path.exists():
        console.print(f"[red][FAIL] 配置文件2不存在: {config2}[/red]")
        raise typer.Exit(1)

    # 读取配置
    with open(config1_path, "r", encoding="utf-8") as f:
        config1_data = json.load(f)

    with open(config2_path, "r", encoding="utf-8") as f:
        config2_data = json.load(f)

    # 获取任务配置
    task1 = config1_data.get("config", config1_data)
    task2 = config2_data.get("config", config2_data)

    # 设置任务名称
    task1["name"] = "配置1"
    task2["name"] = "配置2"

    console.print("\n[bold cyan]配置对比[/bold cyan]\n")

    # 执行计算
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("计算中...", total=None)

        result1 = perform_single_calculation(task1)
        result2 = perform_single_calculation(task2)

        progress.update(task, completed=True)

    # 显示对比结果
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("指标", style="cyan")
    table.add_column("配置1", justify="right")
    table.add_column("配置2", justify="right")
    table.add_column("差异", justify="right")

    table.add_row(
        "显存(GB)",
        f"{result1['memory_gb']:.2f}",
        f"{result2['memory_gb']:.2f}",
        f"{result2['memory_gb'] - result1['memory_gb']:+.2f}",
    )
    table.add_row(
        "训练时间(小时)",
        f"{result1['time_hours']:.2f}",
        f"{result2['time_hours']:.2f}",
        f"{result2['time_hours'] - result1['time_hours']:+.2f}",
    )
    table.add_row(
        "效率(%)",
        f"{result1['efficiency'] * 100:.1f}",
        f"{result2['efficiency'] * 100:.1f}",
        f"{(result2['efficiency'] - result1['efficiency']) * 100:+.1f}",
    )

    console.print(table)


def perform_single_calculation(task: dict) -> dict:
    """
    执行单个计算任务

    返回:
        {
            "memory_gb": 显存需求(GB),
            "time_hours": 训练时间(小时),
            "feasible": 是否可行,
            "efficiency": 效率(0-1),
        }
    """
    from algorithms import (
        calculate_flops_transformer,
        calculate_total_memory,
        calculate_training_time,
        estimate_communication_efficiency,
        check_bandwidth_feasibility,
        Precision,
        OptimizerType,
        ParallelStrategy,
    )
    from models.base_models import get_base_models
    from gpu_calculator.database import GPUManager

    # 加载数据
    models = get_base_models()
    model = task["model"]

    if model not in models:
        raise ValueError(f"模型 '{model}' 不存在")

    model_info = models[model]

    gpu_manager = GPUManager()
    gpu_obj = gpu_manager.get_gpu_by_id(task["gpu"])
    if not gpu_obj:
        gpu_manager.close()
        raise ValueError(f"GPU '{task['gpu']}' 不存在")

    gpu_manager.close()

    # 转换GPU对象为字典
    gpu_info = {
        "name": gpu_obj.name,
        "vram_gb": gpu_obj.memory.vram_gb
        if hasattr(gpu_obj.memory, "vram_gb")
        else 0.0,
        "fp16_tflops": gpu_obj.compute_performance.fp16_tflops
        if hasattr(gpu_obj.compute_performance, "fp16_tflops")
        else None,
        "interconnect_type": gpu_obj.interconnect.interconnect_type
        if hasattr(gpu_obj.interconnect, "interconnect_type")
        else "",
        "interconnect_bandwidth_gbps": gpu_obj.interconnect.interconnect_bandwidth_gbps
        if hasattr(gpu_obj.interconnect, "interconnect_bandwidth_gbps")
        else 0.0,
    }

    # 计算FLOPs
    flops_result = calculate_flops_transformer(
        parameters_billion=model_info["parameters_billion"],
        num_tokens=task["tokens"],
        precision=Precision(task["precision"]),
    )

    # 计算显存
    memory_result = calculate_total_memory(
        parameters_billion=model_info["parameters_billion"],
        batch_size=task["batch_size"],
        optimizer=OptimizerType(task["optimizer"]),
        param_precision=Precision(task["precision"]),
        optimizer_precision=Precision("fp32"),
        sequence_length=model_info["hyperparameters"]["max_position_embeddings"],
        hidden_size=model_info["hyperparameters"]["hidden_size"],
        num_layers=model_info["hyperparameters"]["num_layers"],
        optimization=None,
    )

    # 检查显存可行性
    num_gpus = task.get("num_gpus", 1)
    memory_feasible = memory_result["total_memory_gb"] <= gpu_info["vram_gb"] * num_gpus

    # 计算训练时间
    if num_gpus > 1 and task["strategy"] != "dp":
        gpu_tflops = gpu_info["fp16_tflops"] * 1e12 if gpu_info["fp16_tflops"] else 1e12
        comm_result = estimate_communication_efficiency(
            parameters_billion=model_info["parameters_billion"],
            total_flops=flops_result["total_flops"],
            num_gpus=num_gpus,
            gpu_tflops=gpu_tflops,
            strategy=ParallelStrategy(task["strategy"]),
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

    gpu_tflops = gpu_info["fp16_tflops"] * 1e12 if gpu_info["fp16_tflops"] else 1e12

    time_result = calculate_training_time(
        total_flops=flops_result["total_flops"],
        gpu_tflops=gpu_tflops,
        num_gpus=num_gpus,
        model_type="llm",
        precision=Precision(task["precision"]),
        utilization_level="medium",
        communication_overhead_ratio=communication_overhead_ratio,
    )

    # 检查带宽可行性
    if num_gpus > 1:
        bandwidth_result = check_bandwidth_feasibility(
            interconnect_type="nvlink"
            if "nvlink" in gpu_info["interconnect_type"].lower()
            else "pcie",
            bandwidth_gbps=gpu_info["interconnect_bandwidth_gbps"],
            parallel_strategy=ParallelStrategy(task["strategy"]),
            num_gpus=num_gpus,
            model_parameters_billion=model_info["parameters_billion"],
        )
        bandwidth_feasible = bandwidth_result["feasible"]
    else:
        bandwidth_feasible = True

    # 计算效率
    efficiency = (1 - communication_overhead_ratio) if num_gpus > 1 else 1.0

    return {
        "memory_gb": memory_result["total_memory_gb"],
        "time_hours": time_result["hours"],
        "feasible": memory_feasible and bandwidth_feasible,
        "efficiency": efficiency,
    }


# 导出为Typer应用
batch_cmd = app

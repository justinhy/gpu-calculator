"""CLI单次计算命令

提供交互式命令行界面进行单次计算。
"""

import typer
from typing import Optional
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich import print as rprint

app = typer.Typer(help="单次计算GPU训练资源需求")
console = Console()


def get_gpu_choices():
    """获取GPU选择列表"""
    from gpu_calculator.database import GPUManager

    try:
        gpu_manager = GPUManager()
        gpus = gpu_manager.get_all_gpus()

        choices = {}
        for gpu in gpus:
            label = f"{gpu.name} ({gpu.memory.vram_gb if hasattr(gpu.memory, 'vram_gb') else 0:.0f}GB, FP16: {gpu.compute_performance.fp16_tflops if hasattr(gpu.compute_performance, 'fp16_tflops') else 0:.1f}TFLOPS)"
            choices[label] = gpu.gpu_id

        gpu_manager.close()
        return choices
    except Exception as e:
        console.print(f"[red][FAIL] 加载GPU数据失败: {e}[/red]")
        raise typer.Exit(1)


def get_model_choices():
    """获取模型选择列表"""
    from models.base_models import get_base_models

    try:
        models = get_base_models()

        choices = {}
        for model_id, model_info in models.items():
            label = f"{model_info['name']} ({model_info['parameters_billion']}B)"
            choices[label] = model_id

        return choices
    except Exception as e:
        console.print(f"[red][FAIL] 加载模型数据失败: {e}[/red]")
        raise typer.Exit(1)


@app.command("quick")
def calculate_quick(
    model: Optional[str] = typer.Option(None, "--model", "-m", help="模型ID或名称"),
    gpu: Optional[str] = typer.Option(None, "--gpu", "-g", help="GPU ID或名称"),
    tokens: Optional[int] = typer.Option(None, "--tokens", "-t", help="训练Token数量"),
    batch_size: Optional[int] = typer.Option(
        None, "--batch-size", "-b", help="批次大小"
    ),
    epochs: Optional[int] = typer.Option(None, "--epochs", "-e", help="训练轮数"),
    optimizer: str = typer.Option(
        "adamw", "--optimizer", "-o", help="优化器（adamw, adam, sgd）"
    ),
    precision: str = typer.Option(
        "bf16", "--precision", "-p", help="精度（fp16, bf16, fp32）"
    ),
    strategy: str = typer.Option(
        "dp", "--strategy", "-s", help="并行策略（dp, tp, pp, hybrid）"
    ),
    num_gpus: int = typer.Option(1, "--gpus", "-n", help="GPU数量"),
    interactive: bool = typer.Option(False, "--interactive", "-i", help="交互式模式"),
):
    """
    快速计算GPU训练资源需求
    """
    # 如果是交互式模式，或者缺少必需参数
    if interactive or not all([model, gpu, tokens]):
        console.print("\n[bold cyan]快速计算模式[/bold cyan]\n")
        console.print("请输入以下参数：\n")

        # 选择模型
        model_choices = get_model_choices()
        if model is None or model not in [v for v in model_choices.values()]:
            console.print("1. 选择模型：")
            for i, (label, _) in enumerate(model_choices.items(), 1):
                console.print(f"   [{i}] {label}")

            model_choice = typer.prompt("输入选择", type=int)
            model = list(model_choices.values())[model_choice - 1]

        # 选择GPU
        gpu_choices = get_gpu_choices()
        if gpu is None or gpu not in [v for v in gpu_choices.values()]:
            console.print("\n2. 选择GPU：")
            for i, (label, _) in enumerate(gpu_choices.items(), 1):
                console.print(f"   [{i}] {label}")

            gpu_choice = typer.prompt("输入选择", type=int)
            gpu = list(gpu_choices.values())[gpu_choice - 1]

        # 输入训练参数
        if tokens is None:
            tokens = typer.prompt("训练Token数量", default=2000000000000, type=int)
        if batch_size is None:
            batch_size = typer.prompt("批次大小", default=1, type=int)
        if epochs is None:
            epochs = typer.prompt("训练轮数", default=1, type=int)

    # 执行计算
    perform_calculation(
        model=model,
        gpu=gpu,
        tokens=tokens,
        batch_size=batch_size,
        epochs=epochs,
        optimizer=optimizer,
        precision=precision,
        strategy=strategy,
        num_gpus=num_gpus,
    )


@app.command("flops")
def calculate_flops_cmd(
    model: str = typer.Option(..., "--model", "-m", help="模型ID"),
    tokens: int = typer.Option(..., "--tokens", "-t", help="训练Token数量"),
    precision: str = typer.Option(
        "bf16", "--precision", "-p", help="精度（fp16, bf16, fp32）"
    ),
):
    """
    计算FLOPs
    """
    from algorithms import calculate_flops_transformer, Precision
    from models.base_models import get_base_models

    models = get_base_models()
    if model not in models:
        console.print(f"[red][FAIL] 模型 '{model}' 不存在[/red]")
        raise typer.Exit(1)

    model_info = models[model]

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("计算FLOPs...", total=None)

        result = calculate_flops_transformer(
            parameters_billion=model_info["parameters_billion"],
            num_tokens=tokens,
            precision=Precision(precision),
        )

        progress.update(task, completed=True)

    # 显示结果
    panel = Panel(
        f"""
[bold green]总FLOPs[/bold green]: {result["total_flops"]:.2e}
[bold yellow]实际FLOPs[/bold yellow]: {result["actual_flops"]:.2e} (考虑精度加速)

[bold cyan]公式[/bold cyan]: {result["formula"]}
        """,
        title="FLOPs计算结果",
        border_style="cyan",
    )
    console.print(panel)


@app.command("memory")
def calculate_memory_cmd(
    model: str = typer.Option(..., "--model", "-m", help="模型ID"),
    gpu: str = typer.Option(..., "--gpu", "-g", help="GPU ID"),
    batch_size: int = typer.Option(..., "--batch-size", "-b", help="批次大小"),
    optimizer: str = typer.Option("adamw", "--optimizer", "-o", help="优化器"),
    precision: str = typer.Option("bf16", "--precision", "-p", help="精度"),
):
    """
    估算显存需求
    """
    from algorithms import calculate_total_memory, OptimizerType, Precision
    from models.base_models import get_base_models
    from gpu_calculator.database import GPUManager

    # 加载数据
    models = get_base_models()
    if model not in models:
        console.print(f"[red][FAIL] 模型 '{model}' 不存在[/red]")
        raise typer.Exit(1)

    gpu_manager = GPUManager()
    gpu_obj = gpu_manager.get_gpu_by_id(gpu)
    if not gpu_obj:
        console.print(f"[red][FAIL] GPU '{gpu}' 不存在[/red]")
        gpu_manager.close()
        raise typer.Exit(1)

    model_info = models[model]
    gpu_manager.close()

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("估算显存...", total=None)

        result = calculate_total_memory(
            parameters_billion=model_info["parameters_billion"],
            batch_size=batch_size,
            optimizer=OptimizerType(optimizer),
            param_precision=Precision(precision),
            optimizer_precision=Precision("fp32"),
            sequence_length=model_info["hyperparameters"]["max_position_embeddings"],
            hidden_size=model_info["hyperparameters"]["hidden_size"],
            num_layers=model_info["hyperparameters"]["num_layers"],
            optimization=None,
        )

        progress.update(task, completed=True)

    # 显示结果
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("类型", style="cyan")
    table.add_column("显存(GB)", justify="right")
    table.add_column("占比", justify="right")

    breakdown = result["breakdown"]
    table.add_row(
        "参数",
        f"{breakdown['parameters_gb']:.2f}",
        f"{breakdown['parameters_pct']:.1f}%",
    )
    table.add_row(
        "梯度", f"{breakdown['gradients_gb']:.2f}", f"{breakdown['gradients_pct']:.1f}%"
    )
    table.add_row(
        "优化器",
        f"{breakdown['optimizer_gb']:.2f}",
        f"{breakdown['optimizer_pct']:.1f}%",
    )
    table.add_row(
        "激活值",
        f"{breakdown['activations_gb']:.2f}",
        f"{breakdown['activations_pct']:.1f}%",
    )
    table.add_row(
        "开销", f"{breakdown['overhead_gb']:.2f}", f"{breakdown['overhead_pct']:.1f}%"
    )
    table.add_row(
        "[bold]总计[/bold]", f"[bold]{result['total_memory_gb']:.2f}[/bold]", ""
    )

    console.print("\n[bold cyan]💾 显存估算结果[/bold cyan]")
    console.print(table)

    # 检查可行性
    gpu_vram = gpu_obj.memory.vram_gb if hasattr(gpu_obj.memory, "vram_gb") else 0
    if result["total_memory_gb"] <= gpu_vram:
        console.print(
            f"\n[green][OK] 显存充足！[/green] {gpu_obj.name} 的 {gpu_vram:.0f}GB 显存可以满足需求。"
        )
    else:
        console.print(
            f"\n[red][FAIL] 显存不足！[/red] {gpu_obj.name} 的 {gpu_vram:.0f}GB 显存不足以存储 {result['total_memory_gb']:.2f}GB。"
        )


@app.command("time")
def calculate_time_cmd(
    model: str = typer.Option(..., "--model", "-m", help="模型ID"),
    gpu: str = typer.Option(..., "--gpu", "-g", help="GPU ID"),
    tokens: int = typer.Option(..., "--tokens", "-t", help="训练Token数量"),
    batch_size: int = typer.Option(1, "--batch-size", "-b", help="批次大小"),
    epochs: int = typer.Option(1, "--epochs", "-e", help="训练轮数"),
    optimizer: str = typer.Option("adamw", "--optimizer", "-o", help="优化器"),
    precision: str = typer.Option("bf16", "--precision", "-p", help="精度"),
    strategy: str = typer.Option("dp", "--strategy", "-s", help="并行策略"),
    num_gpus: int = typer.Option(1, "--gpus", "-n", help="GPU数量"),
):
    """
    估算训练时间
    """
    from algorithms import (
        calculate_flops_transformer,
        calculate_training_time,
        estimate_communication_efficiency,
        Precision,
        OptimizerType,
        ParallelStrategy,
    )
    from models.base_models import get_base_models
    from gpu_calculator.database import GPUManager

    # 加载数据
    models = get_base_models()
    if model not in models:
        console.print(f"[red][FAIL] 模型 '{model}' 不存在[/red]")
        raise typer.Exit(1)

    gpu_manager = GPUManager()
    gpu_obj = gpu_manager.get_gpu_by_id(gpu)
    if not gpu_obj:
        console.print(f"[red][FAIL] GPU '{gpu}' 不存在[/red]")
        gpu_manager.close()
        raise typer.Exit(1)

    model_info = models[model]
    gpu_manager.close()

    # 计算FLOPs
    flops_result = calculate_flops_transformer(
        parameters_billion=model_info["parameters_billion"],
        num_tokens=tokens,
        precision=Precision(precision),
    )

    # 计算通信开销
    if num_gpus > 1 and strategy != "dp":
        gpu_tflops = (
            gpu_obj.compute_performance.fp16_tflops * 1e12
            if hasattr(gpu_obj.compute_performance, "fp16_tflops")
            else 1e12
        )
        interconnect_type = (
            "nvlink"
            if "nvlink" in gpu_obj.interconnect.interconnect_type.lower()
            else "pcie"
        )
        bandwidth_gbps = (
            gpu_obj.interconnect.interconnect_bandwidth_gbps
            if hasattr(gpu_obj.interconnect, "interconnect_bandwidth_gbps")
            else 0
        )

        comm_result = estimate_communication_efficiency(
            parameters_billion=model_info["parameters_billion"],
            total_flops=flops_result["total_flops"],
            num_gpus=num_gpus,
            gpu_tflops=gpu_tflops,
            strategy=ParallelStrategy(strategy),
            interconnect_type=interconnect_type,
            bandwidth_gbps=bandwidth_gbps,
        )
        communication_overhead_ratio = comm_result.get(
            "communication_overhead_ratio", 0.0
        )
    else:
        communication_overhead_ratio = 0.0

    # 计算训练时间
    gpu_tflops = (
        gpu_obj.compute_performance.fp16_tflops * 1e12
        if hasattr(gpu_obj.compute_performance, "fp16_tflops")
        else 1e12
    )

    time_result = calculate_training_time(
        total_flops=flops_result["total_flops"],
        gpu_tflops=gpu_tflops,
        num_gpus=num_gpus,
        model_type="llm",
        precision=Precision(precision),
        utilization_level="medium",
        communication_overhead_ratio=communication_overhead_ratio,
    )

    # 显示结果
    panel = Panel(
        f"""
[bold green]训练时间[/bold green]: {time_result["hours"]:.2f} 小时
[bold yellow]预计天数[/bold yellow]: {time_result["days"]:.2f} 天

[bold cyan]效率[/bold cyan]: {(1 - communication_overhead_ratio) * 100:.1f}% (考虑通信开销)

[bold magenta]时间分解[/bold magenta]:
  纯计算时间: {time_result["computation_time_hours"]:.2f} 小时
  通信时间: {time_result["communication_time_hours"]:.2f} 小时
        """,
        title="训练时间估算结果",
        border_style="cyan",
    )
    console.print(panel)


def perform_calculation(
    model: str,
    gpu: str,
    tokens: int,
    batch_size: int,
    epochs: int,
    optimizer: str,
    precision: str,
    strategy: str,
    num_gpus: int,
):
    """
    执行完整的计算流程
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
    gpu_manager = GPUManager()

    model_info = models[model]
    gpu_obj = gpu_manager.get_gpu_by_id(gpu)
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

    # 1. 计算FLOPs
    console.print("\n[bold cyan]FLOPs计算[/bold cyan]")
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("计算FLOPs...", total=None)

        flops_result = calculate_flops_transformer(
            parameters_billion=model_info["parameters_billion"],
            num_tokens=tokens,
            precision=Precision(precision),
        )

        progress.update(task, completed=True)

    console.print(
        f"   总FLOPs: [bold green]{flops_result['total_flops']:.2e}[/bold green]"
    )
    console.print(
        f"   实际FLOPs: [bold yellow]{flops_result['actual_flops']:.2e}[/bold yellow] (考虑精度加速)"
    )

    # 2. 计算显存
    console.print("\n[bold cyan]显存估算[/bold cyan]")
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("估算显存...", total=None)

        memory_result = calculate_total_memory(
            parameters_billion=model_info["parameters_billion"],
            batch_size=batch_size,
            optimizer=OptimizerType(optimizer),
            param_precision=Precision(precision),
            optimizer_precision=Precision("fp32"),
            sequence_length=model_info["hyperparameters"]["max_position_embeddings"],
            hidden_size=model_info["hyperparameters"]["hidden_size"],
            num_layers=model_info["hyperparameters"]["num_layers"],
            optimization=None,
        )

        progress.update(task, completed=True)

    breakdown = memory_result["breakdown"]
    console.print(
        f"   参数: {breakdown['parameters_gb']:.2f} GB ({breakdown['parameters_pct']:.1f}%)"
    )
    console.print(
        f"   梯度: {breakdown['gradients_gb']:.2f} GB ({breakdown['gradients_pct']:.1f}%)"
    )
    console.print(
        f"   优化器: {breakdown['optimizer_gb']:.2f} GB ({breakdown['optimizer_pct']:.1f}%)"
    )
    console.print(
        f"   激活值: {breakdown['activations_gb']:.2f} GB ({breakdown['activations_pct']:.1f}%)"
    )
    console.print(
        f"   总计: [bold green]{memory_result['total_memory_gb']:.2f} GB[/bold green]"
    )

    # 检查显存可行性
    memory_feasible = memory_result["total_memory_gb"] <= gpu_info["vram_gb"] * num_gpus
    if memory_feasible:
        console.print(f"   [green][OK] 显存充足！[/green]")
    else:
        console.print(
            f"   [red][FAIL] 显存不足！需要 {memory_result['total_memory_gb']:.2f}GB，可用 {gpu_info['vram_gb'] * num_gpus:.0f}GB[/red]"
        )

    # 3. 计算训练时间
    console.print("\n[bold cyan]训练时间估算[/bold cyan]")

    # 计算通信开销
    if num_gpus > 1 and strategy != "dp":
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("估算通信效率...", total=None)

            gpu_tflops = (
                gpu_info["fp16_tflops"] * 1e12 if gpu_info["fp16_tflops"] else 1e12
            )

            comm_result = estimate_communication_efficiency(
                parameters_billion=model_info["parameters_billion"],
                total_flops=flops_result["total_flops"],
                num_gpus=num_gpus,
                gpu_tflops=gpu_tflops,
                strategy=ParallelStrategy(strategy),
                interconnect_type="nvlink"
                if "nvlink" in gpu_info["interconnect_type"].lower()
                else "pcie",
                bandwidth_gbps=gpu_info["interconnect_bandwidth_gbps"],
            )

            progress.update(task, completed=True)

        communication_overhead_ratio = comm_result.get(
            "communication_overhead_ratio", 0.0
        )
    else:
        communication_overhead_ratio = 0.0

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("估算训练时间...", total=None)

        gpu_tflops = gpu_info["fp16_tflops"] * 1e12 if gpu_info["fp16_tflops"] else 1e12

        time_result = calculate_training_time(
            total_flops=flops_result["total_flops"],
            gpu_tflops=gpu_tflops,
            num_gpus=num_gpus,
            model_type="llm",
            precision=Precision(precision),
            utilization_level="medium",
            communication_overhead_ratio=communication_overhead_ratio,
        )

        progress.update(task, completed=True)

    console.print(
        f"   训练时间: [bold green]{time_result['hours']:.2f} 小时[/bold green] (≈ {time_result['days']:.2f} 天)"
    )
    console.print(
        f"   效率: [bold yellow]{(1 - communication_overhead_ratio) * 100:.1f}%[/bold yellow]"
    )
    console.print(f"   纯计算时间: {time_result['computation_time_hours']:.2f} 小时")
    console.print(f"   通信时间: {time_result['communication_time_hours']:.2f} 小时")

    # 4. 带宽可行性检查
    console.print("\n[bold cyan]带宽可行性[/bold cyan]")
    if num_gpus > 1:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("检查带宽...", total=None)

            bandwidth_result = check_bandwidth_feasibility(
                interconnect_type="nvlink"
                if "nvlink" in gpu_info["interconnect_type"].lower()
                else "pcie",
                bandwidth_gbps=gpu_info["interconnect_bandwidth_gbps"],
                parallel_strategy=ParallelStrategy(strategy),
                num_gpus=num_gpus,
                model_parameters_billion=model_info["parameters_billion"],
            )

            progress.update(task, completed=True)

        if bandwidth_result["feasible"]:
            console.print(
                f"   [green][OK] 带宽可行！效率: {bandwidth_result['efficiency'] * 100:.1f}%[/green]"
            )
        else:
            console.print(
                f"   [yellow][WARN] 带宽可能不足！效率: {bandwidth_result['efficiency'] * 100:.1f}%[/yellow]"
            )
    else:
        console.print("   [INFO]  单GPU训练，无需检查带宽")

    # 5. 总结
    console.print("\n[bold cyan]总结[/bold cyan]")
    console.print(
        f"   模型: {model_info['name']} ({model_info['parameters_billion']}B)"
    )
    console.print(f"   GPU: {gpu_info['name']} × {num_gpus}")
    console.print(
        f"   训练配置: {batch_size}批次 × {epochs}轮, {precision}, {optimizer}"
    )
    console.print(f"   并行策略: {strategy.upper()}")
    console.print(f"   训练Token: {tokens:,}")
    console.print(
        f"\n   [bold green]显存需求: {memory_result['total_memory_gb']:.2f}GB[/bold green]"
    )
    console.print(
        f"   [bold green]训练时间: {time_result['hours']:.2f} 小时 ({time_result['days']:.2f} 天)[/bold green]"
    )


# 导出为Typer应用
calculate_cmd = app

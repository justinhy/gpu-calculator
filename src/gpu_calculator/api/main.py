"""FastAPI应用主入口

提供GPU、模型和计算相关的REST API。
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
import uvicorn

# 导入数据库管理器
import sys
import os

# 添加src目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.dirname(os.path.dirname(current_dir))
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

from gpu_calculator.database import GPUManager
from gpu_calculator.db_models import GPUModel

# 导入核心类型（统一定义）
from core.types import (
    ModelType,
    Precision,
    ParallelStrategy,
    InterconnectType,
    OptimizerType,
    MemoryOptimization,
)

# 导入算法模块
from algorithms import (
    calculate_flops_transformer,
    calculate_flops_general,
    calculate_total_memory,
    calculate_training_time,
    estimate_communication_efficiency,
    check_bandwidth_feasibility,
)

# 导入模型模块
from models.model_model import Model, ModelFamily, ModelType as ModelModelType


# 创建FastAPI应用
app = FastAPI(
    title="GPU Calculator API",
    description="GPU算力计算工具 - RESTful API",
    version="1.0.0",
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic模型 - GPU相关
class GPUInfo(BaseModel):
    """GPU信息响应"""

    gpu_id: str
    name: str
    name_en: str
    vram_gb: float
    fp16_tflops: Optional[float]
    interconnect_type: str
    interconnect_bandwidth_gbps: float


class GPUCompareRequest(BaseModel):
    """GPU对比请求"""

    gpu_ids: List[str] = Field(..., description="GPU ID列表")


class GPUCompareResponse(BaseModel):
    """GPU对比响应"""

    gpu_id: str
    name: str
    vram_gb: float
    fp16_tflops: Optional[float]
    interconnect_bandwidth_gbps: float


# Pydantic模型 - 模型相关
class ModelInfo(BaseModel):
    """模型信息响应"""

    model_id: str
    name: str
    name_en: str
    family: str
    parameters_billion: float
    model_type: str


class ModelSearchRequest(BaseModel):
    """模型搜索请求"""

    family: Optional[str] = None
    min_parameters_billion: Optional[float] = None
    max_parameters_billion: Optional[float] = None
    model_type: Optional[str] = None


# Pydantic模型 - 计算相关
class FLOPsCalculationRequest(BaseModel):
    """FLOPs计算请求"""

    model_type: str = Field(..., description="模型类型（transformer/general）")
    parameters_billion: float = Field(..., description="模型参数量（单位：十亿）")
    num_tokens: int = Field(..., description="训练token数量")
    precision: str = Field(default="bf16", description="计算精度")


class MemoryCalculationRequest(BaseModel):
    """显存计算请求"""

    parameters_billion: float = Field(..., description="模型参数量（单位：十亿）")
    batch_size: int = Field(..., description="批次大小")
    optimizer: str = Field(default="adamw", description="优化器类型")
    param_precision: str = Field(default="fp16", description="参数精度")
    optimizer_precision: str = Field(default="fp32", description="优化器精度")
    sequence_length: int = Field(default=2048, description="序列长度")
    hidden_size: int = Field(default=8192, description="隐藏层维度")
    num_layers: int = Field(default=80, description="模型层数")
    optimization: Optional[str] = Field(None, description="显存优化策略")


class TrainingTimeCalculationRequest(BaseModel):
    """训练时间计算请求"""

    total_flops: float = Field(..., description="总FLOPs")
    gpu_tflops: float = Field(..., description="单GPU FLOPs（单位：TFLOPS）")
    num_gpus: int = Field(..., description="GPU数量")
    model_type: str = Field(default="llm", description="模型类型")
    precision: str = Field(default="bf16", description="计算精度")
    utilization_level: str = Field(default="medium", description="利用率级别")
    communication_overhead_ratio: float = Field(default=0.0, description="通信开销比例")


class BandwidthCheckRequest(BaseModel):
    """带宽检查请求"""

    interconnect_type: str = Field(..., description="互联类型")
    bandwidth_gbps: float = Field(..., description="带宽（单位：GB/s）")
    parallel_strategy: str = Field(default="tp", description="并行策略")
    num_gpus: int = Field(default=8, description="GPU数量")
    model_parameters_billion: float = Field(default=70.0, description="模型参数量")


class CommunicationEfficiencyRequest(BaseModel):
    """通信效率计算请求"""

    parameters_billion: float = Field(..., description="模型参数量")
    total_flops: float = Field(..., description="总FLOPs")
    num_gpus: int = Field(..., description="GPU数量")
    gpu_tflops: float = Field(..., description="单GPU FLOPs（单位：TFLOPS）")
    strategy: str = Field(..., description="并行策略")
    interconnect_type: str = Field(default="nvlink", description="互联类型")
    bandwidth_gbps: Optional[float] = Field(None, description="带宽（单位：GB/s）")


# 全局GPU管理器
gpu_manager = None


@app.on_event("startup")
async def startup_event():
    """应用启动时初始化"""
    global gpu_manager
    gpu_manager = GPUManager()
    print("FastAPI应用启动完成！")


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时清理"""
    global gpu_manager
    if gpu_manager:
        gpu_manager.close()
    print("FastAPI应用关闭！")


# 健康检查端点
@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "service": "gpu-calculator-api", "version": "1.0.0"}


# GPU相关端点
@app.get("/api/v1/gpus", response_model=List[GPUInfo])
async def get_all_gpus():
    """获取所有GPU"""
    if not gpu_manager:
        raise HTTPException(status_code=500, detail="GPU管理器未初始化")

    gpus = gpu_manager.get_all_gpus()
    gpu_list = []

    for gpu in gpus:
        # 提取基本信息
        memory = gpu.memory if isinstance(gpu.memory, dict) else {}
        compute_perf = (
            gpu.compute_performance if isinstance(gpu.compute_performance, dict) else {}
        )
        interconnect = gpu.interconnect if isinstance(gpu.interconnect, dict) else {}

        # 提取fp16_tflops值
        fp16_tflops = compute_perf.get("fp16_tflops")
        if isinstance(fp16_tflops, dict):
            # 如果是字典，尝试获取standard值
            fp16_tflops = fp16_tflops.get("standard")

        gpu_info = GPUInfo(
            gpu_id=gpu.gpu_id,
            name=gpu.name,
            name_en=gpu.name_en,
            vram_gb=memory.get("vram_gb", 0.0),
            fp16_tflops=float(fp16_tflops) if fp16_tflops is not None else None,
            interconnect_type=interconnect.get("interconnect_type", ""),
            interconnect_bandwidth_gbps=interconnect.get(
                "interconnect_bandwidth_gbps", 0.0
            ),
        )
        gpu_list.append(gpu_info)

    return gpu_list


@app.get("/api/v1/gpus/{gpu_id}", response_model=GPUInfo)
async def get_gpu_by_id(gpu_id: str):
    """根据ID获取GPU详情"""
    if not gpu_manager:
        raise HTTPException(status_code=500, detail="GPU管理器未初始化")

    gpu = gpu_manager.get_gpu_by_id(gpu_id)
    if not gpu:
        raise HTTPException(status_code=404, detail=f"GPU未找到: {gpu_id}")

    # 提取基本信息
    memory = gpu.memory if isinstance(gpu.memory, dict) else {}
    compute_perf = (
        gpu.compute_performance if isinstance(gpu.compute_performance, dict) else {}
    )
    interconnect = gpu.interconnect if isinstance(gpu.interconnect, dict) else {}

    return GPUInfo(
        gpu_id=gpu.gpu_id,
        name=gpu.name,
        name_en=gpu.name_en,
        vram_gb=memory.get("vram_gb", 0.0),
        fp16_tflops=compute_perf.get("fp16_tflops"),
        interconnect_type=interconnect.get("interconnect_type", ""),
        interconnect_bandwidth_gbps=interconnect.get(
            "interconnect_bandwidth_gbps", 0.0
        ),
    )


@app.get("/api/v1/gpus/search", response_model=List[GPUInfo])
async def search_gpus(
    vendor_id: Optional[str] = Query(None),
    min_memory_gb: Optional[float] = Query(None),
    max_memory_gb: Optional[float] = Query(None),
    min_fp16_tflops: Optional[float] = Query(None),
):
    """搜索GPU"""
    if not gpu_manager:
        raise HTTPException(status_code=500, detail="GPU管理器未初始化")

    filters = {}
    if vendor_id:
        filters["vendor_id"] = vendor_id
    if min_memory_gb:
        filters["min_memory_gb"] = min_memory_gb
    if max_memory_gb:
        filters["max_memory_gb"] = max_memory_gb
    if min_fp16_tflops:
        filters["min_fp16_tflops"] = min_fp16_tflops

    gpus = gpu_manager.search_gpus(**filters)
    gpu_list = []

    for gpu in gpus:
        memory = gpu.memory if isinstance(gpu.memory, dict) else {}
        compute_perf = (
            gpu.compute_performance if isinstance(gpu.compute_performance, dict) else {}
        )
        interconnect = gpu.interconnect if isinstance(gpu.interconnect, dict) else {}

        gpu_info = GPUInfo(
            gpu_id=gpu.gpu_id,
            name=gpu.name,
            name_en=gpu.name_en,
            vram_gb=memory.get("vram_gb", 0.0),
            fp16_tflops=compute_perf.get("fp16_tflops"),
            interconnect_type=interconnect.get("interconnect_type", ""),
            interconnect_bandwidth_gbps=interconnect.get(
                "interconnect_bandwidth_gbps", 0.0
            ),
        )
        gpu_list.append(gpu_info)

    return gpu_list


@app.get("/api/v1/gpus/vendors")
async def get_vendors():
    """获取所有厂商"""
    if not gpu_manager:
        raise HTTPException(status_code=500, detail="GPU管理器未初始化")

    vendors = gpu_manager.get_vendors()
    return {"vendors": vendors}


# 模型相关端点
@app.get("/api/v1/models")
async def get_all_models():
    """获取所有模型"""
    from models.base_models import get_base_models

    models = get_base_models()

    model_list = []
    for model_id, model_data in models.items():
        model_info = ModelInfo(
            model_id=model_data.get("model_id", ""),
            name=model_data.get("name", ""),
            name_en=model_data.get("name_en", ""),
            family=model_data.get("family", ""),
            parameters_billion=model_data.get("parameters_billion", 0.0),
            model_type=model_data.get("model_type", ""),
        )
        model_list.append(model_info)

    return model_list


@app.get("/api/v1/models/{model_id}")
async def get_model_by_id(model_id: str):
    """根据ID获取模型详情"""
    from models.base_models import get_model_data

    model_data = get_model_data(model_id)

    if not model_data:
        raise HTTPException(status_code=404, detail=f"模型未找到: {model_id}")

    return model_data


@app.get("/api/v1/models/search")
async def search_models(
    family: Optional[str] = None,
    min_parameters_billion: Optional[float] = None,
    max_parameters_billion: Optional[float] = None,
    model_type: Optional[str] = None,
):
    """搜索模型"""
    from models.base_models import get_base_models

    models = get_base_models()

    filtered_models = []

    for model_id, model_data in models.items():
        # 应用过滤器
        if family and model_data.get("family") != family:
            continue
        if (
            min_parameters_billion
            and model_data.get("parameters_billion", 0) < min_parameters_billion
        ):
            continue
        if (
            max_parameters_billion
            and model_data.get("parameters_billion", 0) > max_parameters_billion
        ):
            continue
        if model_type and model_data.get("model_type") != model_type:
            continue

        model_info = ModelInfo(
            model_id=model_data.get("model_id", ""),
            name=model_data.get("name", ""),
            name_en=model_data.get("name_en", ""),
            family=model_data.get("family", ""),
            parameters_billion=model_data.get("parameters_billion", 0.0),
            model_type=model_data.get("model_type", ""),
        )
        filtered_models.append(model_info)

    return filtered_models


# 计算端点
@app.post("/api/v1/calculate/flops")
async def calculate_flops(request: FLOPsCalculationRequest):
    """计算FLOPs"""
    try:
        if request.model_type == "transformer":
            result = calculate_flops_transformer(
                parameters_billion=request.parameters_billion,
                num_tokens=request.num_tokens,
                precision=Precision(request.precision),
            )
        else:
            # 通用模型（简化）
            result = calculate_flops_general(
                flops_per_forward=6
                * request.parameters_billion
                * 1e9
                * request.num_tokens
                / 3e9,
                num_samples=1,
                num_epochs=1,
                backward_ratio=2.0,
                precision=Precision(request.precision),
            )

        return {"success": True, "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/calculate/memory")
async def calculate_memory(request: MemoryCalculationRequest):
    """计算显存需求"""
    try:
        result = calculate_total_memory(
            parameters_billion=request.parameters_billion,
            batch_size=request.batch_size,
            optimizer=OptimizerType(request.optimizer),
            param_precision=Precision(request.param_precision),
            optimizer_precision=Precision(request.optimizer_precision),
            sequence_length=request.sequence_length,
            hidden_size=request.hidden_size,
            num_layers=request.num_layers,
            optimization=MemoryOptimization(request.optimization)
            if request.optimization
            else None,
        )

        return {"success": True, "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/calculate/time")
async def calculate_training_time_endpoint(request: TrainingTimeCalculationRequest):
    """计算训练时间"""
    try:
        result = calculate_training_time(
            total_flops=request.total_flops,
            gpu_tflops=request.gpu_tflops,
            num_gpus=request.num_gpus,
            model_type=ModelType(request.model_type),
            precision=Precision(request.precision),
            utilization_level=request.utilization_level,
            communication_overhead_ratio=request.communication_overhead_ratio,
        )

        return {"success": True, "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/calculate/feasibility")
async def calculate_feasibility(request: BandwidthCheckRequest):
    """检查带宽可行性"""
    try:
        result = check_bandwidth_feasibility(
            interconnect_type=InterconnectType(request.interconnect_type),
            bandwidth_gbps=request.bandwidth_gbps,
            parallel_strategy=ParallelStrategy(request.parallel_strategy),
            num_gpus=request.num_gpus,
            model_parameters_billion=request.model_parameters_billion,
        )

        return {"success": True, "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/calculate/communication-efficiency")
async def calculate_comm_efficiency(request: CommunicationEfficiencyRequest):
    """计算通信效率"""
    try:
        result = estimate_communication_efficiency(
            parameters_billion=request.parameters_billion,
            total_flops=request.total_flops,
            num_gpus=request.num_gpus,
            gpu_tflops=request.gpu_tflops,
            strategy=ParallelStrategy(request.strategy),
            interconnect_type=InterconnectType(request.interconnect_type),
            bandwidth_gbps=request.bandwidth_gbps,
        )

        return {"success": True, "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# 主函数
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

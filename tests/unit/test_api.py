"""API端点单元测试

测试FastAPI的GPU、模型和计算相关端点。
"""

import pytest
import sys
import os

# 添加src目录到Python路径
src_dir = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "src"
)
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

from fastapi.testclient import TestClient
from gpu_calculator.api.main import app


@pytest.fixture
def client():
    """创建测试客户端"""
    return TestClient(app)


class TestHealthCheck:
    """测试健康检查端点"""

    def test_health_check(self, client):
        """测试健康检查"""
        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "gpu-calculator-api"
        assert "version" in data


class TestGPUEndpoints:
    """测试GPU相关端点"""

    def test_get_all_gpus(self, client):
        """测试获取所有GPU"""
        response = client.get("/api/v1/gpus")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        # 应该有9款GPU
        assert len(data) == 9

        # 验证第一项的结构
        if len(data) > 0:
            gpu = data[0]
            assert "gpu_id" in gpu
            assert "name" in gpu
            assert "vram_gb" in gpu
            assert "fp16_tflops" in gpu
            assert "interconnect_type" in gpu
            assert "interconnect_bandwidth_gbps" in gpu

    def test_get_gpu_by_id(self, client):
        """测试根据ID获取GPU"""
        # 测试H100
        response = client.get("/api/v1/gpus/nvidia_h100_80g")

        assert response.status_code == 200
        data = response.json()
        assert data["gpu_id"] == "nvidia_h100_80g"
        assert "H100" in data["name"]
        assert data["vram_gb"] == 80.0

    def test_get_gpu_not_found(self, client):
        """测试获取不存在的GPU"""
        response = client.get("/api/v1/gpus/non_existent_gpu")

        assert response.status_code == 404

    def test_search_gpus_by_memory(self, client):
        """测试按显存搜索GPU"""
        response = client.get("/api/v1/gpus/search?min_memory_gb=50&max_memory_gb=100")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

        # 验证所有GPU的显存都在范围内
        for gpu in data:
            assert 50 <= gpu["vram_gb"] <= 100

    def test_search_gpus_by_fp16(self, client):
        """测试按FP16性能搜索GPU"""
        response = client.get("/api/v1/gpus/search?min_fp16_tflops=600")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

        # 验证所有GPU的FP16性能都>=600
        for gpu in data:
            if gpu["fp16_tflops"]:
                assert gpu["fp16_tflops"] >= 600

    def test_get_vendors(self, client):
        """测试获取所有厂商"""
        response = client.get("/api/v1/gpus/vendors")

        assert response.status_code == 200
        data = response.json()
        assert "vendors" in data
        assert isinstance(data["vendors"], list)

        # 应该有NVIDIA和国内厂商
        vendor_names = [v["name"] for v in data["vendors"]]
        assert "NVIDIA" in vendor_names


class TestModelEndpoints:
    """测试模型相关端点"""

    def test_get_all_models(self, client):
        """测试获取所有模型"""
        response = client.get("/api/v1/models")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        # 应该有8个基础模型
        assert len(data) == 8

        # 验证第一项的结构
        if len(data) > 0:
            model = data[0]
            assert "model_id" in model
            assert "name" in model
            assert "family" in model
            assert "parameters_billion" in model
            assert "model_type" in model

    def test_get_model_by_id(self, client):
        """测试根据ID获取模型"""
        # 测试LLaMA 70B
        response = client.get("/api/v1/models/llama2_70b")

        assert response.status_code == 200
        data = response.json()
        assert data["model_id"] == "llama2_70b"
        assert "LLaMA" in data["name"]
        assert data["parameters_billion"] == 70.0

    def test_get_model_not_found(self, client):
        """测试获取不存在的模型"""
        response = client.get("/api/v1/models/non_existent_model")

        assert response.status_code == 404

    def test_search_models_by_family(self, client):
        """测试按系列搜索模型"""
        response = client.get("/api/v1/models/search?family=llama")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

        # 验证所有模型都是LLaMA系列
        for model in data:
            assert model["family"] == "llama"

    def test_search_models_by_parameters(self, client):
        """测试按参数量搜索模型"""
        response = client.get(
            "/api/v1/models/search?min_parameters_billion=50&max_parameters_billion=100"
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

        # 验证所有模型的参数量都在范围内
        for model in data:
            assert 50 <= model["parameters_billion"] <= 100


class TestFLOPsCalculation:
    """测试FLOPs计算端点"""

    def test_calculate_flops_transformer(self, client):
        """测试计算Transformer模型FLOPs"""
        request_data = {
            "model_type": "transformer",
            "parameters_billion": 70.0,
            "num_tokens": 2000000000000,
            "precision": "bf16",
        }

        response = client.post("/api/v1/calculate/flops", json=request_data)

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "result" in data

        result = data["result"]
        assert "total_flops" in result
        assert "actual_flops" in result
        assert result["total_flops"] > 0

    def test_calculate_flops_general(self, client):
        """测试计算通用模型FLOPs"""
        request_data = {
            "model_type": "general",
            "parameters_billion": 70.0,
            "num_tokens": 2000000000000,
            "precision": "fp16",
        }

        response = client.post("/api/v1/calculate/flops", json=request_data)

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "result" in data


class TestMemoryCalculation:
    """测试显存计算端点"""

    def test_calculate_memory(self, client):
        """测试计算显存需求"""
        request_data = {
            "parameters_billion": 7.0,
            "batch_size": 1,
            "optimizer": "adamw",
            "param_precision": "fp16",
            "optimizer_precision": "fp32",
            "sequence_length": 2048,
            "hidden_size": 4096,
            "num_layers": 32,
        }

        response = client.post("/api/v1/calculate/memory", json=request_data)

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "result" in data

        result = data["result"]
        assert "total_memory_gb" in result
        assert result["total_memory_gb"] > 0


class TestTrainingTimeCalculation:
    """测试训练时间计算端点"""

    def test_calculate_training_time(self, client):
        """测试计算训练时间"""
        request_data = {
            "total_flops": 8.4e23,
            "gpu_tflops": 1980.0,
            "num_gpus": 8,
            "model_type": "llm",
            "precision": "bf16",
            "utilization_level": "medium",
            "communication_overhead_ratio": 0.1,
        }

        response = client.post("/api/v1/calculate/time", json=request_data)

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "result" in data

        result = data["result"]
        assert "hours" in result
        assert "days" in result
        assert result["hours"] > 0


class TestBandwidthCheck:
    """测试带宽检查端点"""

    def test_check_bandwidth_feasibility(self, client):
        """测试检查带宽可行性"""
        request_data = {
            "interconnect_type": "nvlink",
            "bandwidth_gbps": 900.0,
            "parallel_strategy": "tp",
            "num_gpus": 8,
            "model_parameters_billion": 70.0,
        }

        response = client.post("/api/v1/calculate/feasibility", json=request_data)

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "result" in data

        result = data["result"]
        assert "feasible" in result
        assert "efficiency" in result


class TestCommunicationEfficiency:
    """测试通信效率计算端点"""

    def test_calculate_communication_efficiency(self, client):
        """测试计算通信效率"""
        request_data = {
            "parameters_billion": 70.0,
            "total_flops": 8.4e23,
            "num_gpus": 8,
            "gpu_tflops": 1980.0,
            "strategy": "tp",
            "interconnect_type": "nvlink",
            "bandwidth_gbps": 900.0,
        }

        response = client.post(
            "/api/v1/calculate/communication-efficiency", json=request_data
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "result" in data

        result = data["result"]
        assert "efficiency" in result
        assert "communication_overhead_ratio" in result


class TestAPIPerformance:
    """测试API性能"""

    def test_all_gpus_response_time(self, client):
        """测试获取所有GPU的响应时间"""
        import time

        start_time = time.time()
        response = client.get("/api/v1/gpus")
        end_time = time.time()

        response_time_ms = (end_time - start_time) * 1000

        assert response.status_code == 200
        # 响应时间应该小于200ms
        assert response_time_ms < 200

    def test_gpu_search_response_time(self, client):
        """测试GPU搜索的响应时间"""
        import time

        start_time = time.time()
        response = client.get("/api/v1/gpus/search?min_memory_gb=50")
        end_time = time.time()

        response_time_ms = (end_time - start_time) * 1000

        assert response.status_code == 200
        # 响应时间应该小于200ms
        assert response_time_ms < 200

    def test_flops_calculation_response_time(self, client):
        """测试FLOPs计算的响应时间"""
        import time

        request_data = {
            "model_type": "transformer",
            "parameters_billion": 70.0,
            "num_tokens": 2000000000000,
            "precision": "bf16",
        }

        start_time = time.time()
        response = client.post("/api/v1/calculate/flops", json=request_data)
        end_time = time.time()

        response_time_ms = (end_time - start_time) * 1000

        assert response.status_code == 200
        # 响应时间应该小于100ms
        assert response_time_ms < 100

    def test_memory_calculation_response_time(self, client):
        """测试显存计算的响应时间"""
        import time

        request_data = {
            "parameters_billion": 7.0,
            "batch_size": 1,
            "optimizer": "adamw",
            "param_precision": "fp16",
            "optimizer_precision": "fp32",
            "sequence_length": 2048,
            "hidden_size": 4096,
            "num_layers": 32,
        }

        start_time = time.time()
        response = client.post("/api/v1/calculate/memory", json=request_data)
        end_time = time.time()

        response_time_ms = (end_time - start_time) * 1000

        assert response.status_code == 200
        # 响应时间应该小于100ms
        assert response_time_ms < 100

    def test_training_time_calculation_response_time(self, client):
        """测试训练时间计算的响应时间"""
        import time

        request_data = {
            "total_flops": 8.4e23,
            "gpu_tflops": 1980.0,
            "num_gpus": 8,
            "model_type": "llm",
            "precision": "bf16",
            "utilization_level": "medium",
            "communication_overhead_ratio": 0.1,
        }

        start_time = time.time()
        response = client.post("/api/v1/calculate/time", json=request_data)
        end_time = time.time()

        response_time_ms = (end_time - start_time) * 1000

        assert response.status_code == 200
        # 响应时间应该小于100ms
        assert response_time_ms < 100

    def test_complex_calculation_response_time(self, client):
        """测试复杂计算的响应时间（带宽检查+通信效率）"""
        import time

        request_data = {
            "parameters_billion": 70.0,
            "total_flops": 8.4e23,
            "num_gpus": 8,
            "gpu_tflops": 1980.0,
            "strategy": "tp",
            "interconnect_type": "nvlink",
            "bandwidth_gbps": 900.0,
        }

        start_time = time.time()
        response = client.post(
            "/api/v1/calculate/communication-efficiency", json=request_data
        )
        end_time = time.time()

        response_time_ms = (end_time - start_time) * 1000

        assert response.status_code == 200
        # 响应时间应该小于2秒
        assert response_time_ms < 2000

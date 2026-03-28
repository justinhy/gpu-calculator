#!/bin/bash
# GPU Calculator启动脚本

echo "🎮 启动GPU算力计算工具..."

# 创建日志目录
mkdir -p logs

# 检查数据库是否存在
if [ ! -f "data/gpus.db" ]; then
    echo "📊 初始化数据库..."
    cd src
    python -c "from gpu_calculator.database import initialize_database; initialize_database()"
    cd ..
fi

# 启动API服务
echo "🚀 启动API服务 (http://localhost:8000)..."
cd src/gpu_calculator/api
python -m uvicorn main:app --host 0.0.0.0 --port 8000 > ../../../logs/api.log 2>&1 &
API_PID=$!
cd ../../..

# 等待API启动
echo "⏳ 等待API服务启动..."
sleep 3

# 检查API是否成功启动
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ API服务启动成功！"
    echo "   API文档: http://localhost:8000/docs"
    echo "   API健康检查: http://localhost:8000/health"
else
    echo "⚠️  API服务可能未正常启动，查看日志："
    tail -20 logs/api.log
fi

# 启动Streamlit Web UI
echo "🌐 启动Streamlit Web UI (http://localhost:8501)..."
cd src/gpu_calculator/web
streamlit run main.py --server.port 8501 --server.address 0.0.0.0 > ../../../logs/web.log 2>&1 &
WEB_PID=$!
cd ../../..

echo ""
echo "🎉 服务启动完成！"
echo ""
echo "访问地址："
echo "  - Web UI: http://localhost:8501"
echo "  - API: http://localhost:8000"
echo "  - API文档: http://localhost:8000/docs"
echo ""
echo "进程ID："
echo "  - API: $API_PID"
echo "  - Web: $WEB_PID"
echo ""
echo "停止服务："
echo "  kill $API_PID  # 停止API"
echo "  kill $WEB_PID  # 停止Web UI"
echo ""
echo "查看日志："
echo "  - API: tail -f logs/api.log"
echo "  - Web: tail -f logs/web.log"

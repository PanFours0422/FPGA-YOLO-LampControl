# FPGA-YOLO-LampControl
基于FPGA-SoC开发板，结合轻量级YOLO算法，实现摄像头输入图像的人像识别，进而控制继电器开关灯泡，完成“识别到人就亮灯，人走灯灭”的智能控制功能。
# FPGA-SoC 人像识别智能灯控项目

## 项目简介
基于FPGA-SoC开发板，结合轻量级YOLO算法，实现摄像头输入图像的人像识别，进而控制继电器开关灯泡，完成“识别到人就亮灯，人走灯灭”的智能控制功能。  
开发人员2名，项目周期约18天（2025.7.3 - 7.20），边学边做。

## 功能模块
- FPGA按键控制继电器，点亮/熄灭灯泡
- 摄像头图像采集及预处理
- YOLO轻量级模型训练与部署（基于ARM/Linux侧）
- 图像识别结果驱动继电器，实现智能开关灯

## 环境搭建
- FPGA开发：Intel Quartus Prime Lite Edition 18.1  
- 模拟仿真：ModelSim  
- SoC开发环境：ARM Linux，交叉编译工具链  
- 摄像头接口调试：V4L2（Linux视频采集框架）  
- 机器学习训练环境：Python 3.x，PyTorch，Ultralytics YOLO框架  
- 版本控制：Git，GitHub仓库管理代码与文档

## 项目结构

```
FPGA-YOLO-LampControl/
├── fpga/               # Verilog/VHDL代码，仿真testbench
│   ├── rtl/            # 原始Verilog代码（register-transfer level）
│   ├── tb/             # Testbench文件
│   └── ip/             # IP核（如PLL、RAM）
│
├── soc/                # ARM侧C代码，运行在HPS端（如摄像头、YOLO、GPIO控制）
│   └── drivers/        # Linux驱动代码或用户空间控制脚本
│
├── yolo_model/         # YOLO模型训练脚本和权重文件
│   ├── weights/        # .onnx/.tflite/.bin模型
│   └── train/          # Python训练脚本
│
├── tests/              # 实验录像、测试脚本、逻辑分析波形
├── docs/               # 设计方案、实验记录、Markdown文档
├── tools/              # 项目相关的转换工具、数据处理等脚本
├── Makefile            # 自动构建脚本（可选）
├── README.md           # 项目简介说明
└── .gitignore          # Git 忽略配置
```

## 开发流程
1. FPGA基础学习及按键控制继电器实验  
2. 摄像头模块调研及接口开发  
3. YOLO模型选择、训练和导出  
4. YOLO模型部署到SoC侧，完成推理功能  
5. 利用识别结果控制继电器，实现闭环控制  
6. 联调系统、优化性能、准备项目展示材料

## 团队协作与版本控制规范
- 所有代码和文档均托管于GitHub仓库，主分支为 `main`  
- 开发新功能时，基于 `main` 创建功能分支（`feature/xxx`）  
- 功能完成后提交PR，由另一人审核后合并  
- 提交信息需简洁明了，格式统一，如：
feat: 完成继电器控制模块设计  
fix: 修复摄像头采集延迟问题  
docs: 补充README摄像头部分说明
- 定期Pull最新代码，避免冲突  
- 编写代码时保持良好注释和代码风格  

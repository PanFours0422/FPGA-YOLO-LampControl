# FPGA-YOLO-LampControl

基于FPGA-SoC开发板，结合轻量级YOLO算法，实现摄像头输入图像的人像识别，进而控制继电器开关灯泡，完成“识别到人就亮灯，人走灯灭”的智能控制功能。

# FPGA-SoC 人像识别智能灯控项目

## 项目简介

本项目基于FPGA-SoC开发板，结合轻量级YOLO算法，实现摄像头图像中的人像识别，通过网络将识别结果发送至HPS，由HPS控制FPGA端GPIO输出，实现驱动继电器控制灯泡的智能闭环控制系统。
开发人员2名，项目周期约18天（2025.7.3 - 7.28），边学边做。

## 功能模块

* FPGA控制GPIO驱动继电器，实现灯泡通断
* 摄像头图像采集与YOLO推理运行于远程PC
* YOLO轻量级模型实时识别人像并通过Socket发送结果
* HPS端接收识别结果并通过控制信号驱动FPGA完成响应

## 环境搭建

* FPGA开发：Intel Quartus Prime Lite Edition 18.1
* 模拟仿真：ModelSim
* SoC开发环境：ARM Linux，交叉编译工具链
* HPS通信开发：Socket TCP通信，Python/C语言混合实现
* 机器学习推理环境：Python 3.x，PyTorch，YOLOv5/YOLOv8（运行在PC）
* 版本控制：Git，GitHub仓库管理代码与文档

## 项目结构

```
FPGA-YOLO-LampControl/
├── fpga/               # Verilog/VHDL代码，仿真testbench
│   ├── rtl/            # 原始Verilog代码（register-transfer level）
│   ├── tb/             # Testbench文件
│   └── ip/             # IP核（如PLL、RAM）
│
├── soc/                # HPS端C/Python通信代码，与FPGA控制交互逻辑
│   └── drivers/        # Linux用户空间控制程序（如控制FPGA的PIO）
│
├── yolo_model/         # YOLO模型训练与推理脚本（运行于远程PC）
│   ├── weights/        # .onnx/.pt模型文件
│   └── train/          # Python训练脚本
│
├── tests/              # 实验录像、测试脚本、逻辑分析波形
├── docs/               # 设计方案、实验记录、Markdown文档
├── tools/              # 项目相关的辅助脚本（模型转换、数据分析等）
├── Makefile            # 自动构建脚本（可选）
├── README.md           # 项目简介说明
└── .gitignore          # Git 忽略配置
```

## 开发流程

1. FPGA基础学习与继电器控制实验
2. 搭建Socket通信框架（PC发送识别结果 → HPS接收）
3. YOLO模型选择、训练和部署至PC端
4. 摄像头图像识别 + 推理结果通过网络传输
5. HPS接收识别结果并向FPGA发送控制信号
6. FPGA控制GPIO → 驱动继电器 → 实现闭环控制
7. 联调系统、状态优化、防抖机制实现
8. 整理代码文档、准备演示视频与PPT材料

## 团队协作与版本控制规范

* 所有代码和文档均托管于GitHub仓库，主分支为 `main`
* 开发新功能时，基于 `main` 创建功能分支（`feature/xxx`）
* 功能完成后提交PR，由另一人审核后合并
* 提交信息需简洁明了，格式统一，如：
  feat: 完成继电器控制模块设计
  fix: 修复摄像头采集延迟问题
  docs: 补充README摄像头部分说明
* 定期Pull最新代码，避免冲突
* 编写代码时保持良好注释和代码风格


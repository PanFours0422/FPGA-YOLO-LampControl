import cv2
import torch
import numpy as np
import time
from models.experimental import attempt_load
from utils.general import non_max_suppression, scale_boxes
from utils.plots import Annotator
from utils.torch_utils import select_device


class GrayscaleYOLODetector:
    def __init__(self, model_path, device='0', img_size=320, conf_thres=0.5, iou_thres=0.45):
        """
        初始化灰度YOLO检测器

        参数:
            model_path: 训练好的模型路径 (.pt文件)
            device: 计算设备 ('cuda:0' 或 'cpu')
            img_size: 模型输入尺寸
            conf_thres: 置信度阈值
            iou_thres: NMS IoU阈值
        """
        # 设备选择
        self.device = select_device(device)
        self.half = self.device.type != 'cpu'  # 使用半精度(FP16)如果支持

        # 加载训练好的模型
        self.model = attempt_load(model_path, device=self.device)
        if self.half:
            self.model.half()  # 转换为FP16加速推理

        # 获取类别名称
        self.names = self.model.module.names if hasattr(self.model, 'module') else self.model.names

        # 设置参数
        self.img_size = img_size
        self.conf_thres = conf_thres
        self.iou_thres = iou_thres

        # 预热模型
        self._warmup_model()

    def _warmup_model(self):
        """预热模型以稳定推理速度"""
        print("预热模型...")
        dummy_input = torch.zeros((1, 1, self.img_size, self.img_size), device=self.device)
        if self.half:
            dummy_input = dummy_input.half()
        for _ in range(3):
            _ = self.model(dummy_input)

    def preprocess(self, img):
        """
        单通道灰度图像预处理

        参数:
            img: 单通道灰度图像 (H, W)

        返回:
            tensor: 预处理后的张量
            orig_shape: 原始图像尺寸 (H, W)
            new_shape: 调整后的尺寸 (new_H, new_W)
        """
        # 确保图像是单通道
        if len(img.shape) == 3:
            img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        orig_h, orig_w = img.shape[:2]

        # 调整大小并保持宽高比
        r = min(self.img_size / orig_h, self.img_size / orig_w)
        new_h, new_w = int(orig_h * r), int(orig_w * r)
        #print(f"原始尺寸: {orig_h}x{orig_w}, 新尺寸: {new_w}x{new_h}, 目标尺寸: {self.img_size}")
        # 调整大小
        resized = cv2.resize(img, (new_w, new_h))

        # 创建填充图像
        padded = np.full((self.img_size, self.img_size), 114, dtype=np.uint8)
        padded[:new_h, :new_w] = resized

        # 添加批次,通道维度 (H, W) -> (1,1, H, W)
        tensor = torch.from_numpy(padded).to(self.device)
        tensor = tensor.unsqueeze(0)  # 添加批次维度
        tensor = tensor.unsqueeze(0)  # 添加通道维度
        # 转换为半精度并归一化
        if self.half:
            tensor = tensor.half()
        else:
            tensor = tensor.float()
        tensor /= 255.0  # 0-255 归一化到 0.0-1.0

        return tensor, (orig_h, orig_w), (new_h, new_w)

    def detect(self, img):
        """
        在单帧灰度图像上进行目标检测

        参数:
            img: 输入灰度图像 (H, W) 或 (H, W, 1)

        返回:
            detections: 检测结果 [x1, y1, x2, y2, conf, cls]
            processed_img: 带检测框的图像 (三通道用于显示)
        """
        # 预处理
        tensor, orig_shape, new_shape = self.preprocess(img)

        # 模型推理
        with torch.no_grad():
            pred = self.model(tensor)[0]

        # 后处理 (NMS)
        pred = non_max_suppression(pred, self.conf_thres, self.iou_thres)

        # 创建用于显示的三通道图像
        if len(img.shape) == 2:
            display_img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        else:
            display_img = img.copy()
            if display_img.shape[2] == 1:
                display_img = cv2.cvtColor(display_img, cv2.COLOR_GRAY2BGR)

        # 初始化Annotator
        annotator = Annotator(
            im=display_img,
            line_width=2,  # 线宽
            example=str(self.names)  # 用于字体大小的示例字符串
                )
        # 处理检测结果
        detections = []
        det = pred[0]  # 获取第一个批次的检测结果
        if len(det):
            # 将检测框缩放回原始图像尺寸
            det[:, :4] = scale_boxes(tensor.shape[2:], det[:, :4], orig_shape).round()
            # 使用Annotator绘制检测结果
            for *xyxy, conf, cls in reversed(det):
                # 创建标签
                label = f'{self.names[int(cls)]} {conf:.2f}'

                # 使用Annotator绘制框和标签
                annotator.box_label(
                    box=xyxy,
                    label=label,
                    color=(0, 255, 0)  # BGR格式的绿色
                )

                detections.append([xyxy, conf, cls])

            # 获取带标注的图像
        display_img = annotator.result()

        return detections, display_img


# 主函数
def main():
    # 初始化检测器
    detector = GrayscaleYOLODetector(
        model_path="E:/yoloProject/runs/train/exp17/weights/best.pt",  # 替换为你的模型路径
        device='0',  # '0' 表示第一个GPU, '' 表示自动选择
        img_size=320,
        conf_thres=0.5,
        iou_thres=0.45
    )

    # 设置灰度摄像头
    max_retries = 3
    retry_count = 0
    cap = None

    while retry_count < max_retries:
        try:
            cap = cv2.VideoCapture(0)
            if cap.isOpened():
                print("摄像头初始化成功")
                try:
                    #cap.set(cv2.CAP_PROP_CONVERT_RGB, 0)  # 禁用自动RGB转换
                    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 360)
                    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 360)
                    # 测试读取一帧
                    ret, test_frame = cap.read()
                    if ret and test_frame is not None and test_frame.size > 0:
                        print(f"测试帧尺寸: {test_frame.shape}")
                        break
                except:
                    print("无法设置摄像头参数，使用默认值")
                    break
            else:
                print(f"摄像头初始化失败，重试 {retry_count + 1}/{max_retries}")
                retry_count += 1
                time.sleep(1)  # 等待1秒重试
        except Exception as e:
            print(f"摄像头初始化异常: {e}")
            retry_count += 1
            time.sleep(1)

    if cap is None or not cap.isOpened():
        print("无法打开摄像头，退出程序")
        exit()
    # FPS计算
    fps_counter = 0
    fps = 0
    start_time = time.time()

    # 实时检测循环
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        # 对于单通道摄像头，frame可能是二维数组 (H, W)
        if len(frame.shape) == 3 and frame.shape[2] > 1:
            # 如果摄像头输出的是三通道，转换为灰度
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # 执行检测
        detections, display_img = detector.detect(frame)

        # 计算FPS
        fps_counter += 1
        if time.time() - start_time >= 1.0:
            fps = fps_counter
            fps_counter = 0
            start_time = time.time()

        # 显示FPS
        cv2.putText(display_img, f'FPS: {fps}', (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        # 显示结果
        cv2.imshow('Grayscale YOLO Detection', display_img)

        # 按'q'退出
        if cv2.waitKey(1) == ord('q'):
            break

    # 清理资源
    cap.release()
    cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
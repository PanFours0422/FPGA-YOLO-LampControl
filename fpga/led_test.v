module led_test (
    input  wire        CLOCK_50,    // 50MHz时钟
    input  wire [3:0]  KEY,         // KEY[3:0] 四个按键
    output reg  [9:0]  LEDR         // LED输出
);

reg [24:0] counter;       // 用于0.25秒计数（25M）
reg [3:0]  index;         // 当前亮灯的编号
reg        running;       // 是否正在跑马灯
reg        direction;     // 0: 从0到9，1: 从9到0

// 按键检测（低电平有效）
wire key0 = ~KEY[0];
wire key1 = ~KEY[1];
wire key2 = ~KEY[2];
wire key3 = ~KEY[3];

always @(posedge CLOCK_50) begin
    if (key2 || key3) begin
        running   <= 1;
        direction <= key3;  // key3=1 时为向左跑
    end else if (!(key2 || key3)) begin
        running <= 0;
    end
end

// 0.25 秒计数器 + 状态移动
always @(posedge CLOCK_50) begin
    if (running) begin
        if (counter < 12_500_000) begin  //测试用 100，开发12_500_000
            counter <= counter + 1;
        end else begin
            counter <= 0;
            if (direction == 0) begin
                index <= (index == 9) ? 0 : index + 1;
            end else begin
                index <= (index == 0) ? 9 : index - 1;
            end
        end
    end else begin
        counter <= 0;
        index   <= 0;
    end
end

// LED 显示逻辑
always @(*) begin
    if (key0)
        LEDR = 10'b0000011111;
    else if (key1)
        LEDR = 10'b1111100000;
    else if (running)
        LEDR = 10'b0000000001 << index;
    else
        LEDR = 10'b0000000000;
end

endmodule

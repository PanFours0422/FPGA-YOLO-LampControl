`timescale 1ns / 1ps

module led_test_tb;

reg CLOCK_50;
reg [3:0] KEY;
wire [9:0] LEDR;

led_test uut (
    .CLOCK_50(CLOCK_50),
    .KEY(KEY),
    .LEDR(LEDR)
);

// 生成50MHz时钟 (周期20ns)
initial begin
    CLOCK_50 = 0;
    forever #10 CLOCK_50 = ~CLOCK_50;
end

// 主测试逻辑
initial begin
    // 初始化
    KEY = 4'b1111; // 全部松开（高电平）
    #100;

    // 测试 key0：显示右侧亮
    KEY[0] = 0; #100;
    KEY[0] = 1; #100;

    // 测试 key1：显示左侧亮
    KEY[1] = 0; #100;
    KEY[1] = 1; #100;

    // 启动跑马灯（key2）向右
    KEY[2] = 0; #100;
    KEY[2] = 1;

    // 跑一段时间（0.25s = 25M周期 = 0.25s * 1e9ns / 20ns = 12_500_000 cycles）
    repeat(13000000) @(posedge CLOCK_50);

    // 停止跑马灯
    KEY = 4'b1111;
    #200;

    // 启动跑马灯（key3）向左
    KEY[3] = 0; #100;
    KEY[3] = 1;

    repeat(13000000) @(posedge CLOCK_50);

    // 停止
    KEY = 4'b1111;
    #200;

    $stop;
end

endmodule

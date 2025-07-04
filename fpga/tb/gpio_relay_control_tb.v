`timescale 1ns/1ps

module gpio_relay_control_tb;

    reg  [3:0] SW;
    wire       GPIO_OUT;

    // 实例化待测试模块
    gpio_relay_control uut (
        .SW(SW),
        .GPIO_OUT(GPIO_OUT)
    );

    initial begin
        // 初始化
        SW = 4'b0000;

        // 观察默认状态
        #10;
        $display("Time: %t | SW[0]=%b | GPIO_OUT=%b", $time, SW[0], GPIO_OUT);

        // 设置SW[0]为1
        SW[0] = 1;
        #10;
        $display("Time: %t | SW[0]=%b | GPIO_OUT=%b", $time, SW[0], GPIO_OUT);

        // 设置SW[0]为0
        SW[0] = 0;
        #10;
        $display("Time: %t | SW[0]=%b | GPIO_OUT=%b", $time, SW[0], GPIO_OUT);

        // 设置SW[0]为1
        SW[0] = 1;
        #10;
        $display("Time: %t | SW[0]=%b | GPIO_OUT=%b", $time, SW[0], GPIO_OUT);

        $stop;
    end

endmodule

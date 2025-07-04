module gpio_relay_control (
    input  wire [3:0] SW,          // 板载拨码开关
    output wire       GPIO_OUT     // GPIO 控制输出
);

    assign GPIO_OUT = SW[0];       // SW[0]控制GPIO输出高低电平

endmodule

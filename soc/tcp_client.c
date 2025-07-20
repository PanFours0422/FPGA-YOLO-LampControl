#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>         // read(), write(), close()
#include <arpa/inet.h>      // sockaddr_in, inet_addr()
#include <errno.h>
#include <signal.h>

#define SERVER_IP "192.168.190.232"
#define SERVER_PORT 8888
#define BUFFER_SIZE 2    // 只接受一个字符 + \0

volatile sig_atomic_t keep_running = 1;

void int_handler(int dummy) {
    keep_running = 0;
}

int main() {
    int sockfd;
    struct sockaddr_in server_addr;
    char buffer[BUFFER_SIZE];

    // 捕捉 Ctrl+C 信号，优雅退出
    signal(SIGINT, int_handler);

    while (keep_running) {
        // 1. 创建 socket
        if ((sockfd = socket(AF_INET, SOCK_STREAM, 0)) < 0) {
            perror("Socket creation failed");
            sleep(3);  // 防止过快重试
            continue;
        }

        // 2. 设置服务器地址
        memset(&server_addr, 0, sizeof(server_addr));
        server_addr.sin_family = AF_INET;
        server_addr.sin_port = htons(SERVER_PORT);
        server_addr.sin_addr.s_addr = inet_addr(SERVER_IP);

        // 3. 尝试连接服务器
        printf("Connecting to server %s:%d ...\n", SERVER_IP, SERVER_PORT);
        if (connect(sockfd, (struct sockaddr*)&server_addr, sizeof(server_addr)) < 0) {
            perror("Connect failed");
            close(sockfd);
            sleep(3);  // 重连等待
            continue;
        }

        printf("Connected to server.\n");

        // 4. 进入接收循环
        while (keep_running) {
            memset(buffer, 0, BUFFER_SIZE);
            ssize_t bytes_received = read(sockfd, buffer, 1);  // 一次只读一个字节

            if (bytes_received <= 0) {
                perror("Connection lost or error");
                close(sockfd);
                break;  // 回到外层，尝试重连
            }

            // 打印收到的内容
            printf("Received: '%c'\n", buffer[0]);

            // TODO: 控制FPGA GPIO，根据 buffer[0]
            if (buffer[0] == '1') {
                // 打开灯：控制GPIO高电平
                printf("[TODO] Turn ON the lamp\n");
            } else if (buffer[0] == '0') {
                // 关闭灯：控制GPIO低电平
                printf("[TODO] Turn OFF the lamp\n");
            } else {
                printf("Invalid data received: %c\n", buffer[0]);
            }
        }

        // socket关闭由外层控制
    }

    printf("Client exiting...\n");
    return 0;
}

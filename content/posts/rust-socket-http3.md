+++
title = " Socket 编程"
date = 2026-06-25T00:40:00+08:00
tags = ["网络编程", "C", "Go"]
categories = ["后端工程"]
draft = false
AUTHOR = "LW"
+++

## Socket {#socket}

现在看来理所当然的 `网络编程` 几十年前是一系列按循序执行的底层函数，被统称为 `Socket API`


### C 语言世界里的Socket 编程 {#c-语言世界里的socket-编程}


#### 服务端5步 {#服务端5步}

一个C语言的Tcp服务器，生命周期分为5个不可或缺的部分：

1.  socket() 创建底座，定义什么网络（IPV4/AF_INET）,什么类型（TCP/SOCK_STREAM）
2.  bind() 绑定地址4.  accept() 接受链接
5.  read()/write() 数据交换，使用 `close()` 关闭这个连接


#### 客户端3步 {#客户端3步}

1.  socket（）
2.  connect()
3.  read()/write()


#### 痛点： {#痛点}

-   流程繁琐
-   细节处理繁琐： 手动处理 sockaddr 结构体，时刻防止字节序问题
-   心智负担重
-   错误处理啰嗦， 每个系统调用都可能失败


### Go 语言的网络编程 {#go-语言的网络编程}


#### GO Tcp server 相当简单 {#go-tcp-server-相当简单}

```go
package main

import (
	"bufio"
	"fmt"
	"io"
	"log"
	"net"
)

func handleConnection(conn net.Conn) {
	defer conn.Close()
	log.Printf("Client connected: %s",conn.RemoteAddr())

	reader := bufio.NewReader(conn)
	for {
		message, err := reader.ReadString('\n')
		if err != nil {
			if err == io.EOF {
				log.Printf("Client disconnected: %v", err)
			} else {
				log.Printf("Error reading form client: %v", err)
			}
			return
		}

		log.Printf("Recevied: %s",string(message))
		conn.Write([]byte(message))
	}

}

func main() {
	listener, err := net.Listen("tcp",":8080")
	if err != nil {
		log.Fatalf("Failed to listen:%v",err)
	}

	defer listener.Close()

	for {
		conn,err := listener.Accept()
		if err != nil {
			log.Printf("Failed accept:%v",err)
			continue
		}

	}
}
```


#### Go Tcp client {#go-tcp-client}

```go
package main
import (
	"bufio"
	"fmt"
	"log"
	"net"
	"os"
)

func main(){
	conn,err := net.Dial("tcp","localhost:8000")
	if err != nil {
		log.Fatalf("Faild to connect:%v", err)
	}
	defer conn.Close()

	log.Println("connected to server")

	scanner := bufio.NewScanner(os.Stdin)
	serverReader := Reader.NewReader(conn)

	fmt.Printf("Enter text to send to the server:")

	for scanner.Scan(){
		text := scanner.Text()
		if text == "exit" {
			break
		}

		_, err := conn.Write([]byte(text + "\n"))
		if err != nil {
			log.Printf("Failed to write to server: %v", err)
			return
		}

		response, err := serverReader.ReadString("\n")
		if err != nil {
			log.Printf("Failed to read server: %v",err)
			return
		}
		fmt.Printf("Echo from server: %v", err)
	}

	if err := scanner.Err(); err != nil {
		log.Printf("Error reading from stdin: %v", err)
	}

	log.Println("connect closed")
}

```

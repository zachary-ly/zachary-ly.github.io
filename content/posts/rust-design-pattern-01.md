+++
title = "Rust Design Pattern 01"
date = 2026-07-10T14:29:00+08:00
tags = ["Rust", "设计模式", "内存管理"]
categories = ["设计模式"]
draft = false
AUTHOR = "LW"
+++

## 使用内存处理大量结构化数据 <span class="tag"><span class="ATTACH">ATTACH</span></span> {#使用内存处理大量结构化数据}

场景： 处理大量文本消息，结构：又一个 `Header` 后面是不同的消息块，每个消息块也是一个
包含 `header` 的子消息。

-   需要保留消息的原始未解析形式，所有消息保存再内存中
-   数据量巨大，并且都在内存中，使用引用字节而不是复制数据

{{< figure src="/ox-hugo/_20260707_102946screenshot.jpg" >}}


### 根据需求实现一个处理函数 {#根据需求实现一个处理函数}

1.  接收内存中消息的引用和一个快标识符
2.  保持消息的完整性
3.  在消息中查找该标识符对应的特定块
4.  返回一个用于度需该数据块字节的对象（禁止复制）

<!--listend-->

```rust
use std::io::{Cursor,Read};

fn find_block(_message:&[u8], _block_id:u64) -> (usize, usize) {
    todo!()
}

struct BlockReader<'a> {
    message: Vec<u8>,
    block_reader: Cursor<&'a[u8]>
}

impl Read for BlockReader<'_> {
    fn read(&mut self, buf:&mut[u8]) -> std::io::Result<usize> {
        self.block_reader.read(buf)
    }
}

fn new_block_reader(message: Vec<u8>,block_id:u64) -> BlockReader<'static> {
    let(pos,count) = find_block(&message,block_id);
    //error: message is borrowed can not move
    let slice = &message[pos..(pos+count)];
    BlockReader {
        // error: move out
        message,
        block_reader: Cursor::new(slice)
    }
}

```

以面代码 `编译器` 无法通过编译，这里到底发生了什么？

-   `Rust 并非是面向对象的语言`
-   `Rust的借用检查器禁止了大多数语言中很自然的设计` rust限制了数据的使用和共享访视
-   `Rust使用函数式编程规范来执行常见任务`
-   `Rust的高级类型系统是高效设计该语言的核心`
-   `Rust拥有很多独特的特性，以帮助编写正确且符合惯用语法的的代码`
-   `Rust有本身固有的架构原则核模式`
    关注 `数据流` `限制可变性范围` `模块化` 避免即用问题，对于掌握Rust至关重要

[Rust 设计模式开始：设计一个计算器]({{< relref "rust-design-pattern-02" >}})

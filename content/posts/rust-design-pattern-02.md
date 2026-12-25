+++
title = "Rust Design Pattern 02"
date = 2026-07-10T14:12:00+08:00
tags = ["Rust", "设计模式", "类型系统"]
categories = ["设计模式"]
draft = false
AUTHOR = "LW"
+++

## 构建一个用于贯穿所有内容的 `计算器` {#构建一个用于贯穿所有内容的-计算器}

1.  使用再Rust中行不通的凡是来设计
2.  使用不合常规的模式和技巧
3.  通过变通方法来解决报错
4.  想办法欺骗编译器

通过以上方式来不断犯错，并修正的过程来了解和熟悉 `Rust`

```rust
fn evaluate_expression(_expression: &str) -> Result<String, String> {
    todo!()
}

fn main() {
    let mut buf = String::new();
    loop {
        println!("> ");
        stdout().flush().unwrap();

        buf.clear();
        stdin().read_line(&mut buf).unwrap();

        if buf.trim() == "exit" {
            exit(0)
        }

        match evaluate_expression(&buf) {
            Ok(result) => println!("{result}"),
            Err(error) => println!("Error: {error}"),
        }
    }
}

```


## Rust 不是一种OOP语言 {#rust-不是一种oop语言}

`WHY`
`Rust` 又很多特性和熟悉的面向对象的语言在表面上相似。

-   `Trait` 跟java的 `Interface` 以及 c++的 `Abstract Class` 很像
    结构体通过 `impl` 块附加方法，类似具有封装行为的类； `Drop` trait 提供了清理的功能 类似于
    我们熟悉的 `析构函数`
-   `Rust` 没有继承，多态以及其他的面向对象的设计方法。


### Struct 不是 Classes {#struct-不是-classes}

struct 有方法  字段  构造函数 和封装，以及类拥有的大部分功能。但是它不是classes


### 组合优于继承，但是继承还是在日常开发中占比比较正要，但是RUST不支持这种思维方式。 {#组合优于继承-但是继承还是在日常开发中占比比较正要-但是rust不支持这种思维方式}

可以使用 `trait` 来实现 **多态性** 以及看起来像 **继承** 的处理方式。


### trait 更准确像一种合约 {#trait-更准确像一种合约}


## Rust 对多态有不同的思维 {#rust-对多态有不同的思维}

使用一段时间的rust，你会非常清楚类型是有大小的， **编译器** 会经常提醒你
编译器会认为 `不同的类型代表的就是不同的事务`
比如 参数是 `imply TraitName` ，实现了这个trait的任何结构体，在其他语言中非常常见，比如java
但是在rust中实际上 `泛型` 的语法糖，我们必须使用 `Box<dyn TraitName>` 进行 `boxed trait` 的操作。
rust 要求我们必须选择支付堆上存储的成本，支付运行时动态分发的成本，以及管理动态引用的成本、


## 特性误用 <span class="tag"><span class="ATTACH">ATTACH</span></span> {#特性误用}

{{< figure src="/ox-hugo/_20260710_144333screenshot.jpg" >}}

-   一个抽象的 `Operator` 有两个抽象子类 `UnaryOperator`

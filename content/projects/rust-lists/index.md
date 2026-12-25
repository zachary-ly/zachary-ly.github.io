---
title: "用链表学 Rust"
summary: "中文交互课：用动画、语音讲解和本地练习，跟着链表一步步弄懂 Rust 的所有权、Option 与迭代器。"
date: 2026-12-16
weight: 5
status: "active"
stack: ["Rust", "交互动画", "中文语音"]
repo: ""
demo: "/learn/rust-lists/"
tags: ["Rust", "数据结构"]
---

## 背景

*Learning Rust With Entirely Too Many Linked Lists* 是公认最适合啃 Rust 所有权的材料，但纯文字读起来，「这一步谁拥有这个节点」很难在脑子里画清楚。于是把它改编成一套中文交互课：把指针和所有权的变化画出来、讲出来，再配一个能在本机跑的练习包。

## 每一课有什么

- **动画讲解**：约 2–3 分钟的普通话讲解，播放器可开关字幕，中途有预测题。
- **自己试一遍**：页面里直接点 `push` / `pop`，看栈怎么变化。
- **本地练习**：下载只依赖 Rust 和 Cargo 的练习包，按提示让 `cargo test` 全部通过。

## 目前进度

| 课 | 内容 | 对应原书 |
|---|---|---|
| 01 · 旧链去哪了？ | 基础栈，`Box` 与 `mem::replace` | §2.1–2.6 |
| 02 · 遍历之后，栈还在吗？ | 泛型栈，`Option`、三种迭代器 | §3.1–3.6 |

后续章节（持久化栈、`Rc`/`RefCell` 双端队列、不安全队列……）会陆续补上，课程首页列出了完整路线。

## 入口

**[▶ 进入课程](/learn/rust-lists/)**

内容依据 [Learning Rust With Entirely Too Many Linked Lists](https://rust-unofficial.github.io/too-many-lists/) 改编。

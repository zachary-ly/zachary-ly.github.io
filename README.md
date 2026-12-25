# Hugo Blog Starter

这是一个已经接入 `PaperMod` 的 Hugo 博客骨架，视觉方向是暗色像素街机风格（像素字体、像素边框、CRT 扫描线），浅色模式为米色纸张风格：

- 顶部简洁导航
- 首页 `home-info` 介绍区
- 文章页目录、阅读时长、代码复制按钮
- 内置搜索页、归档页、标签页

## 1. 本地启动

```bash
hugo server -D
```

打开：

```text
http://localhost:1313
```

## 2. 先改这几个配置

编辑 `hugo.yaml`：

- `baseURL`：正式域名，当前是 `https://fe.rustic.org.cn/`。换域名时同时改这里和 GitHub 仓库 Settings → Pages 里的自定义域名
- `title`：改成你的博客标题
- `params.author`：改成你的名字
- `params.profileMode.title` / `subtitle`：首页大标题和简介
- `params.arcade`：首页角色卡的职业和技能标签
- `params.socialIcons`：改成你自己的链接

## 3. 新建文章

```bash
hugo new content posts/my-first-post.md
```

把新文章里的 `draft: true` 改成 `false` 后即可发布。

## 4. 常用页面

- `content/about.md`：关于页
- `content/search.md`：搜索页
- `content/archives.md`：归档页

## 5. 主题与定制

样式都在 `assets/css/extended/brand.css`，模板覆盖在 `layouts/`，不要直接改 `themes/PaperMod`，这样主题以后好更新。

### 首页

首页是 `layouts/_partials/index_profile.html`，读取 `hugo.yaml` 里的：

- `params.profileMode`：名字、简介、头像、按钮
- `params.arcade.class` / `params.arcade.skills`：角色卡上的职业和技能标签

顶部状态栏的文章数、标签数、字数、天数在构建时自动统计。

### 头像、favicon、分享卡片

- 头像源文件是 `assets/images/avatar.png`，构建时自动生成像素风版本（首页、About 页、favicon、分享卡片都用它）。换头像只需替换这个文件。
- 没有封面图的页面会自动生成一张 1200×630 的像素风分享卡片（`layouts/_partials/og_image.html`），背景图由 `scripts/make-og-base.py` 生成。

### Shelf / About

- `content/shelf.md` 用 `layout: shelf`，在 front matter 里写 `items`（书、工具、文章、播客、资源）会显示为物品栏格子。
- `content/about.md` 用 `layout: about`，正文是自我介绍，front matter 里写 `timeline` 会显示为关卡地图。

两个文件的 front matter 里都有注释好的示例。

### 文章摘要

列表卡片的摘要会自动跳过代码块。想精确控制时，在文章 front matter 里写 `summary: "..."`（或 `description`）。

### 像素字体

中文像素字体（Fusion Pixel 12px，SIL OFL）只保留了常用 3500 字加站点里出现过的字，约 105KB。标题里出现罕见字时重新生成一次：

```bash
pip install fonttools brotli
python3 scripts/subset-fonts.py
```

### 独立页面：用链表学 Rust

交互课程原样放在 `static/learn/rust-lists/`，发布在 `/learn/rust-lists/`，入口是 Projects 里的 `content/projects/rust-lists/`。课程更新后重新同步一次再提交：

```bash
scripts/sync-rust-lists.sh [课程目录]
```

脚本会去掉已解压的练习目录（页面只链接 zip），把仅用于 `file://` 预览的 `offline.js` 换成空文件，并在课程首页加一个返回博客的链接。

「霓虹搭档」Pygame 教程同理，放在 `static/learn/neon-duo/`（入口 `/learn/neon-duo/tutorial/`），项目页是 `content/projects/neon-duo/`：

```bash
scripts/sync-neon-duo.sh [pygamedemo 项目目录]
```

它只复制教程页面实际链接到的文件（页面、`lessonNN.py`、链接的 zip、引用的素材和 `game.mp4`），保持原目录结构，相对链接不用改。

彩蛋：在任意页面按 ↑↑↓↓←→←→BA。

## 6. 部署到 GitHub Pages

仓库推到 GitHub 后，保留 `.github/workflows/hugo.yml`，再在仓库设置里启用 GitHub Pages。

工作流会自动：

- 安装 Hugo Extended
- 拉取主题 submodule
- 构建站点
- 发布到 GitHub Pages

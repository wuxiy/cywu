# 吴天 · Cy Wu

记录技术实践、AI 探索、创作与成长。博客使用 Hugo 和 PaperMod 构建，通过 GitHub Issues 写作，由 GitHub Actions 发布到 GitHub Pages。

## 写作与发布

1. 在 [Issues](https://github.com/wuxiy/cywu/issues) 中新建 Issue，标题是文章标题，正文使用 Markdown。
2. 准备发布时，为 Issue 添加 `published` 标签。保持 Issue 为打开状态；只有仓库所有者创建、带有该标签的 Issue 才会被收录。
3. 在 [Actions](https://github.com/wuxiy/cywu/actions/workflows/pages.yml) 查看构建和部署状态。文章网址为 `/posts/issue-编号/`。
4. 修改 Issue 正文或评论会触发重新发布；移除 `published` 标签或关闭 Issue 会在下次成功部署后将其从博客移除。其他标签可用于文章分类。

Issue 中的评论会以只读形式显示在博客上，读者可通过文章中的链接前往 GitHub 参与讨论。回应表情会在下次构建时更新；单独添加回应表情不会触发构建，可在 Actions 中手动运行工作流。

> [!IMPORTANT]
> 此仓库是公开的：即使没有添加 `published` 标签，Issue 和评论也对所有人可见。需要保密的草稿请保存在本地或私有位置。

## 关于页

同时带有 `published` 和 `about` 标签的 Issue 会作为 `/about/` 页面。只能有一个符合条件的关于页 Issue；修改该 Issue 即可更新简介。没有符合条件的 Issue 时，使用仓库中的 `content/about.md` 作为备用内容。

## 本地预览

先初始化固定版本的 PaperMod 子模块：

```bash
git submodule update --init --recursive
```

仅预览仓库内的静态页面：

```bash
hugo server
```

该命令不会拉取 Issue。完整预览需要 Hugo Extended 0.168.0、[isite](https://github.com/kemingy/isite) 0.4.1、Python 3.11 或更高版本，以及已登录 GitHub 的 `gh`：

```bash
bash scripts/build.sh http://localhost:1313/ /tmp/cywu-public
python3 -m http.server 1313 --directory /tmp/cywu-public
```

打开 `http://localhost:1313/`。构建脚本会清理指定输出目录中的旧文件，请使用专门的目录。若系统默认 `python3` 版本低于 3.11，可在构建命令前指定 `PYTHON=python3.12`。

运行发布条件校验测试：

```bash
python3 -m unittest discover -s tests -v
```

## 发布配置

GitHub Pages 的来源设为 GitHub Actions。工作流在 `main` 分支更新、Issue 或评论变化时构建，也可以手动运行；每次都在干净的临时目录中从 Issue 重新生成页面。生成的文章正文和评论数据不提交到仓库，Issue 是内容来源。

以后绑定自有域名时，在仓库的 Pages 设置中填写域名并按 GitHub 的提示配置 DNS。工作流从 Pages 设置读取站点地址；域名生效后重新运行工作流。

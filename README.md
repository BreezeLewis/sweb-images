# acr_mirror：用 GitHub Actions 把 SWE-bench 沙箱镜像中转到阿里云 ACR

> [AI] 2026-12-13 写。原因：H800 上的 Docker 镜像站拉 SWE-bench 镜像每分钟只有 10 MB 左右，研究者电脑经 Warpgate 上传约 214 KB/s。GitHub 的机器在国外，拉 Docker Hub 快，而且网络正常、能直接做 OpenHands 层。H800 从阿里云广州拉，国内速度快。

## 做了什么

每道题：从 Docker Hub 拉 SWE-bench 官方题目镜像 → 用 OpenHands SDK（commit b0789c7，和实验室电脑上 `build_oh_image.py` 同一版本）加装 agent-server（target=source-minimal）→ 推到
`crpi-7jd7v477haxs1en9.cn-guangzhou.personal.cr.aliyuncs.com/sweimg-lys/oh-<题号>:b0789c7`。

## 文件

| 文件 | 作用 |
|---|---|
| `.github/workflows/build-oh-images.yml` | 自动化流程，在 GitHub 网页的 Actions 页面手动运行 |
| `scripts/plan.py` | 把题目分成最多 4 组并行做 |
| `scripts/build_one.py` | 一组里逐道题：拉底层 → 加装 OpenHands → 推到阿里云 → 删掉本地镜像腾空间 |
| `tasks_all.txt` | 40 道题的 SWE-bench 镜像名（来自 `D:\SYSU-PhD\swe_test\oh_images.csv`） |
| `mapping.csv`（运行后在 Actions 页面下载） | 每道题：底层镜像、原来的 ghcr 标签、阿里云标签、用时、是否成功 |

## 需要在 GitHub 仓库里设的两个 Secret（研究者自己填，不写在文件里）

- `ACR_USERNAME`：阿里云账号全名
- `ACR_PASSWORD`：ACR 的 Registry 登录密码

## H800 上怎么用

```bash
docker login --username=<阿里云账号> crpi-7jd7v477haxs1en9.cn-guangzhou.personal.cr.aliyuncs.com
docker pull crpi-7jd7v477haxs1en9.cn-guangzhou.personal.cr.aliyuncs.com/sweimg-lys/oh-django-1776-django-12419:b0789c7
# 再打回原来的 ghcr 标签（mapping.csv 第 2 列），实验脚本按这个名字找镜像
docker tag <阿里云标签> <ghcr 标签>
```

## 检查

- 2026-12-13 本机：两个 Python 脚本编译通过，`plan.py` 对 40 道和 1 道题的输出正确，工作流 YAML 解析通过。还没在 GitHub 上实际跑过。

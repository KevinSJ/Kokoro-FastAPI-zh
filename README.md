[![CI](https://github.com/hsiang-han/Kokoro-FastAPI-zh/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/hsiang-han/Kokoro-FastAPI-zh/actions/workflows/ci.yml)

## 本版本变更说明 / Fork Changes

> 基于 [remsky/Kokoro-FastAPI](https://github.com/remsky/Kokoro-FastAPI) 的分支版本，以下为关键差异。
> Forked from [remsky/Kokoro-FastAPI](https://github.com/remsky/Kokoro-FastAPI), with key upstream differences listed below.

### PyTorch & CUDA 升级（支持 RTX 50 系列 GPU）/ PyTorch & CUDA Upgrade (RTX 50-series GPU Support)

PyTorch 升级至 2.10.0，CUDA 路线切换到 cu128（12.8），用于适配 NVIDIA Blackwell（RTX 5060–5090，sm_120）。

Upgraded to PyTorch 2.10.0 with CUDA cu128 (12.8) for NVIDIA Blackwell support.

参考 / References: [Issue #365](https://github.com/remsky/Kokoro-FastAPI/issues/365) · [PR #390](https://github.com/remsky/Kokoro-FastAPI/pull/390)

### Kokoro-82M-v1.1-zh 迁移（中文优化 + 宿主机可扩展模型/语音目录） / Kokoro-82M-v1.1-zh Migration (Chinese optimization + host-extensible model/voice directories)

已迁移到 `hexgrad/Kokoro-82M-v1.1-zh`，并按社区方案完成基线适配（Issue #214 / PR #237）。

- 默认配置：模型 `v1_1_zh/kokoro-v1_1-zh.pth`，语音 `zf_094`，`REPO_ID=hexgrad/Kokoro-82M-v1.1-zh`
- 中英混读：`lang_code='z'` 时启用 `en_callable`，英文片段由英文 pipeline 处理
- 下载与依赖：`docker/scripts/download_model.py` 支持下载 v1.1-zh 模型与 `voices/*.pt`，新增依赖 `huggingface-hub`
- Docker 映射已按 v1.1-zh 模型与语音目录调整（具体挂载路径请以各平台 compose 为准）

Migrated to `hexgrad/Kokoro-82M-v1.1-zh` with baseline adaptation based on the community approach (Issue #214 / PR #237).

- Default config: model `v1_1_zh/kokoro-v1_1-zh.pth`, voice `zf_094`, `REPO_ID=hexgrad/Kokoro-82M-v1.1-zh`
- Mixed Chinese/English reading: when `lang_code='z'`, `en_callable` is enabled and English segments are handled by the English pipeline
- Download and dependencies: `docker/scripts/download_model.py` supports downloading the v1.1-zh model and `voices/*.pt`, with added `huggingface-hub` dependency
- Docker mappings were updated for v1.1-zh model/voice directories (final mount paths should follow each platform compose file)

参考 / References: [Issue #214](https://github.com/remsky/Kokoro-FastAPI/issues/214) · [PR #237](https://github.com/remsky/Kokoro-FastAPI/pull/237)

---

## 快速导航 / Quick Navigation

- [测试范围说明 / Testing Scope](#测试范围说明--testing-scope)
- [一条命令启动（预构建镜像） / One-command Start](#一条命令启动预构建镜像--one-command-start-prebuilt-image)
- [源码部署 / Source Deployment](#源码部署--source-deployment)
- [Unraid Docker Compose 部署 / Unraid Docker Compose Deployment](#unraid-docker-compose-部署--unraid-docker-compose-deployment)
- [最小环境变量 / Minimal Environment Variables](#最小环境变量--minimal-environment-variables)
- [切换到 v1.0（英文模型） / Switch to v1.0](#切换到-v10英文模型--switch-to-v10)

## 测试范围说明 / Testing Scope

- 已完成实测：NVIDIA RTX 50 系列（Blackwell）+ CUDA 路线，以及 CPU 路线。
- 当前未实测：ROCm（受限于测试硬件条件），相关支持为配置级/依赖级适配，欢迎社区反馈。

- Verified in real environment: NVIDIA RTX 50 series (Blackwell) + CUDA stack, plus CPU path.
- Not yet tested in real hardware: ROCm (hardware-limited on our side). Support is currently at configuration/dependency compatibility level; community feedback is welcome.

## 一条命令启动（预构建镜像） / One-command Start (Prebuilt Image)

不编译源码、最简单直接：

```bash
docker run --rm -p 8880:8880 ghcr.io/hsiang-han/kokoro-fastapi-zh-cpu:latest
```

- 适用：CPU、Apple Silicon（M1/M2/M3）或先快速验证是否可用

启动后访问：

- API 服务地址：`http://localhost:8880`
- API 文档地址：`http://localhost:8880/docs`
- Web 界面地址：`http://localhost:8880/web`

NVIDIA GPU（同样一条命令）：

```bash
docker run --rm --gpus all -p 8880:8880 ghcr.io/hsiang-han/kokoro-fastapi-zh-gpu:latest
```

English:

The simplest way without building from source:

```bash
docker run --rm -p 8880:8880 ghcr.io/hsiang-han/kokoro-fastapi-zh-cpu:latest
```

- Use this for CPU, Apple Silicon (M1/M2/M3), or a quick smoke test

After startup, visit:

- API endpoint: `http://localhost:8880`
- API docs: `http://localhost:8880/docs`
- Web UI: `http://localhost:8880/web`

NVIDIA GPU (also one command):

```bash
docker run --rm --gpus all -p 8880:8880 ghcr.io/hsiang-han/kokoro-fastapi-zh-gpu:latest
```

## 源码编译部署 / Source Deployment

### Docker Compose

按下面步骤执行，第一次部署也可以成功。

1. 准备环境
   - 安装并启动 [Docker Desktop](https://www.docker.com/products/docker-desktop/)
   - 打开终端，确认 Docker 可用：
    ```bash
    docker --version
    docker compose version
    ```

2. 拉取代码（使用本仓库）

    ```bash
    git clone https://github.com/hsiang-han/Kokoro-FastAPI-zh.git
    cd Kokoro-FastAPI-zh
    ```

3. 选择运行模式（只选一个）
   - NVIDIA 显卡：
     ```bash
     cd docker/gpu
     ```
   - CPU（无 NVIDIA 显卡 / Apple Silicon / 仅想先跑通）：
     ```bash
     cd docker/cpu
     ```

4. 启动服务
   ```bash
   docker compose up --build
   ```
   - 首次启动会自动下载模型与语音，可能需要几分钟，请等待日志出现 `Uvicorn running on`。

5. 验证是否启动成功
   - 浏览器打开：`http://localhost:8880/docs`（能打开即成功）
   - Linux/macOS 终端验证：
     ```bash
     curl http://localhost:8880/v1/models
     ```
   - Windows PowerShell 验证：
     ```powershell
     Invoke-RestMethod http://localhost:8880/v1/models
     ```
   - API 服务地址：`http://localhost:8880`
   - API 文档地址：`http://localhost:8880/docs`
   - Web 界面地址：`http://localhost:8880/web`

6. 常用后续操作
   - 停止服务：在当前终端按 `Ctrl + C`
   - 后台运行：`docker compose up -d`
   - 查看日志：`docker compose logs -f`
   - 更新后重建：`docker compose up --build -d`

> 提示：如果你是 M1/M2/M3 Mac，请使用 `docker/cpu`。当前 GPU compose 依赖 CUDA，不支持 Apple Silicon。

English:

Follow the steps below. First-time deployment should work directly.

1. Prepare environment
   - Install and start [Docker Desktop](https://www.docker.com/products/docker-desktop/)
   - Open a terminal and verify Docker is available:
     ```bash
     docker --version
     docker compose version
     ```

2. Clone this repository

    ```bash
    git clone https://github.com/hsiang-han/Kokoro-FastAPI-zh.git
    cd Kokoro-FastAPI-zh
    ```

3. Choose one runtime mode
   - NVIDIA GPU:
     ```bash
     cd docker/gpu
     ```
   - CPU (no NVIDIA GPU / Apple Silicon / quick smoke test):
     ```bash
     cd docker/cpu
     ```

4. Start service
   ```bash
   docker compose up --build
   ```
   - First startup will auto-download model and voices. It may take a few minutes; wait until logs show `Uvicorn running on`.

5. Verify startup success
   - Open in browser: `http://localhost:8880/docs` (if reachable, deployment is successful)
   - Linux/macOS terminal check:
     ```bash
     curl http://localhost:8880/v1/models
     ```
   - Windows PowerShell check:
     ```powershell
     Invoke-RestMethod http://localhost:8880/v1/models
     ```
   - API endpoint: `http://localhost:8880`
   - API docs: `http://localhost:8880/docs`
   - Web UI: `http://localhost:8880/web`

6. Common follow-up operations
   - Stop service: press `Ctrl + C` in current terminal
   - Run in background: `docker compose up -d`
   - View logs: `docker compose logs -f`
   - Rebuild after update: `docker compose up --build -d`

> Tip: If you use M1/M2/M3 Mac, use `docker/cpu`. The current GPU compose depends on CUDA and does not support Apple Silicon.

## Unraid Docker Compose 部署 / Unraid Docker Compose Deployment

下面是只用 Unraid 网页界面完成 Docker Compose/Stack 部署的方法。

English:

Below is a Docker Compose/Stack deployment method using only the Unraid web UI.

#### 1) 前置条件

- 你已经安装并启用 Unraid 的 Docker 功能
- 你已经安装 Docker Compose Manager（或可创建 Stack 的 Compose 插件）
- 如果用 GPU 版，主机需已配置 NVIDIA 驱动/runtime
- 已创建挂载目录并配置好权限（参见 [挂载目录权限问题](#6-挂载目录权限问题permission-denied)）

English:

- Unraid Docker service is installed and enabled
- Docker Compose Manager (or another Stack-capable compose plugin) is installed
- For GPU mode, host NVIDIA driver/runtime must be configured
- Mount directories are created with proper permissions (see [permission section](#6-挂载目录权限问题permission-denied))

#### 2) 在 Unraid WebUI 创建 Stack

1. 进入 `Docker` 页面，打开 `Compose` / `Stacks` 管理页面
2. 点击 `Add New Stack`
3. Stack 名称建议填：`kokoro-fastapi-zh-gpu`（或 `kokoro-fastapi-zh-cpu`）
4. 将下面对应 YAML 直接粘贴到编辑框

English:

1. Go to `Docker` page and open `Compose` / `Stacks`
2. Click `Add New Stack`
3. Suggested stack name: `kokoro-fastapi-zh-gpu` (or `kokoro-fastapi-zh-cpu`)
4. Paste one of the YAML files below into the editor

#### 3) 粘贴 YAML（GPU 二选一）

English: Paste YAML (choose one)

**GPU（NVIDIA）**

```yaml
name: kokoro-fastapi-zh-gpu

services:
    kokoro-fastapi:
        image: ghcr.io/hsiang-han/kokoro-fastapi-zh-gpu:latest
        container_name: kokoro-fastapi-zh-gpu
        labels:
            net.unraid.docker.icon: https://raw.githubusercontent.com/hsiang-han/Kokoro-FastAPI-zh/master/assets/unraid-icon.png
        volumes:
            - /mnt/user/appdata/kokoro-fastapi-zh/models:/app/api/src/models
            - /mnt/user/appdata/kokoro-fastapi-zh/voices:/app/api/src/voices
        ports:
            - "8880:8880"
        environment:
            - PYTHONPATH=/app:/app/api
            - USE_GPU=true
            - PYTHONUNBUFFERED=1
            - REPO_ID=hexgrad/Kokoro-82M-v1.1-zh
            - DEFAULT_VOICE=zf_094
            - KOKORO_V1_FILE=v1_1_zh/kokoro-v1_1-zh.pth
            - VOICES_DIR=/app/api/src/voices/v1_1_zh
            - DEFAULT_VOICE_CODE=z
            - API_LOG_LEVEL=DEBUG
        deploy:
            resources:
                reservations:
                    devices:
                        - driver: nvidia
                            count: all
                            capabilities: [gpu]
```

**CPU**

```yaml
name: kokoro-fastapi-zh-cpu

services:
    kokoro-fastapi:
        image: ghcr.io/hsiang-han/kokoro-fastapi-zh-cpu:latest
        container_name: kokoro-fastapi-zh-cpu
        labels:
            net.unraid.docker.icon: https://raw.githubusercontent.com/hsiang-han/Kokoro-FastAPI-zh/master/assets/unraid-icon.png
        volumes:
            - /mnt/user/appdata/kokoro-fastapi-zh/models:/app/api/src/models
            - /mnt/user/appdata/kokoro-fastapi-zh/voices:/app/api/src/voices
        ports:
            - "8880:8880"
        environment:
            - PYTHONPATH=/app:/app/api
            - USE_GPU=false
            - PYTHONUNBUFFERED=1
            - REPO_ID=hexgrad/Kokoro-82M-v1.1-zh
            - DEFAULT_VOICE=zf_094
            - KOKORO_V1_FILE=v1_1_zh/kokoro-v1_1-zh.pth
            - VOICES_DIR=/app/api/src/voices/v1_1_zh
            - DEFAULT_VOICE_CODE=z
            - API_LOG_LEVEL=DEBUG
```

#### 4) 部署与验证

1. 点击 `Deploy`
2. 首次启动会自动下载模型/语音到：
        - `/mnt/user/appdata/kokoro-fastapi-zh/models/v1_1_zh/`
        - `/mnt/user/appdata/kokoro-fastapi-zh/voices/v1_1_zh/`
3. 在容器日志看到 `Uvicorn running on` 后，浏览器打开：`http://<你的UnraidIP>:8880/docs`
4. 能打开接口文档页面即部署成功

- API 服务地址：http://localhost:8880
- API 文档地址：http://localhost:8880/docs
- Web 界面地址：http://localhost:8880/web

English:

1. Click `Deploy`
2. First startup will auto-download model/voices to:
    - `/mnt/user/appdata/kokoro-fastapi-zh/models/v1_1_zh/`
    - `/mnt/user/appdata/kokoro-fastapi-zh/voices/v1_1_zh/`
3. Once logs show `Uvicorn running on`, open `http://<your Unraid IP>:8880/docs`
4. If docs page opens, deployment is successful

- API endpoint: http://localhost:8880
- API docs: http://localhost:8880/docs
- Web UI: http://localhost:8880/web

#### 5) 常见问题

- 端口冲突：把 YAML 里的 `8880:8880` 改成 `18880:8880`（外部端口可改）
- 拉取镜像失败：确认 Unraid 主机能访问 GHCR，必要时先手动 pull
- GPU 不生效：确认已安装 NVIDIA 驱动插件并启用 Docker 的 NVIDIA runtime
- 想固定版本：将 `:latest` 改为固定 tag（如 `:v0.2.4-zh`）
- 挂载目录权限错误（`Permission denied`）：见下方"权限问题"说明

English:

- Port conflict: change `8880:8880` to `18880:8880` (external port is customizable)
- Image pull failure: confirm Unraid host can access GHCR; manually pull if needed
- GPU not working: confirm NVIDIA driver plugin is installed and Docker NVIDIA runtime is enabled
- Pin version: replace `:latest` with a fixed tag (e.g. `:v0.2.4-zh`)
- Mount permission error (`Permission denied`): see the permission section below

#### 6) 挂载目录权限问题（Permission Denied）

容器内进程以非 root 用户 `appuser`（UID 1000）运行。如果宿主机挂载目录的所有者不是 UID 1000，容器将无法写入，出现类似错误：

```
PermissionError: [Errno 13] Permission denied: 'api/src/models/v1_1_zh'
```

**修复方法（在 Unraid 终端执行，仅需首次部署前操作一次）：**

```bash
# 1. 预创建挂载目录 / Create mount directories
mkdir -p /mnt/user/appdata/kokoro-fastapi-zh/models/v1_1_zh
mkdir -p /mnt/user/appdata/kokoro-fastapi-zh/voices/v1_1_zh

# 2. 将目录所有者设为 UID 1000（容器内 appuser） / Set owner to UID 1000 (container appuser)
chown -R 1000:1000 /mnt/user/appdata/kokoro-fastapi-zh

# 3. 设置读写权限 / Set read-write permissions
chmod -R 775 /mnt/user/appdata/kokoro-fastapi-zh
```

> **提示**：Unraid 默认以 root 登录终端，以上命令可直接执行，仅首次部署前需要操作一次。

English:

The container process runs as non-root user `appuser` (UID 1000). If mounted host directories are not owned by UID 1000, writes will fail with errors like:

**Fix (run once in Unraid terminal before first deployment):**

```bash
# 1. Create mount directories
mkdir -p /mnt/user/appdata/kokoro-fastapi-zh/models/v1_1_zh
mkdir -p /mnt/user/appdata/kokoro-fastapi-zh/voices/v1_1_zh

# 2. Set owner to UID 1000 (container appuser)
chown -R 1000:1000 /mnt/user/appdata/kokoro-fastapi-zh

# 3. Set read-write permissions
chmod -R 775 /mnt/user/appdata/kokoro-fastapi-zh
```

> **Tip**: Unraid terminal is root by default, so these commands can be executed directly and only once before first deployment.

## 最小环境变量 / Minimal Environment Variables

| 变量 / Variable | 示例值 / Example | 说明 / Description |
|---|---|---|
| `REPO_ID` | `hexgrad/Kokoro-82M-v1.1-zh` | 模型仓库 / Model repository |
| `DEFAULT_VOICE` | `zf_094` | 默认语音 / Default voice |
| `KOKORO_V1_FILE` | `v1_1_zh/kokoro-v1_1-zh.pth` | 模型权重相对路径 / Relative model weight path |
| `VOICES_DIR` | `/app/api/src/voices/v1_1_zh` | 容器内语音目录 / Voice directory in container |
| `DEFAULT_VOICE_CODE` | `z`（可选） | 强制语言代码（中英混读建议） / Force language code (recommended for mixed Chinese-English reading) |
| `API_LOG_LEVEL` | `DEBUG` | 日志等级 / Log level |

### 手动准备模型/语音文件时的目录约定（重要） / Directory conventions when manually preparing model/voice files (important)

当你关闭自动下载（例如 `DOWNLOAD_MODEL=false`）并手动放置文件时，请按下面结构准备，避免路径不匹配：

- 容器内模型根目录：`/app/api/src/models`
- 容器内语音根目录：`/app/api/src/voices`
- 默认模型文件应位于：`/app/api/src/models/v1_1_zh/kokoro-v1_1-zh.pth`
- 默认语音目录应位于：`/app/api/src/voices/v1_1_zh/*.pt`

若使用当前 compose 映射：

- `./models:/app/api/src/models`
- `./voices:/app/api/src/voices`

则宿主机目录应为：

- `./models/v1_1_zh/kokoro-v1_1-zh.pth`
- `./voices/v1_1_zh/*.pt`

English:

If you disable auto-download (for example `DOWNLOAD_MODEL=false`) and provide files manually, use the structure below to avoid path mismatch:

- Model root in container: `/app/api/src/models`
- Voice root in container: `/app/api/src/voices`
- Default model file should be at: `/app/api/src/models/v1_1_zh/kokoro-v1_1-zh.pth`
- Default voice directory should be at: `/app/api/src/voices/v1_1_zh/*.pt`

If using current compose mappings:

- `./models:/app/api/src/models`
- `./voices:/app/api/src/voices`

Then host paths should be:

- `./models/v1_1_zh/kokoro-v1_1-zh.pth`
- `./voices/v1_1_zh/*.pt`

## 切换到 v1.0（英文模型） / Switch to v1.0

本分支默认是 v1.1-zh。如果你要切换到 v1.0（英文模型），请使用：

- GPU v1.0 配置文件：`docker/gpu/stack.v1_0.yml`

### 1) 准备目录

在 `docker/gpu/` 下准备：

- `models/v1_0/`
- `voices/v1_0/`

### 2) 下载模型与语音（来源）

- 模型仓库（v1.0）：https://huggingface.co/hexgrad/Kokoro-82M
- 语音目录： https://huggingface.co/hexgrad/Kokoro-82M/tree/main/voices

推荐使用 Hugging Face CLI 下载（在 `docker/gpu` 目录执行）：

```bash
huggingface-cli download hexgrad/Kokoro-82M kokoro-v1_0.pth config.json --local-dir ./models/v1_0
huggingface-cli download hexgrad/Kokoro-82M --include "voices/*.pt" --local-dir ./_tmp_kokoro_v1_0
cp ./_tmp_kokoro_v1_0/voices/*.pt ./voices/v1_0/
```

> Windows PowerShell 可将最后一行替换为：
>
> `Copy-Item .\_tmp_kokoro_v1_0\voices\*.pt .\voices\v1_0\`

### 3) 启动 v1.0 配置

在 `docker/gpu/` 目录执行：

```bash
docker compose -f stack.v1_0.yml up --build
```

该配置已预设：

- `REPO_ID=hexgrad/Kokoro-82M`
- `KOKORO_V1_FILE=v1_0/kokoro-v1_0.pth`
- `VOICES_DIR=/app/api/src/voices/v1_0`

English:

This fork defaults to v1.1-zh. If you want v1.0 (English model), use:

- GPU v1.0 compose file: `docker/gpu/stack.v1_0.yml`

1) Prepare directories under `docker/gpu/`:

- `models/v1_0/`
- `voices/v1_0/`

```bash
mkdir -p ./models/v1_0
mkdir -p ./voices/v1_0
```

2) Download model and voices:

- Model repository (v1.0): https://huggingface.co/hexgrad/Kokoro-82M
- Voice directory: https://huggingface.co/hexgrad/Kokoro-82M/tree/main/voices

Recommended: use Hugging Face CLI (run in `docker/gpu`):

```bash
huggingface-cli download hexgrad/Kokoro-82M kokoro-v1_0.pth config.json --local-dir ./models/v1_0
huggingface-cli download hexgrad/Kokoro-82M --include "voices/*.pt" --local-dir ./_tmp_kokoro_v1_0
cp ./_tmp_kokoro_v1_0/voices/*.pt ./voices/v1_0/
```

> In Windows PowerShell, replace the last line with:
>
> `Copy-Item .\_tmp_kokoro_v1_0\voices\*.pt .\voices\v1_0\`

3) Start v1.0 stack:

```bash
docker compose -f stack.v1_0.yml up --build
```

This stack is preconfigured with:

- `REPO_ID=hexgrad/Kokoro-82M`
- `KOKORO_V1_FILE=v1_0/kokoro-v1_0.pth`
- `VOICES_DIR=/app/api/src/voices/v1_0`

![FastKoko: Dockerized Kokoro-82M TTS, OpenAI-compatible API](assets/banner.png)
<br>

> [!NOTE]
> Nov 18, 2026 re: the HuggingFace takeover of `hexgrad/Kokoro-82M` via [@alonhertz1](https://medium.com/@alonhertz1/one-click-from-180-million-downloads-taking-over-the-hugging-face-account-behind-an-ai-model-ac61c16305b7)
>
> <details>
> <summary><ins>Are FastKoko users affected?</ins>: Nope. It was a security demonstration only. No action is needed.</summary>
>
> - Researchers registered a lapsed `hexgrad.com` domain and used it to reset the account password.
> - They fine-tuned a copy of the weights, changing its spoken oututs. Same size and format, still passed HuggingFace scans
> - Nothing was uploaded, and the account is currently secure.
> - The vulnerability they noted: anything pulling the latest weights would have pulled it, a new hash just looks like a new version.
> </details>
> <details>
> <summary><ins>Would FastKoko users have been affected?</ins> Nope, not by this. We hardcode model hash validations. </summary>
> 
> - Our released images use a pinned commit on HuggingFace, checked against a hardcoded [sha256 hash](https://github.com/remsky/Kokoro-FastAPI/blob/3c0d616d75ad542a4ff87fa6a3026720888f809a/docker/scripts/download_model.py#L18-L21). 
> - If you run with `uv` from a fresh clone, or build the image yourself?
>   - The download step uses the same safeguards
>   - It skips if verified weights already exist on disk & logs a warning if `config.json` is changed upstream
>   - If the hash check fails; it falls back to our mirror in the [v0.1.4 release](https://github.com/remsky/Kokoro-FastAPI/releases/tag/v0.1.4).
>   - If it also fails the hash check; the server simply doesn't start.  
> - Code references: [download_model.py#L11](https://github.com/remsky/Kokoro-FastAPI/blob/3c0d616d75ad542a4ff87fa6a3026720888f809a/docker/scripts/download_model.py#L11), [#L18-L21](https://github.com/remsky/Kokoro-FastAPI/blob/3c0d616d75ad542a4ff87fa6a3026720888f809a/docker/scripts/download_model.py#L18-L21), [#L119-L120](https://github.com/remsky/Kokoro-FastAPI/blob/3c0d616d75ad542a4ff87fa6a3026720888f809a/docker/scripts/download_model.py#L119-L120), [#L170-L175](https://github.com/remsky/Kokoro-FastAPI/blob/3c0d616d75ad542a4ff87fa6a3026720888f809a/docker/scripts/download_model.py#L170-L175)
>  
> PRs or [private reports](https://github.com/remsky/Kokoro-FastAPI/security/advisories/new) are always welcome if a gap is found. 
> </details>

<a href="https://trendshift.io/repositories/13745?utm_source=repository-badge&amp;utm_medium=badge&amp;utm_campaign=badge-repository-13745"><img src="https://trendshift.io/api/badge/repositories/13745" alt="remsky%2FKokoro-FastAPI | Trendshift" width="164" height="36"/></a>

[![Changelog](https://img.shields.io/badge/changelog-white)](./CHANGELOG.md)
[![Coverage](https://codecov.io/gh/remsky/Kokoro-FastAPI/graph/badge.svg)](https://codecov.io/gh/remsky/Kokoro-FastAPI) [![CI](https://github.com/remsky/Kokoro-FastAPI/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/remsky/Kokoro-FastAPI/actions/workflows/ci.yml)

[![Kokoro](https://img.shields.io/badge/kokoro-0.9.4-BB5420)](https://github.com/hexgrad/kokoro)
[![Misaki](https://img.shields.io/badge/misaki-0.9.4-B8860B)](https://github.com/hexgrad/misaki)
[![Tested at Model Commit](https://img.shields.io/badge/model-1.0::41e5892-blue)](https://huggingface.co/hexgrad/Kokoro-82M/commit/41e5892b9d8b43e56fc560f892312a328a410973) 

[![Try on Spaces](https://img.shields.io/badge/%F0%9F%A4%97%20Try%20on-Spaces-blue)](https://huggingface.co/spaces/Remsky/FastKoko) [![Pulls](https://img.shields.io/badge/pulls%20per%20month-250K%2B-2496ED?logo=docker&logoColor=white)](https://github.com/remsky?tab=packages&repo_name=Kokoro-FastAPI)


Dockerized FastAPI wrapper for [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) text-to-speech model. Generate hours of high quality speech in minutes.

- OpenAI-compatible Speech + Realtime (TTS only) endpoints, multi-language support
  - English (US/GB), Spanish, French, Hindi, Italian, Japanese, Brazilian Portuguese, Mandarin Chinese
- ElevenLabs and Cartesia compatible websockets for voice agents (LiveKit, Pipecat)
- Custom voicepacks via [Inno Clone-Tuner](https://github.com/remsky/inno-kokoro)
- Optional integrated WebUI; read-along long-generation
- Inline multi-speaker generation, weighted voice mixing with short aliases, SSML support
- Per-word, or per-chunk timestamped caption generation
- Phoneme endpoints: generate phonemes from text, or generate audio from phonemes
- Prebuilt multiplatform images
  - CPU and NVIDIA GPU (CUDA): linux/amd64 + linux/arm64
  - AMD GPU (ROCm, experimental): linux/amd64 only
- Apple Silicon (MPS) supported when running directly via UV (no image)


### Integration & Guides 
[![Ask DeepWiki](https://img.shields.io/badge/Ask%20DeepWiki-1f6feb)](https://deepwiki.com/remsky/Kokoro-FastAPI) [![Ask CodeWiki](https://img.shields.io/badge/Ask%20CodeWiki-4285F4?logo=googlegemini&logoColor=white)](https://codewiki.google/github.com/remsky/kokoro-fastapi)

 [![Helm Chart](https://img.shields.io/badge/Helm%20Chart-black?style=flat&logo=helm&logoColor=white)](docs/deployment/kubernetes.md) [![DigitalOcean](https://img.shields.io/badge/DigitalOcean-black?style=flat&logo=digitalocean&logoColor=white)](docs/deployment/digitalocean.md) [![SillyTavern](https://img.shields.io/badge/SillyTavern-black?style=flat&color=red)](docs/integrations/sillytavern.md)
[![OpenWebUI](https://img.shields.io/badge/OpenWebUI-black?style=flat&color=white)](docs/integrations/openwebui.md)

<details>
<summary>🌐Community projects that enable Kokoro-FastAPI as a backend</summary>

- Home Assistant
  - [wyoming_openai](https://github.com/roryeckel/wyoming_openai), [openai_tts](https://github.com/sfortis/openai_tts), [Kokoro-TTS](https://github.com/beecho01/Kokoro-TTS), [Kokoro-FastAPI App](https://github.com/YaannnTech/HA-Apps/tree/main/kokoro_fastapi)
- App stores and templates
  - [Umbrel](https://github.com/getumbrel/umbrel-apps/tree/master/kokoro), [Unraid Apps](https://github.com/nwithan8/unraid_templates), [GPUStack](https://github.com/gpustack/gpustack), [jetson-containers](https://github.com/dusty-nv/jetson-containers/tree/master/packages/speech/kokoro-tts)
- Readers and audiobooks
  - [openreader](https://github.com/richardr1126/openreader), [epub_to_audiobook](https://github.com/p0n1/epub_to_audiobook), [audiobook-creator](https://github.com/prakharsr/audiobook-creator), [Zotero-OpenReader](https://github.com/xujialiu/Zotero-OpenReader)
- Assistants and agents
  - [xiaozhi-esp32-server](https://github.com/xinnan-tech/xiaozhi-esp32-server), [call-me](https://github.com/ZeframLou/call-me), [agent-cli](https://github.com/basnijholt/agent-cli), [voice-chat-ai](https://github.com/bigsk1/voice-chat-ai)
- Browser
  - [kokoro-extension](https://github.com/Fooftilly/kokoro-extension), [customtts](https://github.com/BassGaming/customtts)

</details>

- Unraid Stack 示例: `docker/unraid/stack.gpu.image.yml` / `docker/unraid/stack.cpu.image.yml`
## Get Started

<details>
<summary>Quickest Start (docker run)</summary>

Pre-built multi-arch images with models baked in. 

`:latest` is available, but please pin to a release tag for stable usage.

<sub><ins>**No GPU**</ins> (laptop, CPU-only server)</sub>
```bash
docker run -p 8880:8880 ghcr.io/hsiang-han/kokoro-fastapi-zh-cpu:latest
```

<sub><ins>**NVIDIA**</ins> (GTX 900-series through RTX 40; ships cu126)</sub>
```bash
docker run --gpus all -p 8880:8880 ghcr.io/remsky/kokoro-fastapi-gpu:latest
```

<sub><ins>**NVIDIA RTX 50-series / Blackwell**</ins> (ships cu128)</sub>
```bash
docker run --gpus all -p 8880:8880 ghcr.io/remsky/kokoro-fastapi-gpu:latest-cu128
```

<sub><ins>**NVIDIA arm64**</ins> (Jetson, GH200; same tag, ships cu129)</sub>
```bash
docker run --gpus all -p 8880:8880 ghcr.io/remsky/kokoro-fastapi-gpu:latest
```

<sub><ins>**AMD GPU**</ins> (ROCm, experimental, x86_64 only)</sub>
```bash
docker run --device=/dev/kfd --device=/dev/dri -p 8880:8880 ghcr.io/remsky/kokoro-fastapi-rocm:latest
```

<sub><ins>**Apple Silicon**</ins> (native MPS clone; the CPU image also works)</sub>
```bash
./start-gpu_mac.sh
```

`gpu:latest` is the same image as `gpu:latest-cu126`. Configuration via environment variables, see [the configuration guide](docs/configuration.md).

</details>

<details>

<summary>Quick Start (docker compose) </summary>

For detailed source-based deployment steps, see the Chinese section above:
`源码部署 / Source Deployment`.

Quick command reference:

```bash
git clone https://github.com/hsiang-han/Kokoro-FastAPI-zh.git
cd Kokoro-FastAPI-zh
cd docker/gpu   # or: cd docker/cpu
docker compose up --build
```

Apple Silicon (M1/M2/M3) users should use `docker/cpu`.

Original detailed steps (kept for compatibility):

1. Install prerequisites, and start the service using Docker Compose (Full setup including UI):
   - Install [Docker](https://www.docker.com/products/docker-desktop/)
   - Clone the repository:
    ```bash
    git clone https://github.com/remsky/Kokoro-FastAPI.git
    cd Kokoro-FastAPI

        cd docker/gpu   # For NVIDIA GPU support
        # or cd docker/cpu   # For CPU support
        # or cd docker/rocm  # For AMD GPU (ROCm, experimental, amd64 only)
        docker compose up --build

        # *Note for Apple Silicon (M1/M2/M3) users:
        # The Docker GPU image is CUDA-only and won't run on Apple Silicon. With Docker, use `docker/cpu`.
        # For native MPS (Apple GPU) acceleration, run directly via UV with `./start-gpu_mac.sh`.

        cd ../..  # back to repo root for the paths below

        # Models will auto-download, but if needed you can manually download:
        python docker/scripts/download_model.py --output api/src/models/v1_1_zh --voices-output api/src/voices/v1_1_zh
        ```

[Configuration guide](docs/configuration.md) covers image vs build, the volume mounts, and env vars.
</details>
<details>
<summary>Direct Run (via uv) </summary>

1. Install prerequisites:
   - Install [astral-uv](https://docs.astral.sh/uv/)
   - Install [espeak-ng](https://github.com/espeak-ng/espeak-ng) in your system if you want it available as a fallback for unknown words/sounds. The upstream libraries may attempt to handle this, but results have varied.
   - Clone the repository:
        ```bash
        git clone https://github.com/remsky/Kokoro-FastAPI.git
        cd Kokoro-FastAPI
        ```
        
        Run the [model download script](https://github.com/remsky/Kokoro-FastAPI/blob/master/docker/scripts/download_model.py) if you haven't already
     
        Start directly via UV (with hot-reload)
        
        Linux and macOS
        ```bash
        ./start-cpu.sh OR
        ./start-gpu.sh 
        ```

        Windows
        ```powershell
        .\start-cpu.ps1 OR
        .\start-gpu.ps1 
        ```

</details>

<details open>
<summary> Up and Running? </summary>


Run locally as an OpenAI-Compatible Speech Endpoint
    
```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8880/v1", api_key="not-needed"
)

with client.audio.speech.with_streaming_response.create(
    model="kokoro",
    voice="af_sky+af_bella", #single or multiple voicepack combo
    input="Hello world!"
  ) as response:
      response.stream_to_file("output.mp3")
```
  
- The API will be available at http://localhost:8880
- API Documentation: http://localhost:8880/docs

- Web Interface: http://localhost:8880/web

<div align="center">
  <img src="assets/webui-screenshot.png" width="51.4%" alt="Web UI Screenshot">
  <img src="assets/docs-screenshot.png" width="46.6%" alt="API Documentation">
</div>

</details>

## Features 

### Core

<details>
<summary>OpenAI-Compatible Speech Endpoint</summary>

```python
# Using OpenAI's Python library
from openai import OpenAI
client = OpenAI(base_url="http://localhost:8880/v1", api_key="not-needed")
response = client.audio.speech.create(
    model="kokoro",  
    voice="af_bella+af_sky", # see /api/src/core/openai_mappings.json to customize
    input="Hello world!",
    response_format="mp3"
)

response.stream_to_file("output.mp3")
```
Or Via Requests:
```python
import requests


response = requests.get("http://localhost:8880/v1/audio/voices")
voices = [v["id"] for v in response.json()["voices"]]

# Generate audio
response = requests.post(
    "http://localhost:8880/v1/audio/speech",
    json={
        "model": "kokoro",  
        "input": "Hello world!",
        "voice": "af_bella",
        "response_format": "mp3",  # Supported: mp3, wav, opus, flac, aac, pcm
        "speed": 1.0
    }
)

# Save audio
with open("output.mp3", "wb") as f:
    f.write(response.content)
```

Quick tests (run from another terminal):
```bash
python examples/assorted_checks/test_openai/test_openai_tts.py # Test OpenAI Compatibility
python examples/assorted_checks/test_voices/test_all_voices.py # Test all available voices
```
</details>

<details>
<summary>OpenAI-Compatible Realtime (TTS only)</summary>

For Realtime TTS clients (wyoming_openai `TTS_REALTIME_MODELS` etc). Voice names map the same as on the Speech endpoint.

```python
import asyncio
import base64
import wave

from openai import AsyncOpenAI


async def main():
    client = AsyncOpenAI(api_key="x", base_url="http://localhost:8880/v1")
    audio = bytearray()
    async with client.realtime.connect(model="kokoro") as conn:
        await conn.session.update(session={"type": "realtime", "audio": {"output": {"voice": "af_heart"}}})
        await conn.response.create(response={"conversation": "none", "input": [
            {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "Hello there."}]}
        ]})
        async for event in conn:
            if event.type == "response.output_audio.delta":
                audio += base64.b64decode(event.delta)
            elif event.type == "response.done":
                break

    with wave.open("output.wav", "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(24000)
        f.writeframes(audio)


asyncio.run(main())
```

- Text is read as written, `instructions` are ignored
- Speech endpoint fields go in `session.update` or `response.create`:
  - `voice_aliases`
  - `lang_code`
  - `volume_multiplier`
  - `normalization_options`
- Audio: PCM at 24000 Hz only
- `response.cancel` stops a response. Audio input and conversation events get an `error` back
- OpenAI SDK 2.x forces `wss://`, and requires you pass `websocket_base_url="ws://localhost:8880/v1"`
</details>

<details>
<summary>ElevenLabs / Cartesia-Compatible Websockets (Voice Agents)</summary>

ElevenLabs (`multi-stream-input`) and Cartesia (`/tts/websocket`) compatible websockets, so voice agent frameworks can use their existing plugins. Voice ids are Kokoro voice names, API keys are ignored unless `API_KEYS` is set.

```python
# LiveKit Agents
from livekit.plugins import cartesia, elevenlabs
tts = elevenlabs.TTS(base_url="http://localhost:8880/v1", api_key="x", voice_id="af_heart")
tts = cartesia.TTS(base_url="http://localhost:8880", api_key="x", voice="am_michael")

# Pipecat
from pipecat.services.cartesia.tts import CartesiaTTSService
from pipecat.services.elevenlabs.tts import ElevenLabsTTSService
tts = ElevenLabsTTSService(url="ws://localhost:8880", api_key="x", voice_id="af_heart")
tts = CartesiaTTSService(url="ws://localhost:8880/tts/websocket", api_key="x", voice_id="am_michael")
```

- Audio: PCM at 8000 to 48000 Hz, plus MP3 on the ElevenLabs route
- Word timestamps where Kokoro has them (English, espeak languages)
- Cartesia `cancel` stops generation for that context. ElevenLabs `close_context` finishes what was already sent
- Speech endpoint fields go on the message that opens a context (voice tags are not supported):
  - `voice_aliases`
  - `lang_code`
  - `volume_multiplier`
  - `normalization_options`
- `ENABLE_WEBSOCKET_TTS=false` turns these and the Realtime route off
</details>

<details>
<summary>Streaming Support</summary>

```python
# OpenAI-compatible streaming
from openai import OpenAI
client = OpenAI(
    base_url="http://localhost:8880/v1", api_key="not-needed")

# Stream to file
with client.audio.speech.with_streaming_response.create(
    model="kokoro",
    voice="af_bella",
    input="Hello world!"
) as response:
    response.stream_to_file("output.mp3")

# Stream to speakers (requires PyAudio)
import pyaudio
player = pyaudio.PyAudio().open(
    format=pyaudio.paInt16, 
    channels=1, 
    rate=24000, 
    output=True
)

with client.audio.speech.with_streaming_response.create(
    model="kokoro",
    voice="af_bella",
    response_format="pcm",
    input="Hello world!"
) as response:
    for chunk in response.iter_bytes(chunk_size=1024):
        player.write(chunk)
```

Or via requests:
```python
import requests

response = requests.post(
    "http://localhost:8880/v1/audio/speech",
    json={
        "input": "Hello world!",
        "voice": "af_bella",
        "response_format": "pcm"
    },
    stream=True
)

for chunk in response.iter_content(chunk_size=1024):
    if chunk:
        # Process streaming chunks
        pass
```

<p align="center">
  <img src="assets/gpu_first_token_timeline_openai.png" width="45%" alt="GPU First Token Timeline" style="border: 2px solid #333; padding: 10px; margin-right: 1%;">
  <img src="assets/cpu_first_token_timeline_stream_openai.png" width="45%" alt="CPU First Token Timeline" style="border: 2px solid #333; padding: 10px;">
</p>

Key Streaming Metrics:
- First token latency @ chunksize
    - ~300ms  (GPU) @ 400 
    - ~3500ms (CPU) @ 200 (older i7)
    - ~<1s    (CPU) @ 200 (M3 Pro)
- Adjustable chunking settings for real-time playback 

*Note: Artifacts in intonation can increase with smaller chunks*
</details>

<details>
<summary>Multiple Output Audio Formats</summary>

- mp3
- wav
- opus 
- flac
- aac
- pcm

<p align="center">
<img src="assets/format_comparison.png" width="80%" alt="Audio Format Comparison" style="border: 2px solid #333; padding: 10px;">
</p>

</details>

### Voices

<details>
<summary>Voice Combination</summary>

- Weighted voice combinations using ratios (e.g., "af_bella(2)+af_heart(1)" for 67%/33% mix)
- Ratios are automatically normalized to sum to 100%
- Available through any endpoint by adding weights in parentheses
- Saves generated voicepacks for future use

Combine voices and generate audio:
```python
import requests
response = requests.get("http://localhost:8880/v1/audio/voices")
voices = [v["id"] for v in response.json()["voices"]]

# Weighted voice combination (67%/33% mix)
response = requests.post(
    "http://localhost:8880/v1/audio/speech",
    json={
        "input": "Hello world!",
        "voice": "af_bella(2)+af_sky(1)",  # 2:1 ratio = 67%/33%
        "response_format": "mp3"
    }
)

# Download combined voice as .pt file
response = requests.post(
    "http://localhost:8880/v1/audio/voices/combine",
    json="af_bella(2)+af_sky(1)"  # 2:1 ratio = 67%/33%
)

# Save the .pt file
with open("combined_voice.pt", "wb") as f:
    f.write(response.content)

# Use the downloaded voice file
response = requests.post(
    "http://localhost:8880/v1/audio/speech",
    json={
        "input": "Hello world!",
        "voice": "combined_voice",  # Use the saved voice file
        "response_format": "mp3"
    }
)

```
<p align="center">
  <img src="assets/voice_analysis.png" width="80%" alt="Voice Analysis Comparison" style="border: 2px solid #333; padding: 10px;">
</p>
</details>

<details>
<summary>Voice Aliases</summary>

Weighted mixes can get long fast. `voice_aliases` maps a short name per request, for both the `voice` field and `[voice:...]` tags:
- Names match case-insensitively, but an exact match wins. Keep them lowercase to avoid surprises.
- An alias pointing at a nonexistent voice returns a 400.
- The web UI's cast exports as `{"voice_aliases": {...}}`, which can be sent as-is in API calls.


```python
from openai import OpenAI
client = OpenAI(base_url="http://localhost:8880/v1", api_key="not-needed")

client.audio.speech.create(
    model="kokoro",
    voice="narrator",
    input="[voice:narrator] Once upon a time. [voice:villain] Never!",
    extra_body={
        "allow_voice_tags": True,
        "voice_aliases": {"narrator": "af_bella(2)+af_sky", "villain": "am_michael"},
    },
)
```

</details>

<details>
<summary>Voice Tuning (reference clip) 🧪</summary>

`POST /dev/tune` takes a 3 to 30 s clip of one English speaker and returns speech in a voice tuned toward it, via [inno-kokoro](https://github.com/remsky/inno-kokoro). It is a tuner, not a cloner. Expect a similar voice, not a match. Only tune voices you have permission to use.

Off by default. `ENABLE_INNO_TUNER=true` enables the route and a Tune tab in the web player.

```python
import json
import requests

url = "http://localhost:8880/dev/tune"

# Speak text in the tuned voice
with open("ref.wav", "rb") as ref:
    response = requests.post(
        url,
        files={"audio": ref},
        data={"request": json.dumps({"input": "Hello there."})},
    )
with open("out.mp3", "wb") as f:
    f.write(response.content)

# Download the tuned voice pack
with open("ref.wav", "rb") as ref:
    response = requests.post(url, files={"audio": ref}, data={"return_voice_pack": "true"})
with open("ref.pt", "wb") as f:
    f.write(response.content)

# Save it on the server as am_ref_tuned
with open("ref.wav", "rb") as ref:
    response = requests.post(url, files={"audio": ref}, data={"save_voice": "am_ref"})
print(response.json())  # {"voice": "am_ref_tuned"}
```

- `request` is the `/v1/audio/speech` body without `voice`
- `save_voice` keeps the pack in `VOICES_DIR` as `<name>_tuned`, usable like any other voice. Off unless `ALLOW_LOCAL_VOICE_SAVING=true`. Without it, the pack is deleted after the response
- Saved names use the usual prefix (`am_`, `bf_`, `ax_`, etc.). Bundled tuned voices end in `_inno`
- Optional: `prosody_head` (default on), `fmax` pitch ceiling in Hz (default auto)
- Full reference in [docs/inno-tune.md](docs/inno-tune.md)

</details>

<details>
<summary>Multi-Speaker / Dialogue</summary>

- `[voice:...]` tags switch speakers inline, anywhere `input` is accepted
- `/v1/audio/speech` needs `allow_voice_tags: true` per request; `/dev/dialogue` allows them by default
- `ENABLE_VOICE_TAGS=false` opts out server-wide: the parameter is refused and `/dev/dialogue` 403s

```bash
curl -X POST http://localhost:8880/v1/audio/speech \
  -H "Content-Type: application/json" \
  -d '{
    "model": "kokoro",
    "voice": "af_heart",
    "input": "The narrator opens. [voice:af_bella] Did it land? [pause:0.3s] [voice:am_michael] It did.",
    "allow_voice_tags": true,
    "response_format": "mp3"
  }' --output dialogue.mp3
```

With the official OpenAI client, pass the param in `extra_body`:

```python
client.audio.speech.create(
    model="kokoro",
    voice="af_jadzia",
    input="The narrator opens. [voice:af_bella] Did it land?",
    extra_body={"allow_voice_tags": True},
)
```

`POST /dev/dialogue` takes structured turns instead of tags, with an optional `pause_between_turns` in seconds.

```python
import requests

response = requests.post(
    "http://localhost:8880/dev/dialogue",
    json={
        "turns": [
            {"voice": "af_bella", "text": "Did the multi speaker support land?"},
            {"voice": "am_michael", "text": "It did. Turns switch voices inline."},
        ],
        "pause_between_turns": 0.4,
        "response_format": "mp3",
    },
)
with open("dialogue.mp3", "wb") as f:
    f.write(response.content)
```

Notes:
- Any text before the first tag uses the request's `voice`/default. 
- Each speaker keeps its own language pipeline based on voice prefix. An explicit `lang_code` will override every speaker.
- Consecutive turns sharing a voice are merged automatically.
- Tags accept short names from **Voice Aliases** above, instead of full weighted mixes.

<div align="center">
  <img src="assets/gpu_dialogue_turn_length.png" width="45%" alt="Throughput against the single-voice baseline as speaker turns get shorter" style="border: 2px solid #333; padding: 10px; margin-right: 1%;">
  <img src="assets/gpu_dialogue_text_length.png" width="45%" alt="Throughput at two voice change rates as the generation grows" style="border: 2px solid #333; padding: 10px;">
</div>

The number of voices has little impact on generation speed. Turns shorter than about 2 sentences do slow it down, from extra chunking. The cost is flat and does not grow with text length. Regenerate with `examples/assorted_checks/test_dialogue/`.
</details>

### Text Control

<details>
<summary>Inline Control Tokens</summary>

Four tokens can be embedded in the `input` text and are parsed server-side (API, WebUI, or any client):

- **Pause**: `[pause:1.5s]` inserts that much silence. Must be exactly this form (colon, trailing `s`, case-insensitive). `[pause=1.5]` and `[PAUSE 1.0]` are not recognized and get read aloud.
- **Pronunciation**: `[Worcester](/wˈʊstər/)` speaks the IPA between the slashes instead of the word. English only; use `/dev/phonemize` to find the IPA.
- **Voice**: `[voice:am_michael]` switches speaker for everything that follows.
  - Requires `allow_voice_tags: true` per request, and `ENABLE_VOICE_TAGS` server-side (on by default). Otherwise the tag is spoken as written.
  - Accepts the same combine syntax as the `voice` parameter (`[voice:af_bella(2)+af_sky]`).
  - Short names/aliases can be defined in `voice_aliases`.
  - Unknown values return a 400.
- **Rate**: `[rate:1.5]` scales the speaking voice's pace until the next rate tag or voice change; `[rate:1.0]` reverts. Applies on top of the request `speed`, clamped to 0.25-4.0. Same gating as voice tags.
  - A voice alias can carry a natural pace: `{"grandpa": {"voice": "am_michael", "rate": 0.8}}` applies that rate whenever the alias speaks, as the `voice` parameter or in tags. Useful for voices that read fast or slow, and for named presets over one voice (`narrator_fast`, `narrator_slow`).
  - Rate belongs to the voice speaking it. A `[rate:]` tag scales the speaker's own pace instead of replacing it, so an alias set to `0.8` stays slower under `[rate:1.1]`. Each `[voice:...]` tag resets to the new voice's own rate. Use `speed` to set the pace for the whole request.

```text
The city of [Worcester](/wˈʊstər/) is easy. [pause:1s] See?
```
</details>

<details>
<summary>SSML Input 🧪</summary>

Send `ssml: true` with `allow_voice_tags: true` on `/v1/audio/speech` or `/dev/captioned_speech` to translate and speak in one call. Both flags are needed, since the translation emits `[voice:]` and `[rate:]` spans that would otherwise be read aloud; `ssml` without them is a 400.

```json
{
  "model": "kokoro",
  "input": "<speak>Hi<break time=\"750ms\"/>there</speak>",
  "voice": "af_bella",
  "allow_voice_tags": true,
  "ssml": true
}
```

`POST /dev/ssml` does the translation on its own when you want the tokens back as text rather than audio, or want to inspect them before synthesis. Send `text`, plus `voice` if your speech request uses one, then pass the result back with `allow_voice_tags: true`. Without a voice, `<voice>`/`<prosody>` are stripped and their content kept.

- `<break time="750ms"/>` becomes `[pause:0.75s]`. `strength=` instead of `time=` gives none/x-weak 0s, weak 0.25s, medium 0.5s, strong 1s, x-strong 1.5s
- `<voice name="am_michael">` becomes `[voice:am_michael]`, reverts at the closing tag
- `<prosody rate="slow">` becomes `[rate:0.75]`, and takes `80%` or `1.2` too. Scales the speaking voice's pace on top of the request `speed`, clamped 0.25-4.0, reverts. `pitch`/`volume` ignored
- `<phoneme alphabet="ipa" ph="wˈʊstər">Worcester</phoneme>` becomes `[Worcester](/wˈʊstər/)`, IPA and English only
- `<sub alias="World Wide Web">WWW</sub>` speaks the alias
- `<desc>` is dropped with its text, an audio description is not speech
- `<emphasis>`, `<say-as>`, `<p>`, `<s>`, `<lang>`, etc: markup dropped, text spoken
- Malformed SSML is a 400, non-SSML passes through unchanged
- DTDs are refused and nesting past `SSML_MAX_DEPTH` (10) is a 400; no dialect uses a DTD, real documents nest 2-5
- Prefixed names (`google:style`, `mstts:express-as`, `amazon:effect`) need their `xmlns:` on `<speak>`, vendor docs often omit it
- `GET /dev/ssml` serves these tables as data, read off the translator itself

```python
import requests

ssml = '<speak>The city of <phoneme alphabet="ipa" ph="wˈʊstər">Worcester</phoneme> is easy.<break time="1s"/>See?</speak>'
response = requests.post("http://localhost:8880/dev/ssml", json={"text": ssml})
print(response.json())  # {"text": "The city of [Worcester](/wˈʊstər/) is easy. [pause:1.0s] See?"}
```
</details>

<details>
<summary>Natural Boundary Detection</summary>

- Automatically splits and stitches at sentence boundaries 
- Reduces artifacts, and allows long-form output from a base model configured for roughly 30s at a time

The model takes up to 510 phonemized tokens per chunk, but running it that long tends to produce 'rushed' speech and other artifacts. The server adds its own chunking layer on top, sized by `TARGET_MIN_TOKENS`, `TARGET_MAX_TOKENS`, and `ABSOLUTE_MAX_TOKENS` (175, 250, 450 by default, set via environment variables).

</details>

<details>
<summary>Phoneme & Token Routes</summary>

Convert text to phonemes and/or generate audio directly from phonemes:
```python
import requests

def get_phonemes(text: str, language: str = "a"):
    """Get phonemes and tokens for input text"""
    response = requests.post(
        "http://localhost:8880/dev/phonemize",
        json={"text": text, "language": language}  # "a" for American English
    )
    response.raise_for_status()
    result = response.json()
    return result["phonemes"], result["tokens"]

def generate_audio_from_phonemes(phonemes: str, voice: str = "af_bella"):
    """Generate audio from phonemes"""
    response = requests.post(
        "http://localhost:8880/dev/generate_from_phonemes",
        json={"phonemes": phonemes, "voice": voice},
        headers={"Accept": "audio/wav"}
    )
    if response.status_code != 200:
        print(f"Error: {response.text}")
        return None
    return response.content

# Example usage
text = "Hello world!"
try:
    # Convert text to phonemes
    phonemes, tokens = get_phonemes(text)
    print(f"Phonemes: {phonemes}")  # e.g. ðɪs ɪz ˈoʊnli ɐ tˈɛst
    print(f"Tokens: {tokens}")      # Token IDs including start/end tokens

    # Generate and save audio
    if audio_bytes := generate_audio_from_phonemes(phonemes):
        with open("speech.wav", "wb") as f:
            f.write(audio_bytes)
        print(f"Generated {len(audio_bytes)} bytes of audio")
except Exception as e:
    print(f"Error: {e}")
```

See `examples/phoneme_examples/generate_phonemes.py` for a sample script.
</details>

### Captions

<details>
<summary>Timestamps (word level)</summary>

Generate audio with word-level timestamps without streaming:
```python
import requests
import base64
import json

response = requests.post(
    "http://localhost:8880/dev/captioned_speech",
    json={
        "model": "kokoro",
        "input": "Hello world!",
        "voice": "af_bella",
        "speed": 1.0,
        "response_format": "mp3",
        "stream": False,
    },
    stream=False
)

with open("output.mp3","wb") as f:

    audio_json=json.loads(response.content)
    chunk_audio=base64.b64decode(audio_json["audio"].encode("utf-8"))
    f.write(chunk_audio)
    print(audio_json["timestamps"])
```

Generate audio with word-level timestamps with streaming:
```python
import requests
import base64
import json

response = requests.post(
    "http://localhost:8880/dev/captioned_speech",
    json={
        "model": "kokoro",
        "input": "Hello world!",
        "voice": "af_bella",
        "speed": 1.0,
        "response_format": "mp3",
        "stream": True,
    },
    stream=True
)

f=open("output.mp3","wb")
for chunk in response.iter_lines(decode_unicode=True):
    if chunk:
        chunk_json=json.loads(chunk)
        chunk_audio=base64.b64decode(chunk_json["audio"].encode("utf-8"))
        f.write(chunk_audio)
        print(chunk_json["timestamps"])
```

With `"allow_voice_tags": true`, each timestamp also carries the `voice` that spoke the word, so multi-speaker captions can be labelled without re-deriving the split client side. Without it the field is absent.
</details>

<details>
<summary>Timestamps (streaming chunks)</summary>

With `stream`, `return_download_link`, and `return_timing` set, the response carries an `X-Timing-Path` header pointing at a JSON sidecar of per-chunk timings. The audio body is unchanged and nothing extra is computed; this is what drives the web UI's read along.

```python
response = requests.post(
    "http://localhost:8880/v1/audio/speech",
    json={
        "input": "Hello world! [pause:1s] Again.",
        "voice": "af_bella",
        "stream": True,
        "return_download_link": True,
        "return_timing": True,
    },
    stream=True,
)
audio = b"".join(response.iter_content(1024))

timings = requests.get(f"http://localhost:8880/v1{response.headers['x-timing-path']}").json()
# {"chunks": [{"text": "Hello world!", "start": 0.0, "end": 0.64}, ...]}
```

- Chunk-level (a sentence group, roughly 10-20s of audio), not word-level. For word-level use `/dev/captioned_speech`.
- The header arrives up front, but the file is written when generation finishes. Fetch it after the stream ends; earlier is a 404.
- `start`/`end` are seconds in the final audio, so pauses and speed are already accounted for. `[pause:Ns]` gaps appear as `{"text": ""}` entries.
- `text` is normalized (numbers etc expanded), so align by words rather than exact match.
- With `allow_voice_tags`, each spoken chunk also carries its `voice`, same as captioned timestamps. Absent otherwise.
- The sidecar sits next to the download file and shares its temp lifetime.
</details>

## Performance & Operations

<details>
<summary>Performance & Benchmarks</summary>

### Throughput

Generation through the local API, text lengths up to feature-length books (~1.5 hours output), measuring processing time and realtime factor. Run on:
- Windows 11 Home w/ WSL2
- NVIDIA 4060Ti 16gb GPU @ CUDA 12.1
- 11th Gen i7-11700 @ 2.5GHz
- 64gb RAM
- WAV native output
- H.G. Wells - The Time Machine (full text)

<p align="center">
  <img src="assets/gpu_processing_time.png" width="45%" alt="Processing Time" style="border: 2px solid #333; padding: 10px; margin-right: 1%;">
  <img src="assets/gpu_realtime_factor.png" width="45%" alt="Realtime Factor" style="border: 2px solid #333; padding: 10px;">
</p>

Key Performance Metrics:
- Realtime Speed: Ranges between 35x-100x (generation time to output audio length)
- Average Processing Rate: 137.67 tokens/second (cl100k_base)

### Model Unload / VRAM Reclaim

`POST /dev/unload` frees the model from VRAM and reloads lazily on the next request. The memory freed grows with load (the activation pool, not just weights), but levels off because chunks cap at 450 tokens. The long-form workload is ~30 paragraphs. Same setup as above.

<p align="center">
  <img src="assets/gpu_model_unload_short.png" width="45%" alt="Short workload" style="border: 2px solid #333; padding: 10px; margin-right: 1%;">
  <img src="assets/gpu_model_unload_longform.png" width="45%" alt="Long-form workload" style="border: 2px solid #333; padding: 10px;">
</p>

| Workload | Loaded | Floor | Reclaimed | Reload |
| --- | --- | --- | --- | --- |
| Short (6s audio) | 3.11 GB | 2.37 GB | 758 MiB | +4.9s |
| Long-form (7.5m) | 3.98 GB | 2.37 GB | 1,656 MiB | +5.1s |

Floor is host + CUDA context. Reproduce with `uv run --extra benchmarks assorted_checks/benchmarks/benchmark_model_unload.py` from `examples/`.

To automatically unload the model after an idle timeout, set `MODEL_AUTO_UNLOAD_TIMEOUT_SECONDS` to a positive number of seconds. The default `0` disables auto-unload.

### Transcription roundtrip (WER/CER)

End-to-end roundtrip: synthesize with Kokoro, transcribe the result back with [`faster-whisper`](https://github.com/SYSTRAN/faster-whisper), compare to the source text. Scripts and data live under `examples/assorted_checks/test_transcription/`.

**Long-form English** (full book, *A Journey to the Centre of the Earth*, Project Gutenberg, voice `af_heart`, `base.en` Whisper on CUDA float16, baseline captured on cu126 GPU build):

| Run | Input chars | Audio length | Synth speedup | Transcribe speedup | WER |
| --- | --- | --- | --- | --- | --- |
| Short (~ch.7) | 64,996 | 66m 06s | 36.4x rt | 62.4x rt | **0.047** |
| Full book | 502,766 | 507m 52s | 45.7x rt | 65.1x rt | **0.033** |

See `examples/assorted_checks/test_transcription/BASELINE.md` for the full regression bands.

**Per-language check** (single-sentence per voice, multilingual Whisper `small`. WER for Latin scripts, CER for ja/zh/hi):

| Language | Voice | Metric | Score |
| --- | --- | --- | --- |
| English | `af_heart` | WER | 0.000 |
| English (UK) | `bf_emma` | WER | 0.111 |
| Spanish | `ef_dora` | WER | 0.000 |
| French | `ff_siwis` | WER | 0.000 |
| Italian | `if_sara` | WER | 0.000 |
| Portuguese | `pf_dora` | WER | 0.000 |
| Hindi | `hf_alpha` | CER | 0.059 |
| Japanese | `jf_alpha` | CER | 0.000 |
| Chinese | `zf_xiaobei` | CER | 0.143 |

*Caveat: these are single short sentences, not a comprehensive per-language quality benchmark. They confirm each voice produces transcribable audio in its target language; deeper quality evaluation per language is open work.*

To reproduce, see `examples/assorted_checks/test_transcription/README.md`.
</details>

<details>
<summary>Configuration Variables</summary>

Every setting is an environment variable, or a line in a `.env` file at the project root. Full reference in [the configuration guide](docs/configuration.md).

</details>

<details>
<summary>API Keys</summary>

Off by default. Set `API_KEYS` to a JSON list and API routes answer `401 Unauthorized` without one of the keys.

```bash
docker run --env 'API_KEYS=["key-one","key-two"]' -p 8880:8880 ghcr.io/remsky/kokoro-fastapi-cpu:latest
```

Clients send it as their usual `api_key`, in the header they already use (`Authorization: Bearer` for OpenAI, `xi-api-key` for ElevenLabs, `X-API-Key` for Cartesia):

```python
client = OpenAI(base_url="http://localhost:8880/v1", api_key="key-one")
```

`/health`, `/v1/test` and `/docs` stay open. `/web` does too for now, but the player won't load voices or generate audio.

This is a basic shared-key check, not a full auth layer (no rate limiting, scoped keys etc). Keys are sent in plain text over HTTP, so if it's reachable over a network, put it behind a reverse proxy with HTTPS.

</details>

<details>
<summary>Debug Endpoints</summary>

System state and resource usage, for debugging exhaustion or performance issues. The `/debug/*` routes expose host and process internals, so they are off by default; set `ENABLE_DEBUG_ENDPOINTS=true` to enable.

- `/debug/threads` - Get thread information and stack traces
- `/debug/storage` - Disk usage per mounted partition
- `/debug/system` - Get system information (CPU, memory, GPU)
- `/dev/model` - Get model load state and auto-unload timing. Off by default; set `ALLOW_DEV_UNLOAD=true` to enable
- `POST /dev/unload` - Release model from VRAM; reloads lazily on next request. Off by default; set `ALLOW_DEV_UNLOAD=true` to enable. Returns 409 while speech is generating
- `POST /dev/reload` - Load the model into VRAM. Off by default; set `ALLOW_DEV_UNLOAD=true` to enable. Returns 409 while speech is generating

Stability: the `/v1/*` OpenAI-compatible routes are the stable API. `/dev/*` and `/debug/*` are operational helpers, and may change or move behind flags between minor releases.
</details>

<details>
<summary>Logging</summary>

Global API [loguru logging level](https://loguru.readthedocs.io/en/stable/api/logger.html#levels) can be set using the `API_LOG_LEVEL` environment variable. Defaults to `DEBUG`. Per run method in [the configuration guide](docs/configuration.md#logging).
</details>

## Known Issues & Troubleshooting

<details>
<summary>Missing words & Missing some timestamps</summary>

The API normalizes input text, which can incorrectly remove or change some phrases. Disable it with `"normalization_options":{"normalize": false}` in the request json, the full field list is in [Text normalization](docs/configuration.md#text-normalization):
```python
import requests

response = requests.post(
    "http://localhost:8880/v1/audio/speech",
    json={
        "input": "Hello world!",
        "voice": "af_heart",
        "response_format": "pcm",
        "normalization_options":
        {
            "normalize": False
        }
    },
    stream=True
)

for chunk in response.iter_content(chunk_size=1024):
    if chunk:
        # Process streaming chunks
        pass
```
  
</details>

<details>
<summary>Linux GPU Permissions</summary>

See [docs/troubleshooting.md#linux-gpu-permissions](docs/troubleshooting.md#linux-gpu-permissions) for container group, host group, and device permission options.

</details>

<details>
<summary>AMD GPU (ROCm) troubleshooting</summary>

See [docs/troubleshooting.md#amd-gpu-rocm](docs/troubleshooting.md#amd-gpu-rocm) for HSA overrides, MIOpen warmup, hipBLAS fallback, and native Linux host requirement.

</details>

<details>
<summary>WAV duration reported as nonsense in some readers</summary>

WAV responses use a streaming-sentinel (`0xFFFFFFFF`) for the size fields in the header. Most readers handle this fine: `soundfile`, `pydub`/ffmpeg, browsers, OS players. Python's stdlib `wave` does not, and reports a bogus duration. For exact length use `soundfile.info(path).duration` or `ffprobe`.

</details>

## Project

<details>
<summary>Versioning & Development</summary>

**Branching Strategy:**
*   **`release` branch:** Contains the latest stable build, recommended for production use. Docker images tagged with specific versions are built from this branch.
*   **`master` branch:** Active development. Experimental features, ongoing changes, and fixes not yet released. Use it for the newest code, expect less stability. No images are published from here; `:latest` is built from `release` like every other tag.

Note: This is a *development* focused project at its core.

If something breaks, roll back to an earlier release tag, or build from source and submit a PR.

Free and open source is a community effort, and there's only really so many hours in a day. If you'd like to support the work, feel free to open a PR, buy me a coffee, or report any bugs/features/etc you find during use.

Working on the code, or pointing an AI agent at it? [AGENTS.md](AGENTS.md) covers the repo layout, commands, and conventions.

  <a href="https://www.buymeacoffee.com/remsky" target="_blank">
    <img
      src="https://cdn.buymeacoffee.com/buttons/v2/default-violet.png"
      alt="Buy Me A Coffee"
      style="height: 30px !important;width: 110px !important;"
    >
  </a>


</details>

<details open>
<summary>Model</summary>

This API uses the [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) model from HuggingFace. 

Visit the model page for more details about training, architecture, and capabilities. I have no affiliation with any of their work, and produced this wrapper for ease of use and personal projects.
</details>
<details>
<summary>License</summary>
This project is licensed under the Apache License 2.0 - see below for details:

- The Kokoro model weights are licensed under Apache 2.0 (see [model page](https://huggingface.co/hexgrad/Kokoro-82M))
- The FastAPI wrapper code in this repository is licensed under Apache 2.0 to match
- The inference code adapted from StyleTTS2 is MIT licensed

The full Apache 2.0 license text can be found at: https://www.apache.org/licenses/LICENSE-2.0
</details>

<details>
<summary>Project Structure and Churn</summary>

![repoglyph](https://repoglyph.net/remsky/Kokoro-FastAPI.svg?palette=light&commits=40&detail=15&branch=master&prefix=1&border=1&skip_dirs=ui%2Cexamples%2Cscripts%2Cdev%2Cdepr_tests)

</details>


## Contributors

<a href="https://github.com/remsky/Kokoro-FastAPI/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=remsky/Kokoro-FastAPI" />
</a>

Made with [contrib.rocks](https://contrib.rocks).

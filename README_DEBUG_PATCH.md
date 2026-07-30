# 清北道远 APK 调试页面修复 + 调试触发器

## 概述

本项目对清北道远学习系统的 **主应用 + 6 个子应用** 进行了调试页面修复，并制作了一个独立的 **调试触发器 App** (`com.dykt.debugtest`)，用于远程触发各应用的调试面板。

## 背景

原版应用中存在两套调试组件（`debugModule` / `uni-debug`），但它们都是**死代码**——有逻辑实现但缺少 render 模板，且未在任何页面挂载，UI 无法进入。本修复通过补全 render 模板 + 注入广播监听，让调试面板可达，并可被外部 App 远程触发。

## 产物清单

### 1. 修复后的 APK（`work/signed/` 目录）

| 文件 | 包名 | 调试组件 | 说明 |
|---|---|---|---|
| `dykt-main-debug-patched.apk` | `com.dykt.dyxxj` | 无（仅广播监听） | 主应用，360加固，重签后可能无法启动（见下） |
| `dyxxjsub-debug-patched.apk` | `com.dykt.dyxxjsub` | debugModule | 高中精品课，render 已补全 |
| `dyxxjtk-debug-patched.apk` | `com.dykt.dyxxjtk` | debugModule | 考点专项训练，render 已补全 |
| `dyxxjtbk-debug-patched.apk` | `com.dykt.dyxxjtbk` | uni-debug | 同步课，render 已补全 |
| `xcxxj-debug-patched.apk` | `com.dykt.xcxxj` | uni-debug | 视频课，render 已补全 |
| `holidaysprint-debug-patched.apk` | `com.dykt.holidaysprint` | uni-debug | 假期冲刺，render 已补全 |
| `yukeban-debug-patched.apk` | `com.dykt.yukeban` | 无（注入独立入口） | 初升高预科，原无调试组件 |

### 2. 调试触发器 App

| 文件 | 包名 | 说明 |
|---|---|---|
| `work/debugtest/app-signed.apk` | `com.dykt.debugtest` | 列出所有目标应用，点击发送广播触发调试面板 |

源码：`work/debugtest/src/com/dykt/debugtest/MainActivity.java`

### 3. 修复脚本与工具

| 文件 | 说明 |
|---|---|
| `work/patch_subapp.py` | 子应用调试页面修复脚本（补 render + 注入广播监听） |
| `work/repack.sh` | 重打包签名脚本 |

## 使用方法

### 方式一：手动触发（5/10 连点）

修复后的应用仍保留原有的连点入口：
- **主应用**：设置页连点版本号 5 次 → "测试热更新"扫码入口
- **子应用（dyxxjsub/dyxxjtk）**：连点 10 次 → "请输入密码" → 密码正确后可选热更新/整包更新
- **子应用（dyxxjtbk/xcxxj/holidaysprint）**：连点 10 次 → 同上

调试密码算法：`YYYYMMDD@各位数字和`（如 2026-07-30 → `20260730@20`）

### 方式二：广播触发（推荐，需安装 debugtest）

1. 安装 `com.dykt.debugtest`（`work/debugtest/app-signed.apk`）
2. 安装修复后的目标应用
3. 打开"调试面板触发器"
4. 点击目标应用名 → 发送 `com.dykt.debugtest.TRIGGER_DEBUG` 广播
5. 目标应用收到广播后弹出调试面板（需目标应用在前台运行）

### 调试面板功能

**debugModule 版**（dyxxjsub/dyxxjtk）：
- 环境切换（正式/测试）
- 升级 URL 编辑
- 实时 Token 显示
- 扫码安装包（apk/wgt）
- 5 连点密码验证

**uni-debug 版**（dyxxjtbk/xcxxj/holidaysprint）：
- 4 环境切换（正式/测试/预发/自定义）
- 自定义 Host 输入
- 升级 URL 编辑
- 实时 Token 显示
- 扫码装包
- 扫码写 Token
- 24 小时免密缓存

**yukeban 版**：
- 环境切换（正式/测试）
- Token 显示
- 密码验证

## 已知限制

### 主应用（360 加固）重签问题
主应用使用 360 加固，DEX 被加密。重签名后加固壳可能因签名校验失败而拒绝启动。
- 子应用未加固，重签可正常使用。
- 主应用如需使用，建议通过 wgt 热更新方式部署（不改 APK 签名）。

### 广播触发需应用在前台
`BroadcastReceiver` 在应用进程存活时才能响应。若目标应用未启动，广播会被丢弃。
建议：先启动目标应用，再用 debugtest 触发。

### 签名一致性
所有修复后的 APK 使用调试签名（`work/debugtest/debug.keystore`）签名，与原版签名不同。
- 全新安装：可直接装修复版。
- 覆盖安装：需先卸载原版（签名不同无法覆盖）。

## 技术细节

### 修复原理

1. **补全 render 模板**：原始 debugModule/uni-debug 组件有 `setup`/`methods` 但无 `render` 函数。注入 Vue3 渲染函数，渲染调试弹窗 UI。
2. **暴露组件对象**：将组件对象赋值给 `window.__DebugComp`，供外部触发。
3. **注入广播监听**：在 `app-service.js` 末尾注入 `BroadcastReceiver`，监听 `com.dykt.debugtest.TRIGGER_DEBUG`，收到后通过 `uni.$emit` 触发调试面板。
4. **yukeban 特殊处理**：原无任何调试组件，直接注入独立的调试入口函数（原生 `plus.nativeUI.prompt` + 密码校验 + 环境切换）。

### debugtest App 工作原理

- 列出 7 个目标包名，用 `PackageManager` 检测安装状态
- 点击发送定向广播（`setPackage` 限定目标包）
- 显示当日调试密码（便于手动输入）

# Kards 卡牌爬虫 — 项目指引

## 项目结构

```
main.py                 # 入口文件，全量爬取（支持 --debug 输出详细日志）
src/
    config.py           # 配置常量(API、请求头、代理、国家/费用参数、GraphQL 查询、请求参数、延迟区间)
    utils.py            # 通用工具（sanitize_filename 文件名清洗）
    image.py            # 图片下载模块（curl_cffi + Pillow，AVIF → PNG）
    scraper.py          # 爬取主逻辑（遍历国家×费用，分页拉取并下载，断点续传）
```

## 运行方式

- `python main.py`               — 全量爬取（推荐）
- `python main.py --debug`       — 全量爬取并输出 DEBUG 详细日志
- `python -m src.scraper`        — 同上（不带 --debug）

## 断点续传

- 进度记录在 `progress.json`（已忽略，不入库）：每个「国家×费用」组合完成后写入
- 组合请求重试仍失败或图片下载失败时**不**标记完成，下次运行自动续爬该组合
- 已存在的图片文件会跳过，不会重复下载

## 代理

- 国内用户需把 `PROXIES` 改为本机代理客户端端口（详见 README，默认 `127.0.0.1:7897` 只是作者本机 Clash 端口）

## 依赖

- `curl_cffi` — GraphQL API 与图片下载（走代理 + 浏览器指纹模拟）
- `Pillow` — 图片格式转换与保存

## 爬取节奏

- 所有请求之间都必须有**随机**延迟，不要用固定间隔。固定节奏本身就是可识别的流量特征，
  随机化比数值大小更关键。
- 单次请求之间的短延迟：`REQUEST_DELAY_RANGE`
- 每个「国家×费用」组合完成后的长延迟：`STAGE_DELAY_RANGE`
- 重试退避必须带抖动，且**末次失败后不得再空等**。
- 调整节奏只改 `src/config.py` 里的区间常量，不要在模块里写死 `time.sleep(数字)`。

（以上常量均在 `src/config.py`。）

## 失败判定：先排除网络层，再怀疑限流

本项目历史上出现过的「请求失败」**没有一次**是被反爬，全部是网络层问题。判定顺序：

1. **看是不是连接阶段超时。** 形如
   `curl: (28) Connection timed out after N milliseconds`，且耗时恰好等于配置的连接超时值
   （日志里是 `20014`/`5008` 这类整齐数字），说明连接压根没建立、服务端一个字节都没发。
   **这种情形不可能是 429/403 拦截**——拦截会先建连再回响应。
2. 确认是连接层问题后，按顺序排查：
   - DNS 是否被污染：用 DoH 交叉验证，例如对比 `https://doh.pub/dns-query` 与 `https://1.1.1.1/dns-query`
     的结果。历史上本地解析曾对 `herokuapi.kards.com` 返回过 Twitter / Facebook / SoftLayer 的 IP。
   - 走的是哪个出口节点：看
     `%APPDATA%\io.github.clash-verge-rev.clash-verge-rev\logs\sidecar\sidecar_latest.log`
3. 只有**真的收到了 HTTP 响应**（429 / 403 / 503），才谈得上限流，此时才该去调延迟。

### 代理侧已知问题

- Clash 的 `dns.nameserver` 必须**全部**使用加密 DNS。明文 UDP 53（如 `8.8.8.8`）在国内会被污染；
  且 `https://dns.alidns.com/dns-query` 实测也会对部分域名返回错误 IP。
- 当前可用配置：`nameserver: [https://doh.pub/dns-query, https://1.1.1.1/dns-query]`。
- **改完 DNS 必须清空 Clash 的 DNS 缓存**，否则旧的污染结果会按 TTL 继续命中。
  实测不清缓存时要约 10 分钟才自然恢复，期间表现为「时好时坏」。

## 合规边界

- 只抓取站点公开提供的卡牌数据与图片，供本地收藏使用。
- 保持低速率，遵守站点条款。
- **不要**实现绕过访问控制的手段：验证码破解、UA / 指纹轮换、代理轮换、WAF 挑战绕过。
  项目现有的 `impersonate="chrome110"` + 浏览器请求头属于「保持与浏览器一致」，
  不是规避手段，也不需要在此基础上继续加强。
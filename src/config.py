"""Kards 卡牌爬虫 —— 配置常量"""

from curl_cffi.requests import ProxySpec

# GraphQL API 端点
API_URL = "https://herokuapi.kards.com/graphql"

# 卡牌图片基础 URL
# v53 = 澳新风暴火山环带扩展包；zh-Hans = 简中语言
IMAGE_BASE_URL = "https://www.kards.com/images/card/v53/zh-Hans/"

# ---- 代理配置 ----
PROXIES: ProxySpec = {
    "http": "http://127.0.0.1:7897",
    "https": "http://127.0.0.1:7897",
}

# ---- 请求参数 ----
# (连接超时, 读取超时)，单位秒。拆开设置：连接层故障能在 5s 内快速暴露，
# 而响应较慢时仍有 20s 的读取余量
REQUEST_TIMEOUT = (5, 20)
RETRY = 3

# ---- 请求节奏 ----
# 单次请求之间的随机延迟区间（秒）。随机化比数值大小更关键：
# 固定间隔本身就是容易被识别的流量特征
REQUEST_DELAY_RANGE = (0.5, 1.5)
# 每完成一个「国家×费用」组合后的随机长延迟区间（秒）
STAGE_DELAY_RANGE = (30, 90)

# ---- HTTP 请求头 ----
# 浏览器 User-Agent，API 请求与图片下载共用同一份，避免两处取值漂移
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36"

HEADERS = {
    "accept": "*/*",
    "accept-language": "en-GB,en;q=0.9,zh-CN;q=0.8,zh;q=0.7",
    "cache-control": "no-cache",
    "content-type": "application/json",
    "origin": "https://www.kards.com",
    "pragma": "no-cache",
    "priority": "u=1, i",
    "referer": "https://www.kards.com/",
    "sec-ch-ua": '"Not(A:Brand";v="8", "Chromium";v="144", "Google Chrome";v="144"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-site",
    "user-agent": USER_AGENT,
}

# ---- 爬取参数 ----
# 按费用 (kredit) 筛选
KOSTS = [0, 1, 2, 3, 4, 5, 6, 7]

# 国家 ID 列表（11 = 中立）
# 中立不是 0：nationIds 传 0 服务端返回空集，传 11 才返回 faction 为 Neutral 的卡牌
NATION_IDS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]

# 国家 ID → 中文名称
NATION_NAMES = {1: "苏联", 2: "美国", 3: "日本", 4: "德国", 5: "英国", 6: "法国", 7: "意大利", 8: "波兰", 9: "芬兰", 10: "澳新军团", 11: "中立"}

# ---- GraphQL 查询语句 ----
CARDS_QUERY = """\
query getCards($language: String, $offset: Int, $nationIds: [Int], \
$kredits: [Int], $q: String, $type: [String], $rarity: [String], \
$set: [String], $showSpawnables: Boolean, $showExiles: Boolean, $showReserved: Boolean) {
  cards(
    language: $language
    first: 20
    offset: $offset
    nationIds: $nationIds
    kredits: $kredits
    q: $q
    type: $type
    set: $set
    rarity: $rarity
    showSpawnables: $showSpawnables
    showExiles: $showExiles
    showReserved: $showReserved
  ) {
    pageInfo {
      count
      hasNextPage
      __typename
    }
    edges {
      node {
        id
        cardId
        importId
        json
        reserved
        imageUrl: image(language: $language)
        thumbUrl: image(type: thumb, language: $language)
        __typename
      }
      __typename
    }
    __typename
  }
}"""

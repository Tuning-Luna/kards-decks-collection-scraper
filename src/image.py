"""卡牌图片下载模块"""

import logging
import os
import random
import time
from io import BytesIO

from curl_cffi import requests
from PIL import Image

from src.config import (
    IMAGE_BASE_URL,
    PROXIES,
    REQUEST_DELAY_RANGE,
    REQUEST_TIMEOUT,
    RETRY,
    USER_AGENT,
)

logger = logging.getLogger(__name__)


def save_card_image(card_name, custom_filename=None, dest_dir="imgs", retry=RETRY):
    """
    下载并保存单张卡牌图片

    Args:
        card_name: 图片文件名 (如 "12th_guards_mechanised.avif")
        custom_filename: 自定义保存文件名 (不含扩展名)
        dest_dir: 目标目录
        retry: 重试次数
    Returns:
        bool: 是否成功
    """
    img_url = IMAGE_BASE_URL + card_name

    # 与 API 请求共用同一份 User-Agent，避免两处取值漂移
    headers = {
        "User-Agent": USER_AGENT,
        "Referer": "https://www.kards.com/",
    }

    if custom_filename:
        save_name = custom_filename + ".png"
    else:
        base_name, _ = os.path.splitext(card_name)
        save_name = base_name + ".png"

    os.makedirs(dest_dir, exist_ok=True)
    path = os.path.join(dest_dir, save_name)

    for attempt in range(1, retry + 1):
        try:
            # 请求之间随机等待，避免固定间隔形成规律流量
            time.sleep(random.uniform(*REQUEST_DELAY_RANGE))

            response = requests.get(
                img_url,
                headers=headers,
                impersonate="chrome110",
                proxies=PROXIES,
                timeout=REQUEST_TIMEOUT,
                verify=True,
            )
            response.raise_for_status()

            # 源图是 AVIF，统一转成 RGBA 后存 PNG
            Image.open(BytesIO(response.content)).convert("RGBA").save(path, "PNG")

            logger.info("已保存 %s", path)
            return True
        except Exception as e:
            logger.warning("图片下载失败（第 %d/%d 次）%s: %s", attempt, retry, img_url, e)
            if attempt < retry:
                # 指数退避 + 抖动，与 API 请求保持一致；末次失败后不再空等
                time.sleep(random.uniform(1, 2**attempt))

    logger.error("最终失败: %s", card_name)
    return False

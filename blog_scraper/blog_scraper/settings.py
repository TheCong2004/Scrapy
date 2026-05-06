# Scrapy settings for blog_scraper project
#
# For simplicity, this file contains only settings considered important or
# commonly used. You can find more settings consulting the documentation:
#
#     https://docs.scrapy.org/en/latest/topics/settings.html
#     https://docs.scrapy.org/en/latest/topics/downloader-middleware.html
#     https://docs.scrapy.org/en/latest/topics/spider-middleware.html

BOT_NAME = "blog_scraper"

SPIDER_MODULES = ["blog_scraper.spiders"]
NEWSPIDER_MODULE = "blog_scraper.spiders"

ADDONS = {}

# Crawl responsibly by identifying yourself (and your website) on the user-agent
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"

# Obey robots.txt rules
ROBOTSTXT_OBEY = False

# Concurrency and throttling settings - CÓ THỂ TĂNG ĐỂ CHẠY NHANH HƠN
CONCURRENT_REQUESTS = 16
CONCURRENT_REQUESTS_PER_DOMAIN = 4  # Tăng từ 1 lên 4 để chạy nhanh
DOWNLOAD_DELAY = 0.5  # Giảm từ 1 xuống 0.5

# Disable cookies (enabled by default)
COOKIES_ENABLED = False

# Enable or disable extensions
#EXTENSIONS = {
#    "scrapy.extensions.telnet.TelnetConsole": None,
#}

# Configure item pipelines - LƯU TEXT + URL HÌNH ẢNH (không download file)
ITEM_PIPELINES = {
    'blog_scraper.pipelines.DuplicatesPipeline': 100,  # Loại bỏ duplicate
    'blog_scraper.pipelines.BlogScraperPipeline': 300,  # Lưu JSON
    # 'blog_scraper.pipelines.BlogImagesPipeline': 1,   # DISABLED - Chỉ lưu URL, không download
}

# Enable and configure the AutoThrottle extension
AUTOTHROTTLE_ENABLED = False  # Tắt để tránh delay tự động

# Enable and configure HTTP caching (disabled by default)
HTTPCACHE_ENABLED = False

# Set settings whose default value is deprecated to a future-proof value
FEED_EXPORT_ENCODING = "utf-8"

# Logging
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s [%(name)s] %(levelname)s: %(message)s'

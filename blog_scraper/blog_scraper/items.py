import scrapy

class BlogScraperItem(scrapy.Item):
    title = scrapy.Field()
    content = scrapy.Field()
    date = scrapy.Field()
    author = scrapy.Field()
    url = scrapy.Field()
    slug = scrapy.Field()
    description = scrapy.Field()
    images = scrapy.Field()  # Lưu danh sách hình ảnh
    image_urls = scrapy.Field()  # URL của hình ảnh
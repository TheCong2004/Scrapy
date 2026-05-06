# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
import json
import os
from pathlib import Path
import requests
from scrapy.exceptions import DropItem
from scrapy.pipelines.images import ImagesPipeline
from scrapy import Request
import logging


class BlogScraperPipeline:
    def __init__(self):
        self.file = None
        self.items_count = 0
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def open_spider(self, spider):
        """Mở file output khi spider khởi động"""
        output_file = 'blog_scraper/output_data.json'
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        self.file = open(output_file, 'w', encoding='utf-8')
        self.file.write('[')  # Bắt đầu JSON array
        self.items_count = 0
        self.logger.info(f"Opening output file: {output_file}")
    
    def close_spider(self, spider):
        """Đóng file output khi spider kết thúc"""
        self.file.write(']')  # Kết thúc JSON array
        self.file.close()
        self.logger.info(f"Scraped {self.items_count} items successfully")
    
    def process_item(self, item, spider):
        """Xử lý mỗi item - Lưu text + URL hình ảnh"""
        # Chuyển item thành dict
        item_dict = dict(item)
        
        # GIỮ image_urls (URLs hình ảnh), XÓA images (downloaded files)
        if 'images' in item_dict:
            del item_dict['images']  # Không cần vì không download
        
        # Viết JSON
        if self.items_count > 0:
            self.file.write(',')  # Phẩy giữa các item
        
        json.dump(item_dict, self.file, ensure_ascii=False, indent=2)
        self.items_count += 1
        
        # Ghi log
        if self.items_count % 100 == 0:
            spider.logger.info(f"Processed {self.items_count} items")
        
        return item


class BlogImagesPipeline(ImagesPipeline):
    """Pipeline để download và lưu hình ảnh"""
    
    def __init__(self, *args, **kwargs):
        super(BlogImagesPipeline, self).__init__(*args, **kwargs)
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def get_media_requests(self, item, info):
        """Tạo requests để download hình ảnh"""
        if 'image_urls' in item:
            for image_url in item['image_urls']:
                yield Request(
                    image_url,
                    meta={'dont_obey_robotstxt': True},
                    errback=self.image_error
                )
    
    def item_completed(self, results, item, info):
        """Khi việc download hình ảnh hoàn thành"""
        image_paths = [x['path'] for ok, x in results if ok]
        if not image_paths:
            raise DropItem(f"Failed to download images for {item['url']}")
        
        # Lưu danh sách đường dẫn hình ảnh
        item['images'] = image_paths
        return item
    
    def image_error(self, failure):
        """Xử lý lỗi khi download hình ảnh"""
        self.logger.warning(f"Error downloading image: {failure.value}")


class DuplicatesPipeline:
    """Pipeline để loại bỏ duplicate items"""
    
    def __init__(self):
        self.ids_seen = set()
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        if adapter['url'] in self.ids_seen:
            raise DropItem(f"Duplicate item found: {adapter['url']}")
        else:
            self.ids_seen.add(adapter['url'])
            return item


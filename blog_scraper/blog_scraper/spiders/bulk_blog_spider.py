import scrapy
import json
import csv
import os
from blog_scraper.items import BlogScraperItem
from urllib.parse import urlparse

class BulkBlogSpider(scrapy.Spider):
    """
    Spider để scrape 6k URLs từ file JSON/CSV
    Lấy toàn bộ nội dung bài viết, hình ảnh và metadata
    """
    name = 'bulk_blog_spider'
    # allowed_domains = ["mona.media"]  # Tắt để không filter URLs
    
    custom_settings = {
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'ROBOTSTXT_OBEY': False,
        'DOWNLOAD_DELAY': 0.5,  # Giảm delay để chạy nhanh hơn
        'CONCURRENT_REQUESTS_PER_DOMAIN': 4,  # Tăng concurrent requests
        'HTTPERROR_ALLOWED_CODES': [404, 403],
        'IMAGES_STORE': 'images',  # Thư mục lưu hình ảnh
        'IMAGES_URLS_FIELD': 'image_urls',
    }
    
    def __init__(self, urls_file=None, *args, **kwargs):
        super(BulkBlogSpider, self).__init__(*args, **kwargs)
        self.urls_file = urls_file  # Nhận parameter từ command line
        self.urls_to_scrape = []
        self.load_urls_from_file()
    
    def load_urls_from_file(self):
        """
        Tải danh sách URLs từ file JSON hoặc CSV
        """
        # Nếu được truyền urls_file parameter
        if self.urls_file:
            csv_paths = [self.urls_file, f'blog_scraper/{self.urls_file}', f'd:\\Scrapy\\blog_scraper\\{self.urls_file}']
        else:
            # Thử tìm file mona_links.json trong các vị trí khác nhau
            possible_paths = [
                'blog_scraper/mona_links.json',
                'd:\\Scrapy\\blog_scraper\\blog_scraper\\mona_links.json',
                'mona_links.json',
            ]
            
            # Thử JSON file trước
            for json_path in possible_paths:
                if os.path.exists(json_path):
                    try:
                        with open(json_path, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            # Nếu là danh sách dict
                            if isinstance(data, list):
                                self.urls_to_scrape = [item.get('url') for item in data if item.get('url')]
                            # Nếu là dict với key là URL
                            elif isinstance(data, dict):
                                self.urls_to_scrape = list(data.keys())
                        self.logger.info(f"Loaded {len(self.urls_to_scrape)} URLs from {json_path}")
                        return
                    except Exception as e:
                        self.logger.warning(f"Failed to load {json_path}: {e}")
            
            # Nếu không có JSON, thử CSV file
            csv_paths = ['blog_scraper/urls.csv', 'urls.csv', 'd:\\Scrapy\\blog_scraper\\urls.csv']
        
        # Load từ CSV
        for csv_path in csv_paths:
            if os.path.exists(csv_path):
                try:
                    with open(csv_path, 'r', encoding='utf-8') as f:
                        lines = f.readlines()
                        urls = []
                        for line in lines:
                            line = line.strip()
                            if not line:
                                continue
                            # Nếu là CSV nhiều cột, lấy cột đầu tiên (URL)
                            if line.startswith('"') and ',' in line:
                                url = line.split(',')[0].strip('"')
                                urls.append(url)
                            else:
                                urls.append(line)
                        self.urls_to_scrape = urls
                    self.logger.info(f"Loaded {len(self.urls_to_scrape)} URLs from {csv_path}")
                    return
                except Exception as e:
                    self.logger.warning(f"Failed to load {csv_path}: {e}")
        
        self.logger.warning("No URL file found, using start_urls")
    
    def start_requests(self):
        """
        Tạo requests cho tất cả URLs được load
        """
        urls = self.urls_to_scrape if self.urls_to_scrape else self.start_urls
        self.logger.info(f"Starting to scrape {len(urls)} URLs")
        
        for url in urls:
            if url and url.strip():
                url = url.strip()
                # Đảm bảo URL có protocol
                if not url.startswith('http'):
                    url = 'https://' + url
                yield scrapy.Request(
                    url=url,
                    callback=self.parse_post,
                    errback=self.errback_httpbin
                )
    
    def errback_httpbin(self, failure):
        """
        Xử lý lỗi request
        """
        self.logger.error(f'Failed request: {failure.request.url} - {failure.value}')
    
    def parse_post(self, response):
        """
        Parse từng bài viết và lấy toàn bộ nội dung + hình ảnh
        """
        self.logger.info(f"Parsing: {response.url}")
        
        if response.status != 200:
            self.logger.warning(f"Non-200 status for {response.url}: {response.status}")
            return
        
        item = BlogScraperItem()
        
        # ===== LẤY TIÊU ĐỀ =====
        title_selectors = [
            '//h1/text()',
            '//title/text()',
            '//h1[@class="entry-title"]/text()',
            '//h2[@class="entry-title"]/text()',
            '//h1[@class="post-title"]/text()',
        ]
        
        item['title'] = 'No title'
        for selector in title_selectors:
            title = response.xpath(selector).get()
            if title:
                item['title'] = title.strip()
                break
        
        # ===== LẤY NỘI DUNG ĐẦY ĐỦ =====
        # Lấy toàn bộ nội dung từ các container chính, chỉ lấy text từ các thẻ nội dung, loại bỏ script/style
        content_containers = response.xpath(
            '//div[@class="mona-content"] | //div[@class="blogContent"] | '
            '//div[@class="entry-content"] | //article | //main | '
            '//div[@class="post-content"] | //div[@class="content"]'
        )

        allowed_tags = ['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'b', 'i', 'strong', 'em', 'blockquote', 'ul', 'ol']
        if content_containers:
            # Lấy text từ các thẻ nội dung hợp lệ trong container đầu tiên
            content_text = ' '.join(
                sum([content_containers[0].xpath(f'.//{tag}//text()').getall() for tag in allowed_tags], [])
            )
        else:
            # Fallback: lấy tất cả p tags
            content_text = ' '.join(
                response.xpath('//p/text()').getall()
            )

        # Làm sạch content
        content_lines = [
            line.strip()
            for line in content_text.split()
            if line.strip() and len(line.strip()) > 5
        ]
        item['content'] = ' '.join(content_lines)
        
        # ===== LẤY HÌNH ẢNH =====
        # Lấy URL của tất cả hình ảnh trong bài viết
        image_urls = response.xpath(
            '//img/@src | //img/@data-src | //figure//img/@src'
        ).getall()
        
        # Làm sạch URLs hình ảnh
        image_urls = [
            response.urljoin(img_url) 
            for img_url in image_urls 
            if img_url and not any(skip in img_url.lower() for skip in ['logo', 'icon', 'avatar'])
        ]
        
        item['image_urls'] = image_urls[:10]  # Giới hạn 10 hình ảnh
        
        # Lấy danh sách hình ảnh (tên file hoặc URL)
        item['images'] = image_urls[:10]
        
        self.logger.info(f"Found {len(image_urls)} images in {response.url}")
        
        # ===== LẤY METADATA =====
        # Author
        author_selectors = [
            '//span[@class="author"]/text()',
            '//div[@class="author"]/text()',
            '//span[@rel="author"]/text()',
            '//div[@class="by-author"]/text()',
        ]
        item['author'] = 'Unknown'
        for selector in author_selectors:
            author = response.xpath(selector).get()
            if author:
                item['author'] = author.strip()
                break
        
        # Date
        date_selectors = [
            '//time/@datetime',
            '//time/text()',
            '//span[@class="date"]/text()',
            '//div[@class="post-date"]/text()',
        ]
        item['date'] = ''
        for selector in date_selectors:
            date = response.xpath(selector).get()
            if date:
                item['date'] = date.strip()
                break
        
        # Description (meta description hoặc excerpt)
        description = response.xpath(
            '//meta[@name="description"]/@content'
        ).get()
        item['description'] = description or ''
        
        # URL và slug
        item['url'] = response.url
        parsed_url = urlparse(response.url)
        path_parts = parsed_url.path.strip('/').split('/')
        item['slug'] = path_parts[-1] if path_parts and path_parts[-1] else 'no-slug'
        
        # ===== CHỈ YIELD NẾU CÓ NỘI DUNG THỰC =====
        if len(item['content']) > 50:  # Ít nhất 50 ký tự
            self.logger.info(
                f"✓ Scraped: {item['title'][:40]}... "
                f"| Content: {len(item['content'])} chars "
                f"| Images: {len(image_urls)}"
            )
            yield item
        else:
            self.logger.warning(f"✗ Skipped {response.url} - insufficient content")

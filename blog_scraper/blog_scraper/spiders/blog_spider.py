import scrapy
from blog_scraper.items import BlogScraperItem
from urllib.parse import urlparse, urljoin

class MonaBlogSpider(scrapy.Spider):
    name = 'mona_blog_spider'
    allowed_domains = ["mona.media"]
    start_urls = ["https://mona.media/kien-thuc-website/cac-cau-hoi-thuong-gap-ve-website/"]
    
    custom_settings = {
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'ROBOTSTXT_OBEY': False,
        'DOWNLOAD_DELAY': 2,
        'HTTPERROR_ALLOWED_CODES': [404, 403, 500],
    }

    def parse(self, response):
        self.logger.info(f"Parsing homepage: {response.url}")
        self.logger.info(f"Response status: {response.status}")
        
        # Tìm các link bài viết
        article_links = response.css('a[href*="/"]::attr(href)').getall()
        
        # Lọc các link có thể là bài viết
        blog_links = []
        for link in article_links:
            if link and not any(skip in link.lower() for skip in ['#', 'javascript:', 'mailto:', 'tel:', '.pdf', '.jpg', '.png']):
                # Tạo absolute URL
                full_url = urljoin(response.url, link)
                if 'mona.media' in full_url and full_url != response.url:
                    blog_links.append(full_url)
        
        # Loại bỏ duplicate
        blog_links = list(set(blog_links))[:10]  # Chỉ lấy 10 link đầu để test
        
        self.logger.info(f"Found {len(blog_links)} potential blog links")
        for link in blog_links[:5]:  # In 5 link đầu
            self.logger.info(f"Blog link: {link}")
        
        # Parse từng bài viết
        for url in blog_links:
            yield scrapy.Request(url=url, callback=self.parse_post)

    def parse_post(self, response):
        self.logger.info(f"=== PARSING POST: {response.url} ===")
        self.logger.info(f"Response status: {response.status}")
        
        if response.status != 200:
            self.logger.warning(f"Skipping {response.url} - Status: {response.status}")
            return
        
        item = BlogScraperItem()
        
        # Lấy tiêu đề
        title_selectors = [
            'h1::text',
            'title::text',
            'h1.entry-title::text',
            'h2.entry-title::text'
        ]
        
        item['title'] = 'No title'
        for selector in title_selectors:
            title = response.css(selector).get()
            if title:
                item['title'] = title.strip()
                break
        
        # Lấy nội dung - thử nhiều selector
        content_selectors = [
            'div.mona-content p::text',
            'div.blogContent p::text',
            'div.entry-content p::text',
            'article p::text',
            'main p::text',
            'div.post-content p::text',
            'div.content p::text',
        ]
        
        content = []
        for selector in content_selectors:
            texts = response.css(selector).getall()
            if texts and len(texts) > 2:  # Có ít nhất 3 đoạn văn
                content = texts
                self.logger.info(f"Found content with selector: {selector}")
                break
        
        if not content:
            # Fallback: lấy tất cả p tags
            content = response.css('p::text').getall()
        
        # Làm sạch content
        clean_content = []
        for text in content[:20]:  # Chỉ lấy 20 đoạn đầu
            text = text.strip()
            if text and len(text) > 10:
                clean_content.append(text)
        
        item['content'] = ' '.join(clean_content)
        
        # Lấy author
        item['author'] = response.css('span.author::text, div.author::text').get() or 'Unknown'
        
        # Lấy date
        item['date'] = response.css('time::attr(datetime), span.date::text').get() or ''
        
        # URL và slug
        item['url'] = response.url
        parsed_url = urlparse(response.url)
        path_parts = parsed_url.path.strip('/').split('/')
        item['slug'] = path_parts[-1] if path_parts else 'no-slug'
        
        # Chỉ yield nếu có nội dung thực sự
        if len(item['content']) > 100:  # Có ít nhất 100 ký tự
            self.logger.info(f"Successfully scraped: {item['title'][:50]}...")
            yield item
        else:
            self.logger.warning(f"Skipped {response.url} - insufficient content")
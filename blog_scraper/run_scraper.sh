#!/bin/bash
# Script để chạy scraper với 6k URLs

# Bước 1: Trích xuất URLs từ mona_links.json
echo "Bước 1: Trích xuất URLs từ file mona_links.json..."
python extract_urls.py

# Bước 2: Chạy spider bulk_blog_spider
echo ""
echo "Bước 2: Chạy spider để scrape dữ liệu..."
echo "Lưu ý: Cái này sẽ lấy tất cả URLs từ mona_links.json + hình ảnh"
echo ""

# Chạy spider
scrapy crawl bulk_blog_spider -o output_results.json

echo ""
echo "Done! Dữ liệu đã được lưu vào:"
echo "  - blog_scraper/output_data.json (JSON format)"
echo "  - output_results.json (JSON format)"
echo "  - images/ (thư mục chứa hình ảnh)"

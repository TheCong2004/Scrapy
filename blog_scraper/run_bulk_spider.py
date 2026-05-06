#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script để chạy Bulk Blog Spider
Scrape 6000+ URLs từ Mona Media + hình ảnh
"""

import os
import sys
import json
import subprocess
import argparse
from pathlib import Path
from extract_urls import extract_urls_from_mona_links, create_urls_csv, create_urls_json

def print_header(text):
    """In header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)

def print_step(num, text):
    """In bước thực hiện"""
    print(f"\n[Bước {num}] {text}")
    print("-" * 60)

def check_requirements():
    """Kiểm tra các yêu cầu"""
    print_step(1, "Kiểm tra yêu cầu")
    
    requirements = []
    
    # Kiểm tra Scrapy
    try:
        import scrapy
        print(f"✓ Scrapy {scrapy.__version__} đã cài đặt")
    except ImportError:
        print("✗ Scrapy chưa cài đặt!")
        requirements.append("scrapy")
    
    # Kiểm tra Pillow (cho image processing)
    try:
        from PIL import Image
        print("✓ Pillow (PIL) đã cài đặt")
    except ImportError:
        print("⚠ Pillow chưa cài đặt (cần cho xử lý hình ảnh)")
        requirements.append("Pillow")
    
    # Kiểm tra requests
    try:
        import requests
        print("✓ Requests đã cài đặt")
    except ImportError:
        print("⚠ Requests chưa cài đặt")
        requirements.append("requests")
    
    if requirements:
        print(f"\nCần cài đặt: {', '.join(requirements)}")
        print(f"Chạy: pip install {' '.join(requirements)}")
        return False
    
    return True

def prepare_urls():
    """Chuẩn bị URLs"""
    print_step(2, "Chuẩn bị danh sách URLs")
    
    urls = extract_urls_from_mona_links()
    
    if not urls:
        print("✗ Không tìm được URLs từ mona_links.json")
        return None
    
    print(f"✓ Tìm được {len(urls)} URLs")
    
    # Tạo file CSV
    create_urls_csv(urls)
    
    # Tạo file JSON
    create_urls_json(urls)
    
    print(f"✓ Đã tạo:")
    print(f"  - urls.csv ({len(urls)} URLs)")
    print(f"  - urls_list.json ({len(urls)} URLs)")
    
    return urls

def run_spider(args):
    """Chạy spider"""
    print_step(3, "Chạy Bulk Blog Spider")
    
    # Tạo lệnh Scrapy
    cmd = ['scrapy', 'crawl', 'bulk_blog_spider']
    
    # Thêm output format
    if args.output_format:
        output_file = f'output_results.{args.output_format}'
        cmd.extend(['-o', output_file])
        print(f"Output: {output_file}")
    
    # Thêm log level
    if args.debug:
        cmd.extend(['-L', 'DEBUG'])
        print("Log level: DEBUG")
    else:
        cmd.extend(['-L', 'INFO'])
    
    # Thêm timeout
    if args.timeout:
        # Note: Scrapy không hỗ trợ timeout trực tiếp từ CLI
        # Nhưng ta có thể set trong code
        pass
    
    print(f"\nChạy lệnh: {' '.join(cmd)}")
    print("\nDang chạy... (Bạn có thể tắt bằng Ctrl+C)")
    print("-" * 60)
    
    try:
        result = subprocess.run(cmd, check=False)
        return result.returncode == 0
    except KeyboardInterrupt:
        print("\n\nSpider bị dừng bởi người dùng")
        return False
    except Exception as e:
        print(f"\nLỗi khi chạy spider: {e}")
        return False

def show_results():
    """Hiển thị kết quả"""
    print_step(4, "Kiểm tra kết quả")
    
    results = []
    
    # Kiểm tra output_data.json
    if Path('blog_scraper/output_data.json').exists():
        with open('blog_scraper/output_data.json', 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
                print(f"✓ blog_scraper/output_data.json ({len(data)} items)")
                results.append(('output_data.json', len(data)))
            except:
                print("✗ blog_scraper/output_data.json có vấn đề")
    
    # Kiểm tra output_results.json
    if Path('output_results.json').exists():
        with open('output_results.json', 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
                count = len(data) if isinstance(data, list) else 1
                print(f"✓ output_results.json ({count} items)")
                results.append(('output_results.json', count))
            except:
                print("✗ output_results.json có vấn đề")
    
    # Kiểm tra output_results.csv
    if Path('output_results.csv').exists():
        import csv
        with open('output_results.csv', 'r', encoding='utf-8') as f:
            count = sum(1 for row in csv.reader(f)) - 1  # Trừ header
            print(f"✓ output_results.csv ({count} items)")
            results.append(('output_results.csv', count))
    
    # Kiểm tra folder hình ảnh
    images_dir = Path('images/full')
    if images_dir.exists():
        image_count = len(list(images_dir.glob('*.*')))
        print(f"✓ images/full ({image_count} hình ảnh)")
        results.append(('images', image_count))
    
    return results

def main():
    """Hàm chính"""
    parser = argparse.ArgumentParser(
        description='Chạy Bulk Blog Spider để scrape 6000+ URLs từ Mona Media',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ví dụ:
  python run_bulk_spider.py                    # Chạy với cấu hình mặc định
  python run_bulk_spider.py --debug             # Chạy với log chi tiết
  python run_bulk_spider.py -o csv              # Export ra CSV
  python run_bulk_spider.py --skip-check        # Bỏ qua kiểm tra yêu cầu
        """
    )
    
    parser.add_argument(
        '-o', '--output-format',
        choices=['json', 'csv', 'xml'],
        default='json',
        help='Format output file (default: json)'
    )
    
    parser.add_argument(
        '--debug',
        action='store_true',
        help='Chạy ở chế độ debug (xem log chi tiết)'
    )
    
    parser.add_argument(
        '--skip-check',
        action='store_true',
        help='Bỏ qua kiểm tra yêu cầu'
    )
    
    parser.add_argument(
        '--timeout',
        type=int,
        help='Timeout cho mỗi request (giây)'
    )
    
    parser.add_argument(
        '--prepare-only',
        action='store_true',
        help='Chỉ chuẩn bị URLs, không chạy spider'
    )
    
    args = parser.parse_args()
    
    # Header
    print_header("BULK BLOG SPIDER - SCRAPE 6000+ URLs từ MONA MEDIA")
    print(f"Thư mục làm việc: {os.getcwd()}")
    
    # Kiểm tra yêu cầu (nếu không skip)
    if not args.skip_check:
        if not check_requirements():
            print("\n✗ Không thể tiếp tục vì yêu cầu không đủ")
            return 1
    
    # Chuẩn bị URLs
    urls = prepare_urls()
    if urls is None:
        return 1
    
    # Nếu chỉ chuẩn bị URLs
    if args.prepare_only:
        print("\n✓ URLs đã được chuẩn bị xong")
        print("Chạy 'scrapy crawl bulk_blog_spider' để bắt đầu scraping")
        return 0
    
    # Chạy spider
    success = run_spider(args)
    
    if success or not success:  # Dù thành công hay lỗi, cũng show results
        # Hiển thị kết quả
        results = show_results()
        
        if results:
            print(f"\n✓ Scraping hoàn tất!")
            print(f"\nTổng kết:")
            for name, count in results:
                print(f"  - {name}: {count} items")
        else:
            print("\n⚠ Không tìm được kết quả nào")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())

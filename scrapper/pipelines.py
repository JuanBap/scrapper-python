# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html

import json
import csv
import os
from datetime import datetime
from itemadapter import ItemAdapter
from scrapy.exceptions import DropItem
import logging


class ScrapperPipeline:
    """
    Base pipeline for processing scraped items.
    """
    
    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        
        # Add timestamp if not present
        if not adapter.get('scraped_at'):
            adapter['scraped_at'] = datetime.now().isoformat()
        
        return item


class ValidationPipeline:
    """
    Pipeline to validate required fields in items.
    """
    
    def __init__(self):
        self.required_fields = ['title', 'url']  # Default required fields
    
    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        
        # Check for required fields
        for field in self.required_fields:
            if not adapter.get(field):
                raise DropItem(f"Missing required field: {field} in {item}")
        
        # Clean up empty strings
        for field_name, field_value in adapter.items():
            if isinstance(field_value, str):
                adapter[field_name] = field_value.strip()
                if not adapter[field_name]:
                    adapter[field_name] = None
        
        return item


class DuplicatesPipeline:
    """
    Pipeline to filter out duplicate items based on URL.
    """
    
    def __init__(self):
        self.urls_seen = set()
    
    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        url = adapter.get('url')
        
        if url in self.urls_seen:
            raise DropItem(f"Duplicate item found: {url}")
        else:
            self.urls_seen.add(url)
            return item


class JsonWriterPipeline:
    """
    Pipeline to save items as JSON files.
    """
    
    def __init__(self):
        self.files = {}
    
    def open_spider(self, spider):
        # Create output directory if it doesn't exist
        os.makedirs('output', exist_ok=True)
        
        # Create JSON file for this spider
        filename = f'output/{spider.name}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        self.files[spider] = open(filename, 'w', encoding='utf-8')
        self.files[spider].write('[\n')
        self.first_item = True
    
    def close_spider(self, spider):
        if spider in self.files:
            self.files[spider].write('\n]')
            self.files[spider].close()
    
    def process_item(self, item, spider):
        if spider in self.files:
            if not self.first_item:
                self.files[spider].write(',\n')
            else:
                self.first_item = False
            
            line = json.dumps(ItemAdapter(item).asdict(), indent=2, ensure_ascii=False)
            self.files[spider].write(line)
        
        return item


class CsvWriterPipeline:
    """
    Pipeline to save items as CSV files.
    """
    
    def __init__(self):
        self.files = {}
        self.writers = {}
        self.headers_written = {}
    
    def open_spider(self, spider):
        # Create output directory if it doesn't exist
        os.makedirs('output', exist_ok=True)
        
        # Create CSV file for this spider
        filename = f'output/{spider.name}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        self.files[spider] = open(filename, 'w', newline='', encoding='utf-8')
        self.writers[spider] = csv.writer(self.files[spider])
        self.headers_written[spider] = False
    
    def close_spider(self, spider):
        if spider in self.files:
            self.files[spider].close()
    
    def process_item(self, item, spider):
        if spider in self.writers:
            adapter = ItemAdapter(item)
            
            # Write headers if this is the first item
            if not self.headers_written[spider]:
                self.writers[spider].writerow(adapter.field_names())
                self.headers_written[spider] = True
            
            # Write item data
            self.writers[spider].writerow([
                adapter.get(field, '') for field in adapter.field_names()
            ])
        
        return item


class LoggingPipeline:
    """
    Pipeline to log processed items.
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        self.logger.info(f"Processed item: {adapter.get('title', 'No title')} from {adapter.get('url', 'No URL')}")
        return item



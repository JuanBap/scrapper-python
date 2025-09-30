# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class ScrapperItem(scrapy.Item):
    """
    Enhanced item for comprehensive scraped data.
    Captures all possible text and metadata from web pages.
    """
    # Basic fields
    title = scrapy.Field()
    url = scrapy.Field()
    content = scrapy.Field()
    date = scrapy.Field()
    author = scrapy.Field()
    tags = scrapy.Field()
    
    # Enhanced content fields
    meta_description = scrapy.Field()
    headings = scrapy.Field()  # List of all headings h1-h6
    links = scrapy.Field()     # List of all links with text and URLs
    images = scrapy.Field()    # List of all images with src, alt, title
    forms = scrapy.Field()     # List of all forms with inputs
    structured_data = scrapy.Field()  # JSON-LD and meta tag data
    
    # Ultimate extraction fields
    tables = scrapy.Field()    # List of all tables with headers and rows
    lists = scrapy.Field()     # List of all ul/ol/dl elements
    buttons = scrapy.Field()   # List of all buttons with text and attributes
    contact_info = scrapy.Field()  # Extracted emails, phones, addresses
    social_links = scrapy.Field()  # Social media links
    
    # Metadata fields
    scraped_at = scrapy.Field()
    source_domain = scrapy.Field()


class ProductItem(scrapy.Item):
    """
    Item for scraping product information from e-commerce sites.
    """
    name = scrapy.Field()
    price = scrapy.Field()
    description = scrapy.Field()
    image_urls = scrapy.Field()
    availability = scrapy.Field()
    rating = scrapy.Field()
    reviews_count = scrapy.Field()
    category = scrapy.Field()
    brand = scrapy.Field()
    sku = scrapy.Field()
    url = scrapy.Field()
    scraped_at = scrapy.Field()


class ArticleItem(scrapy.Item):
    """
    Item for scraping news articles or blog posts.
    """
    title = scrapy.Field()
    content = scrapy.Field()
    author = scrapy.Field()
    published_date = scrapy.Field()
    url = scrapy.Field()
    summary = scrapy.Field()
    tags = scrapy.Field()
    category = scrapy.Field()
    image_url = scrapy.Field()
    word_count = scrapy.Field()
    scraped_at = scrapy.Field()

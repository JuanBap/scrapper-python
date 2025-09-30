import scrapy
from datetime import datetime
from urllib.parse import urljoin, urlparse
from scrapper.items import ScrapperItem, ArticleItem, ProductItem


class ExampleSpider(scrapy.Spider):
    """
    Example spider template. 
    
    To use this spider:
    1. Rename the class and file to match your target website
    2. Update the name, allowed_domains, and start_urls
    3. Modify the parse methods to extract the data you need
    4. Run with: scrapy crawl example_spider
    """
    
    name = 'example_spider'
    allowed_domains = ['example.com']
    start_urls = [
        'https://example.com',
    ]
    
    # Custom settings for this spider (optional)
    custom_settings = {
        'DOWNLOAD_DELAY': 1,
        'CONCURRENT_REQUESTS_PER_DOMAIN': 1,
    }
    
    def parse(self, response):
        """
        Default callback method for handling responses.
        This method is called for each start_url.
        """
        self.logger.info(f'Parsing: {response.url}')
        
        # Extract basic page information
        item = ScrapperItem()
        item['title'] = response.css('title::text').get()
        item['url'] = response.url
        item['content'] = response.css('body::text').getall()
        item['scraped_at'] = datetime.now().isoformat()
        item['source_domain'] = urlparse(response.url).netloc
        
        yield item
        
        # Follow links to other pages (be careful with this on large sites)
        links = response.css('a::attr(href)').getall()
        for link in links[:5]:  # Limit to first 5 links for safety
            if link:
                absolute_url = urljoin(response.url, link)
                yield response.follow(absolute_url, self.parse_page)
    
    def parse_page(self, response):
        """
        Parse individual pages found through links.
        """
        self.logger.info(f'Parsing page: {response.url}')
        
        item = ScrapperItem()
        item['title'] = response.css('title::text').get()
        item['url'] = response.url
        item['content'] = ' '.join(response.css('p::text').getall())
        item['scraped_at'] = datetime.now().isoformat()
        item['source_domain'] = urlparse(response.url).netloc
        
        yield item


class NewsSpider(scrapy.Spider):
    """
    Example spider for scraping news articles.
    Customize this for your specific news website.
    """
    
    name = 'news_spider'
    allowed_domains = ['news-website.com']
    start_urls = [
        'https://news-website.com/latest',
    ]
    
    def parse(self, response):
        """Parse the main news page and extract article links."""
        # Extract article links
        article_links = response.css('.article-link::attr(href)').getall()
        
        for link in article_links:
            if link:
                absolute_url = urljoin(response.url, link)
                yield response.follow(absolute_url, self.parse_article)
        
        # Follow pagination
        next_page = response.css('.pagination .next::attr(href)').get()
        if next_page:
            yield response.follow(next_page, self.parse)
    
    def parse_article(self, response):
        """Parse individual news articles."""
        item = ArticleItem()
        
        item['title'] = response.css('h1::text').get()
        item['content'] = ' '.join(response.css('.article-content p::text').getall())
        item['author'] = response.css('.author::text').get()
        item['published_date'] = response.css('.publish-date::text').get()
        item['url'] = response.url
        item['summary'] = response.css('.article-summary::text').get()
        item['tags'] = response.css('.tags a::text').getall()
        item['category'] = response.css('.category::text').get()
        item['image_url'] = response.css('.article-image img::attr(src)').get()
        item['scraped_at'] = datetime.now().isoformat()
        
        # Calculate word count
        if item['content']:
            item['word_count'] = len(item['content'].split())
        
        yield item


class EcommerceSpider(scrapy.Spider):
    """
    Example spider for scraping e-commerce product information.
    Customize this for your specific e-commerce website.
    """
    
    name = 'ecommerce_spider'
    allowed_domains = ['shop-website.com']
    start_urls = [
        'https://shop-website.com/products',
    ]
    
    def parse(self, response):
        """Parse product listing pages."""
        # Extract product links
        product_links = response.css('.product-item a::attr(href)').getall()
        
        for link in product_links:
            if link:
                absolute_url = urljoin(response.url, link)
                yield response.follow(absolute_url, self.parse_product)
        
        # Follow pagination
        next_page = response.css('.pagination .next::attr(href)').get()
        if next_page:
            yield response.follow(next_page, self.parse)
    
    def parse_product(self, response):
        """Parse individual product pages."""
        item = ProductItem()
        
        item['name'] = response.css('.product-title::text').get()
        item['price'] = response.css('.price::text').get()
        item['description'] = ' '.join(response.css('.product-description p::text').getall())
        item['image_urls'] = response.css('.product-images img::attr(src)').getall()
        item['availability'] = response.css('.availability::text').get()
        item['rating'] = response.css('.rating::attr(data-rating)').get()
        item['reviews_count'] = response.css('.reviews-count::text').get()
        item['category'] = response.css('.breadcrumb a::text').getall()[-1] if response.css('.breadcrumb a::text').getall() else None
        item['brand'] = response.css('.brand::text').get()
        item['sku'] = response.css('.sku::text').get()
        item['url'] = response.url
        item['scraped_at'] = datetime.now().isoformat()
        
        yield item


class GenericSpider(scrapy.Spider):
    """
    Generic spider that can be configured via command line arguments.
    
    Usage examples:
    scrapy crawl generic -a url=https://example.com -a title_selector="h1::text"
    scrapy crawl generic -a url=https://example.com -a follow_links=true
    """
    
    name = 'generic'
    
    def __init__(self, url=None, title_selector='title::text', content_selector='p::text', follow_links='false', *args, **kwargs):
        super(GenericSpider, self).__init__(*args, **kwargs)
        
        if not url:
            raise ValueError("URL is required. Use -a url=https://example.com")
        
        self.start_urls = [url]
        self.allowed_domains = [urlparse(url).netloc]
        self.title_selector = title_selector
        self.content_selector = content_selector
        self.follow_links = follow_links.lower() == 'true'
    
    def parse(self, response):
        """Parse pages using configurable selectors."""
        item = ScrapperItem()
        
        item['title'] = response.css(self.title_selector).get()
        item['url'] = response.url
        item['content'] = ' '.join(response.css(self.content_selector).getall())
        item['scraped_at'] = datetime.now().isoformat()
        item['source_domain'] = urlparse(response.url).netloc
        
        yield item
        
        # Follow links if enabled
        if self.follow_links:
            links = response.css('a::attr(href)').getall()
            for link in links[:10]:  # Limit for safety
                if link:
                    absolute_url = urljoin(response.url, link)
                    # Only follow links within the same domain
                    if urlparse(absolute_url).netloc in self.allowed_domains:
                        yield response.follow(absolute_url, self.parse)



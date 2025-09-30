# Web Scrapper with Scrapy

A comprehensive web scraping project built with Scrapy framework.

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Verify installation:**
   ```bash
   scrapy --version
   ```

## Project Structure

```
scrapper/
├── scrapy.cfg                 # Scrapy configuration file
├── requirements.txt           # Python dependencies
├── scrapper/                  # Main project package
│   ├── __init__.py
│   ├── items.py              # Data models for scraped items
│   ├── middlewares.py        # Custom middlewares
│   ├── pipelines.py          # Data processing pipelines
│   ├── settings.py           # Scrapy settings
│   └── spiders/              # Spider modules
│       ├── __init__.py
│       └── example_spider.py # Example spiders
└── output/                   # Generated output files (created automatically)
```

## Available Spiders

### 1. Example Spider (`example_spider`)
Basic spider for general web scraping:
```bash
scrapy crawl example_spider
```

### 2. News Spider (`news_spider`)
Specialized for scraping news articles:
```bash
scrapy crawl news_spider
```

### 3. E-commerce Spider (`ecommerce_spider`)
Designed for scraping product information:
```bash
scrapy crawl ecommerce_spider
```

### 4. Generic Spider (`generic`)
Configurable spider for quick scraping tasks:
```bash
# Basic usage
scrapy crawl generic -a url=https://example.com

# With custom selectors
scrapy crawl generic -a url=https://example.com -a title_selector="h1::text" -a content_selector=".content p::text"

# Follow internal links
scrapy crawl generic -a url=https://example.com -a follow_links=true
```

## Creating Custom Spiders

1. **Create a new spider file** in `scrapper/spiders/`:
   ```python
   import scrapy
   from scrapper.items import ScrapperItem

   class MySpider(scrapy.Spider):
       name = 'my_spider'
       allowed_domains = ['example.com']
       start_urls = ['https://example.com']

       def parse(self, response):
           item = ScrapperItem()
           item['title'] = response.css('title::text').get()
           item['url'] = response.url
           yield item
   ```

2. **Run your spider:**
   ```bash
   scrapy crawl my_spider
   ```

## Data Items

The project includes predefined item classes:

- **ScrapperItem**: General-purpose item with common fields
- **ArticleItem**: For news articles and blog posts
- **ProductItem**: For e-commerce product information

## Pipelines

The project includes several built-in pipelines:

- **ValidationPipeline**: Validates required fields
- **DuplicatesPipeline**: Filters duplicate items based on URL
- **JsonWriterPipeline**: Saves items as JSON files
- **CsvWriterPipeline**: Saves items as CSV files (disabled by default)
- **LoggingPipeline**: Logs processed items

## Middlewares

- **UserAgentRotationMiddleware**: Rotates user agents to avoid detection
- **RandomDelayMiddleware**: Adds random delays between requests
- **ScrapperDownloaderMiddleware**: Custom downloader middleware

## Configuration

Key settings in `settings.py`:

- **DOWNLOAD_DELAY**: 2 seconds between requests
- **ROBOTSTXT_OBEY**: Respects robots.txt (enabled)
- **CONCURRENT_REQUESTS**: 16 concurrent requests
- **AUTOTHROTTLE_ENABLED**: Automatic request throttling
- **HTTPCACHE_ENABLED**: HTTP caching for development

## Output

Scraped data is saved in the `output/` directory:
- JSON format: `output/{spider_name}_{timestamp}.json`
- CSV format: `output/{spider_name}_{timestamp}.csv` (if enabled)

## Best Practices

1. **Be respectful**: Always check robots.txt and don't overload servers
2. **Use delays**: The project includes random delays between requests
3. **Handle errors**: Implement proper error handling in your spiders
4. **Test selectors**: Use Scrapy shell to test CSS/XPath selectors:
   ```bash
   scrapy shell "https://example.com"
   ```

## Common Commands

```bash
# List all spiders
scrapy list

# Run a spider with custom settings
scrapy crawl my_spider -s DOWNLOAD_DELAY=5

# Save output to specific file
scrapy crawl my_spider -o output.json

# Run spider with logging
scrapy crawl my_spider -L INFO

# Use Scrapy shell for testing
scrapy shell "https://example.com"
```

## Troubleshooting

1. **Import errors**: Make sure you're in the project root directory
2. **Permission errors**: Check file permissions for output directory
3. **Network issues**: Verify internet connection and target website accessibility
4. **Selector issues**: Use browser developer tools to inspect HTML structure

## Extending the Project

To add new functionality:

1. **Custom Items**: Add new item classes in `items.py`
2. **Custom Pipelines**: Add processing logic in `pipelines.py`
3. **Custom Middlewares**: Add request/response processing in `middlewares.py`
4. **New Spiders**: Create spider files in `spiders/` directory



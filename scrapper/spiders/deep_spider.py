import scrapy
import re
from datetime import datetime
from urllib.parse import urljoin, urlparse
from scrapper.items import ScrapperItem


class DeepSpider(scrapy.Spider):
    """
    Enhanced spider for comprehensive text extraction.
    Extracts ALL visible text content from web pages, including:
    - All text nodes
    - Alt text from images
    - Title attributes
    - Placeholder text
    - Meta descriptions
    - Structured data
    
    Usage:
    scrapy crawl deep -a url=https://example.com
    scrapy crawl deep -a url=https://example.com -a follow_links=true
    scrapy crawl deep -a url=https://example.com -a max_depth=2
    """
    
    name = 'deep'
    
    def __init__(self, url=None, follow_links='false', max_depth='1', *args, **kwargs):
        super(DeepSpider, self).__init__(*args, **kwargs)
        
        if not url:
            raise ValueError("URL is required. Use -a url=https://example.com")
        
        self.start_urls = [url]
        self.allowed_domains = [urlparse(url).netloc]
        self.follow_links = follow_links.lower() == 'true'
        self.max_depth = int(max_depth)
        self.visited_urls = set()
    
    def parse(self, response):
        """Parse pages with comprehensive text extraction."""
        current_depth = response.meta.get('depth', 0)
        
        # Skip if we've already processed this URL
        if response.url in self.visited_urls:
            return
        
        self.visited_urls.add(response.url)
        
        item = ScrapperItem()
        
        # Basic page information
        item['url'] = response.url
        item['scraped_at'] = datetime.now().isoformat()
        item['source_domain'] = urlparse(response.url).netloc
        
        # Extract comprehensive content
        extracted_data = self.extract_comprehensive_content(response)
        
        item['title'] = extracted_data['title']
        item['content'] = extracted_data['full_content']
        
        # Add additional structured data
        item['meta_description'] = extracted_data['meta_description']
        item['headings'] = extracted_data['headings']
        item['links'] = extracted_data['links']
        item['images'] = extracted_data['images']
        item['forms'] = extracted_data['forms']
        item['structured_data'] = extracted_data['structured_data']
        
        yield item
        
        # Follow links if enabled and within depth limit
        if self.follow_links and current_depth < self.max_depth:
            for link_url in extracted_data['internal_links']:
                if link_url not in self.visited_urls:
                    yield response.follow(
                        link_url, 
                        self.parse, 
                        meta={'depth': current_depth + 1}
                    )
    
    def extract_comprehensive_content(self, response):
        """Extract all possible text content from the page."""
        
        # 1. Page title
        title = response.css('title::text').get() or ''
        title = self.clean_text(title)
        
        # 2. Meta description
        meta_description = response.css('meta[name="description"]::attr(content)').get() or ''
        
        # 3. All headings (h1-h6)
        headings = []
        for i in range(1, 7):
            h_texts = response.css(f'h{i}::text').getall()
            headings.extend([self.clean_text(h) for h in h_texts if h.strip()])
        
        # 4. All visible text content (excluding script and style tags)
        # Get all text nodes while excluding non-visible content
        all_text_elements = response.xpath('//text()[not(ancestor::script) and not(ancestor::style) and not(ancestor::noscript)]').getall()
        visible_texts = [self.clean_text(text) for text in all_text_elements if text.strip()]
        
        # 5. Alt text from images
        alt_texts = response.css('img::attr(alt)').getall()
        alt_texts = [self.clean_text(alt) for alt in alt_texts if alt and alt.strip()]
        
        # 6. Title attributes
        title_attrs = response.css('[title]::attr(title)').getall()
        title_attrs = [self.clean_text(title) for title in title_attrs if title and title.strip()]
        
        # 7. Placeholder text from inputs
        placeholders = response.css('input::attr(placeholder), textarea::attr(placeholder)').getall()
        placeholders = [self.clean_text(ph) for ph in placeholders if ph and ph.strip()]
        
        # 8. Link text and URLs
        links = []
        link_elements = response.css('a')
        for link in link_elements:
            link_text = self.clean_text(link.css('::text').get() or '')
            link_url = link.css('::attr(href)').get() or ''
            if link_text or link_url:
                links.append({
                    'text': link_text,
                    'url': urljoin(response.url, link_url) if link_url else ''
                })
        
        # 9. Image information
        images = []
        img_elements = response.css('img')
        for img in img_elements:
            img_src = img.css('::attr(src)').get() or ''
            img_alt = self.clean_text(img.css('::attr(alt)').get() or '')
            img_title = self.clean_text(img.css('::attr(title)').get() or '')
            if img_src:
                images.append({
                    'src': urljoin(response.url, img_src),
                    'alt': img_alt,
                    'title': img_title
                })
        
        # 10. Form information
        forms = []
        form_elements = response.css('form')
        for form in form_elements:
            form_action = form.css('::attr(action)').get() or ''
            form_method = form.css('::attr(method)').get() or 'GET'
            
            # Get form inputs
            inputs = []
            for inp in form.css('input, textarea, select'):
                input_info = {
                    'type': inp.css('::attr(type)').get() or 'text',
                    'name': inp.css('::attr(name)').get() or '',
                    'placeholder': self.clean_text(inp.css('::attr(placeholder)').get() or ''),
                    'value': inp.css('::attr(value)').get() or ''
                }
                inputs.append(input_info)
            
            forms.append({
                'action': urljoin(response.url, form_action) if form_action else '',
                'method': form_method.upper(),
                'inputs': inputs
            })
        
        # 11. Structured data (JSON-LD, microdata)
        structured_data = []
        
        # JSON-LD
        json_ld_scripts = response.css('script[type="application/ld+json"]::text').getall()
        for script in json_ld_scripts:
            try:
                import json
                data = json.loads(script)
                structured_data.append({'type': 'json-ld', 'data': data})
            except:
                pass
        
        # Meta tags
        meta_tags = {}
        meta_elements = response.css('meta')
        for meta in meta_elements:
            name = meta.css('::attr(name)').get() or meta.css('::attr(property)').get()
            content = meta.css('::attr(content)').get()
            if name and content:
                meta_tags[name] = content
        
        if meta_tags:
            structured_data.append({'type': 'meta-tags', 'data': meta_tags})
        
        # 12. Combine all text content
        all_content_parts = []
        
        # Add title
        if title:
            all_content_parts.append(f"TITLE: {title}")
        
        # Add meta description
        if meta_description:
            all_content_parts.append(f"META_DESCRIPTION: {meta_description}")
        
        # Add headings
        if headings:
            all_content_parts.append(f"HEADINGS: {' | '.join(headings)}")
        
        # Add all visible text
        if visible_texts:
            all_content_parts.append(f"CONTENT: {' '.join(visible_texts)}")
        
        # Add alt texts
        if alt_texts:
            all_content_parts.append(f"ALT_TEXTS: {' | '.join(alt_texts)}")
        
        # Add title attributes
        if title_attrs:
            all_content_parts.append(f"TITLE_ATTRIBUTES: {' | '.join(title_attrs)}")
        
        # Add placeholders
        if placeholders:
            all_content_parts.append(f"PLACEHOLDERS: {' | '.join(placeholders)}")
        
        # Add link texts
        link_texts = [link['text'] for link in links if link['text']]
        if link_texts:
            all_content_parts.append(f"LINK_TEXTS: {' | '.join(link_texts)}")
        
        full_content = '\n\n'.join(all_content_parts)
        
        # Get internal links for following
        internal_links = []
        if self.follow_links:
            for link in links:
                if link['url'] and urlparse(link['url']).netloc in self.allowed_domains:
                    internal_links.append(link['url'])
        
        return {
            'title': title,
            'meta_description': meta_description,
            'headings': headings,
            'full_content': full_content,
            'links': links,
            'images': images,
            'forms': forms,
            'structured_data': structured_data,
            'internal_links': internal_links[:20]  # Limit to prevent infinite crawling
        }
    
    def clean_text(self, text):
        """Clean and normalize text content."""
        if not text:
            return ''
        
        # Remove extra whitespace and normalize
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Remove common unwanted characters
        text = text.replace('\n', ' ').replace('\r', ' ').replace('\t', ' ')
        
        return text



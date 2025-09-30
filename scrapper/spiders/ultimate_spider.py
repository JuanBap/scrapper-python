import scrapy
import re
import json
from datetime import datetime
from urllib.parse import urljoin, urlparse
from scrapper.items import ScrapperItem


class UltimateSpider(scrapy.Spider):
    """
    Ultimate comprehensive spider for maximum text extraction.
    
    Features:
    - Extracts ALL visible text from every HTML element
    - Captures button text, labels, spans, divs with text
    - Extracts data attributes
    - Processes CSS content and pseudo-elements where possible
    - Handles dynamic content indicators
    - Comprehensive form field extraction
    - Social media links and contact information
    - Table data extraction
    - List items extraction
    
    Usage:
    scrapy crawl ultimate -a url=https://example.com
    scrapy crawl ultimate -a url=https://example.com -a follow_links=true -a max_depth=3
    scrapy crawl ultimate -a url=https://example.com -a extract_tables=true
    """
    
    name = 'ultimate'
    
    def __init__(self, url=None, follow_links='false', max_depth='1', extract_tables='true', *args, **kwargs):
        super(UltimateSpider, self).__init__(*args, **kwargs)
        
        if not url:
            raise ValueError("URL is required. Use -a url=https://example.com")
        
        self.start_urls = [url]
        self.allowed_domains = [urlparse(url).netloc]
        self.follow_links = follow_links.lower() == 'true'
        self.max_depth = int(max_depth)
        self.extract_tables = extract_tables.lower() == 'true'
        self.visited_urls = set()
    
    def parse(self, response):
        """Parse pages with ultimate text extraction."""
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
        extracted_data = self.extract_ultimate_content(response)
        
        item['title'] = extracted_data['title']
        item['content'] = extracted_data['full_content']
        item['meta_description'] = extracted_data['meta_description']
        item['headings'] = extracted_data['headings']
        item['links'] = extracted_data['links']
        item['images'] = extracted_data['images']
        item['forms'] = extracted_data['forms']
        item['structured_data'] = extracted_data['structured_data']
        
        # Add ultimate-specific fields
        item['tables'] = extracted_data.get('tables', [])
        item['lists'] = extracted_data.get('lists', [])
        item['buttons'] = extracted_data.get('buttons', [])
        item['contact_info'] = extracted_data.get('contact_info', {})
        item['social_links'] = extracted_data.get('social_links', [])
        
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
    
    def extract_ultimate_content(self, response):
        """Extract ALL possible text content from the page."""
        
        # 1. Basic information
        title = self.clean_text(response.css('title::text').get() or '')
        meta_description = response.css('meta[name="description"]::attr(content)').get() or ''
        
        # 2. All headings (h1-h6)
        headings = []
        for i in range(1, 7):
            h_texts = response.css(f'h{i}::text').getall()
            headings.extend([self.clean_text(h) for h in h_texts if h.strip()])
        
        # 3. ULTIMATE TEXT EXTRACTION - Get text from ALL elements
        # Extract from all text-containing elements
        all_text_selectors = [
            '//text()[not(ancestor::script) and not(ancestor::style) and not(ancestor::noscript)]',
            '//button//text()',
            '//label//text()',
            '//span//text()',
            '//div//text()',
            '//td//text()',
            '//th//text()',
            '//li//text()',
            '//caption//text()',
            '//figcaption//text()',
            '//blockquote//text()',
            '//cite//text()',
            '//code//text()',
            '//pre//text()',
            '//strong//text()',
            '//em//text()',
            '//b//text()',
            '//i//text()',
            '//mark//text()',
            '//small//text()',
            '//sub//text()',
            '//sup//text()'
        ]
        
        all_texts = []
        for selector in all_text_selectors:
            texts = response.xpath(selector).getall()
            all_texts.extend([self.clean_text(text) for text in texts if text.strip()])
        
        # Remove duplicates while preserving order
        visible_texts = list(dict.fromkeys(all_texts))
        
        # 4. Attribute text extraction
        attribute_texts = []
        
        # Alt text from images
        alt_texts = response.css('img::attr(alt)').getall()
        attribute_texts.extend([self.clean_text(alt) for alt in alt_texts if alt and alt.strip()])
        
        # Title attributes
        title_attrs = response.css('[title]::attr(title)').getall()
        attribute_texts.extend([self.clean_text(title) for title in title_attrs if title and title.strip()])
        
        # Placeholder text
        placeholders = response.css('input::attr(placeholder), textarea::attr(placeholder)').getall()
        attribute_texts.extend([self.clean_text(ph) for ph in placeholders if ph and ph.strip()])
        
        # Value attributes
        values = response.css('input[value]::attr(value)').getall()
        attribute_texts.extend([self.clean_text(val) for val in values if val and val.strip()])
        
        # Data attributes that might contain text
        data_attrs = response.css('[data-text], [data-label], [data-title], [data-content]').xpath('.//@*[starts-with(name(), "data-")]').getall()
        attribute_texts.extend([self.clean_text(attr) for attr in data_attrs if attr and attr.strip()])
        
        # 5. Button extraction
        buttons = []
        button_elements = response.css('button, input[type="submit"], input[type="button"], [role="button"]')
        for btn in button_elements:
            btn_text = self.clean_text(btn.css('::text').get() or '')
            btn_value = self.clean_text(btn.css('::attr(value)').get() or '')
            btn_title = self.clean_text(btn.css('::attr(title)').get() or '')
            btn_aria = self.clean_text(btn.css('::attr(aria-label)').get() or '')
            
            button_info = {
                'text': btn_text or btn_value or btn_aria,
                'title': btn_title,
                'aria_label': btn_aria,
                'type': btn.css('::attr(type)').get() or 'button'
            }
            if any(button_info.values()):
                buttons.append(button_info)
        
        # 6. Table extraction
        tables = []
        if self.extract_tables:
            table_elements = response.css('table')
            for table in table_elements:
                table_data = {
                    'headers': [],
                    'rows': [],
                    'caption': self.clean_text(table.css('caption::text').get() or '')
                }
                
                # Extract headers
                headers = table.css('thead th::text, thead td::text').getall()
                table_data['headers'] = [self.clean_text(h) for h in headers if h.strip()]
                
                # Extract rows
                rows = table.css('tbody tr, tr')
                for row in rows:
                    row_data = [self.clean_text(cell) for cell in row.css('td::text, th::text').getall() if cell.strip()]
                    if row_data:
                        table_data['rows'].append(row_data)
                
                if table_data['headers'] or table_data['rows']:
                    tables.append(table_data)
        
        # 7. List extraction
        lists = []
        list_elements = response.css('ul, ol, dl')
        for lst in list_elements:
            list_items = []
            if lst.root.tag in ['ul', 'ol']:
                items = lst.css('li::text').getall()
                list_items = [self.clean_text(item) for item in items if item.strip()]
            elif lst.root.tag == 'dl':
                # Definition lists
                terms = lst.css('dt::text').getall()
                definitions = lst.css('dd::text').getall()
                for term, definition in zip(terms, definitions):
                    if term.strip() or definition.strip():
                        list_items.append(f"{self.clean_text(term)}: {self.clean_text(definition)}")
            
            if list_items:
                lists.append({
                    'type': lst.root.tag,
                    'items': list_items
                })
        
        # 8. Enhanced link extraction with categorization
        links = []
        social_links = []
        internal_links = []
        
        link_elements = response.css('a')
        social_domains = ['facebook.com', 'twitter.com', 'linkedin.com', 'instagram.com', 'youtube.com', 'github.com']
        
        for link in link_elements:
            link_text = self.clean_text(link.css('::text').get() or '')
            link_url = link.css('::attr(href)').get() or ''
            link_title = self.clean_text(link.css('::attr(title)').get() or '')
            
            if link_url:
                absolute_url = urljoin(response.url, link_url)
                link_domain = urlparse(absolute_url).netloc
                
                link_info = {
                    'text': link_text,
                    'url': absolute_url,
                    'title': link_title
                }
                
                # Categorize links
                if any(social in link_domain for social in social_domains):
                    social_links.append(link_info)
                elif link_domain in self.allowed_domains:
                    internal_links.append(absolute_url)
                    links.append(link_info)
                else:
                    links.append(link_info)
        
        # 9. Contact information extraction
        contact_info = {}
        
        # Email patterns
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        page_text = ' '.join(visible_texts)
        emails = re.findall(email_pattern, page_text)
        if emails:
            contact_info['emails'] = list(set(emails))
        
        # Phone patterns
        phone_pattern = r'[\+]?[1-9]?[0-9]{7,15}'
        phones = re.findall(phone_pattern, page_text)
        # Filter out obviously non-phone numbers (too short/long)
        phones = [p for p in phones if 7 <= len(re.sub(r'[^\d]', '', p)) <= 15]
        if phones:
            contact_info['phones'] = list(set(phones))
        
        # Address patterns (basic)
        address_indicators = response.css('[class*="address"], [id*="address"], [class*="location"], [id*="location"]::text').getall()
        addresses = [self.clean_text(addr) for addr in address_indicators if addr.strip()]
        if addresses:
            contact_info['addresses'] = addresses
        
        # 10. Enhanced image extraction with more attributes
        images = []
        img_elements = response.css('img')
        for img in img_elements:
            img_src = img.css('::attr(src)').get() or ''
            img_alt = self.clean_text(img.css('::attr(alt)').get() or '')
            img_title = self.clean_text(img.css('::attr(title)').get() or '')
            img_data_src = img.css('::attr(data-src)').get() or ''  # Lazy loading
            img_width = img.css('::attr(width)').get() or ''
            img_height = img.css('::attr(height)').get() or ''
            
            if img_src or img_data_src:
                images.append({
                    'src': urljoin(response.url, img_src) if img_src else '',
                    'data_src': urljoin(response.url, img_data_src) if img_data_src else '',
                    'alt': img_alt,
                    'title': img_title,
                    'width': img_width,
                    'height': img_height
                })
        
        # 11. Enhanced form extraction
        forms = []
        form_elements = response.css('form')
        for form in form_elements:
            form_action = form.css('::attr(action)').get() or ''
            form_method = form.css('::attr(method)').get() or 'GET'
            form_id = form.css('::attr(id)').get() or ''
            form_class = form.css('::attr(class)').get() or ''
            
            # Get all form inputs with detailed information
            inputs = []
            for inp in form.css('input, textarea, select, button'):
                input_info = {
                    'tag': inp.root.tag,
                    'type': inp.css('::attr(type)').get() or '',
                    'name': inp.css('::attr(name)').get() or '',
                    'id': inp.css('::attr(id)').get() or '',
                    'class': inp.css('::attr(class)').get() or '',
                    'placeholder': self.clean_text(inp.css('::attr(placeholder)').get() or ''),
                    'value': inp.css('::attr(value)').get() or '',
                    'text': self.clean_text(inp.css('::text').get() or ''),
                    'label': '',
                    'required': inp.css('::attr(required)').get() is not None
                }
                
                # Find associated label
                input_id = input_info['id']
                if input_id:
                    label = response.css(f'label[for="{input_id}"]::text').get()
                    if label:
                        input_info['label'] = self.clean_text(label)
                
                inputs.append(input_info)
            
            forms.append({
                'action': urljoin(response.url, form_action) if form_action else '',
                'method': form_method.upper(),
                'id': form_id,
                'class': form_class,
                'inputs': inputs
            })
        
        # 12. Enhanced structured data extraction
        structured_data = []
        
        # JSON-LD
        json_ld_scripts = response.css('script[type="application/ld+json"]::text').getall()
        for script in json_ld_scripts:
            try:
                data = json.loads(script)
                structured_data.append({'type': 'json-ld', 'data': data})
            except:
                pass
        
        # All meta tags
        meta_tags = {}
        meta_elements = response.css('meta')
        for meta in meta_elements:
            name = meta.css('::attr(name)').get() or meta.css('::attr(property)').get() or meta.css('::attr(http-equiv)').get()
            content = meta.css('::attr(content)').get()
            if name and content:
                meta_tags[name] = content
        
        if meta_tags:
            structured_data.append({'type': 'meta-tags', 'data': meta_tags})
        
        # Microdata
        microdata_elements = response.css('[itemscope]')
        for element in microdata_elements:
            itemtype = element.css('::attr(itemtype)').get()
            if itemtype:
                microdata = {'itemtype': itemtype, 'properties': {}}
                
                # Extract itemprops
                props = element.css('[itemprop]')
                for prop in props:
                    prop_name = prop.css('::attr(itemprop)').get()
                    prop_content = prop.css('::attr(content)').get() or self.clean_text(prop.css('::text').get() or '')
                    if prop_name and prop_content:
                        microdata['properties'][prop_name] = prop_content
                
                if microdata['properties']:
                    structured_data.append({'type': 'microdata', 'data': microdata})
        
        # 13. Extract ALL element text with context
        element_texts = []
        
        # Get text from specific semantic elements
        semantic_selectors = {
            'navigation': 'nav::text',
            'header': 'header::text',
            'footer': 'footer::text',
            'main': 'main::text',
            'article': 'article::text',
            'section': 'section::text',
            'aside': 'aside::text',
            'figure': 'figure::text',
            'details': 'details::text',
            'summary': 'summary::text',
            'dialog': 'dialog::text'
        }
        
        for context, selector in semantic_selectors.items():
            texts = response.css(selector).getall()
            for text in texts:
                clean = self.clean_text(text)
                if clean:
                    element_texts.append(f"{context.upper()}: {clean}")
        
        # 14. Extract data attributes with text values
        data_attributes = {}
        data_elements = response.css('[data-text], [data-label], [data-content], [data-title], [data-description]')
        for element in data_elements:
            for attr_name in ['data-text', 'data-label', 'data-content', 'data-title', 'data-description']:
                attr_value = element.css(f'::attr({attr_name})').get()
                if attr_value:
                    clean_value = self.clean_text(attr_value)
                    if clean_value:
                        data_attributes[attr_name] = data_attributes.get(attr_name, [])
                        data_attributes[attr_name].append(clean_value)
        
        # 15. Combine all content
        all_content_parts = []
        
        if title:
            all_content_parts.append(f"TITLE: {title}")
        
        if meta_description:
            all_content_parts.append(f"META_DESCRIPTION: {meta_description}")
        
        if headings:
            all_content_parts.append(f"HEADINGS: {' | '.join(headings)}")
        
        if visible_texts:
            all_content_parts.append(f"ALL_TEXT_CONTENT: {' '.join(visible_texts[:1000])}")  # Limit for performance
        
        if attribute_texts:
            all_content_parts.append(f"ATTRIBUTE_TEXTS: {' | '.join(attribute_texts)}")
        
        if element_texts:
            all_content_parts.append(f"SEMANTIC_ELEMENTS: {' | '.join(element_texts)}")
        
        if data_attributes:
            data_attr_text = []
            for key, values in data_attributes.items():
                data_attr_text.append(f"{key}: {' | '.join(values)}")
            all_content_parts.append(f"DATA_ATTRIBUTES: {' | '.join(data_attr_text)}")
        
        if buttons:
            button_texts = [btn['text'] for btn in buttons if btn['text']]
            if button_texts:
                all_content_parts.append(f"BUTTONS: {' | '.join(button_texts)}")
        
        full_content = '\n\n'.join(all_content_parts)
        
        return {
            'title': title,
            'meta_description': meta_description,
            'headings': headings,
            'full_content': full_content,
            'links': [{'text': link['text'], 'url': link['url']} for link in links[:100]],  # Limit for performance
            'images': images[:50],  # Limit for performance
            'forms': forms,
            'structured_data': structured_data,
            'tables': tables if hasattr(self, 'extract_tables') and self.extract_tables else [],
            'lists': lists,
            'buttons': buttons,
            'contact_info': contact_info,
            'social_links': social_links,
            'internal_links': internal_links[:50]  # Limit to prevent infinite crawling
        }
    
    def clean_text(self, text):
        """Enhanced text cleaning and normalization."""
        if not text:
            return ''
        
        # Remove extra whitespace and normalize
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Remove common unwanted characters
        text = text.replace('\n', ' ').replace('\r', ' ').replace('\t', ' ')
        
        # Remove zero-width characters
        text = re.sub(r'[\u200b-\u200d\ufeff]', '', text)
        
        # Remove excessive punctuation
        text = re.sub(r'[.]{3,}', '...', text)
        
        return text.strip()



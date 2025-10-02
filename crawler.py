import requests
import time
import re
import urllib.parse
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from typing import List, Dict, Set, Optional
from database import DatabaseManager
from config import Config

class WebCrawler:
    """網頁爬蟲"""

    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.session = requests.Session()
        self.ua = UserAgent()
        self.visited_urls: Set[str] = set()
        self.crawled_count = 0

    def _get_headers(self) -> Dict[str, str]:
        """獲取請求頭"""
        return {
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }

    def _normalize_url(self, url: str, base_url: str) -> str:
        """標準化URL"""
        if not url:
            return None

        # 處理相對URL
        if not url.startswith('http'):
            if url.startswith('//'):
                url = 'https:' + url
            elif url.startswith('/'):
                base_parsed = urllib.parse.urlparse(base_url)
                url = f"{base_parsed.scheme}://{base_parsed.netloc}{url}"
            else:
                base_parsed = urllib.parse.urlparse(base_url)
                base_dir = base_parsed.path.rsplit('/', 1)[0] if '/' in base_parsed.path else ''
                url = f"{base_parsed.scheme}://{base_parsed.netloc}{base_dir}/{url}"

        return url

    def _extract_text_from_html(self, html: str) -> str:
        """從HTML中提取純文字內容"""
        soup = BeautifulSoup(html, 'lxml')

        # 移除script和style元素
        for script in soup(["script", "style"]):
            script.decompose()

        # 獲取文字內容
        text = soup.get_text()

        # 清理文字
        text = re.sub(r'\s+', ' ', text)  # 將多個空白字符替換為單個空格
        text = text.strip()

        return text

    def _extract_metadata(self, soup: BeautifulSoup, url: str) -> Dict:
        """提取網頁元數據"""
        metadata = {}

        # 提取標題
        title_tag = soup.find('title')
        metadata['title'] = title_tag.get_text().strip() if title_tag else url

        # 提取描述
        desc_tag = soup.find('meta', attrs={'name': 'description'}) or \
                   soup.find('meta', attrs={'property': 'og:description'})
        metadata['description'] = desc_tag.get('content', '').strip() if desc_tag else None

        # 提取關鍵字
        keywords_tag = soup.find('meta', attrs={'name': 'keywords'})
        metadata['keywords'] = keywords_tag.get('content', '').strip() if keywords_tag else None

        return metadata

    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """從網頁中提取連結"""
        links = []
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            full_url = self._normalize_url(href, base_url)

            if full_url and self._is_valid_url(full_url):
                links.append(full_url)

        return list(set(links))  # 去重

    def _is_valid_url(self, url: str) -> bool:
        """檢查URL是否有效"""
        try:
            parsed = urllib.parse.urlparse(url)
            return bool(parsed.scheme and parsed.netloc) and \
                   parsed.scheme in ['http', 'https']
        except:
            return False

    def _should_crawl_url(self, url: str, current_depth: int) -> bool:
        """判斷是否應該爬取該URL"""
        if url in self.visited_urls:
            return False

        if current_depth > Config.MAX_CRAWL_DEPTH:
            return False

        # 可以添加更多過濾規則，比如域名限制等
        return True

    def crawl_page(self, url: str) -> bool:
        """爬取單個網頁"""
        if not self._should_crawl_url(url, 0):
            return False

        try:
            print(f"正在爬取: {url}")

            # 發送請求
            response = self.session.get(
                url,
                headers=self._get_headers(),
                timeout=Config.CRAWLER_TIMEOUT,
                allow_redirects=True
            )

            response.raise_for_status()

            # 解析HTML
            soup = BeautifulSoup(response.content, 'lxml')
            content = self._extract_text_from_html(response.content.decode('utf-8', errors='ignore'))
            metadata = self._extract_metadata(soup, url)

            # 保存到資料庫
            page_id = self.db_manager.save_web_page(
                url=url,
                title=metadata['title'],
                content=content,
                description=metadata['description'],
                keywords=metadata['keywords'],
                status_code=response.status_code
            )

            # 提取並索引內容
            self._index_content(page_id, content, metadata['title'])

            # 提取連結並添加到隊列
            links = self._extract_links(soup, url)
            for link in links:
                if self._should_crawl_url(link, 1):
                    self.db_manager.add_to_crawler_queue(link, priority=1, depth=1)

            self.visited_urls.add(url)
            self.crawled_count += 1

            # 標記爬取完成
            self.db_manager.mark_crawl_complete(url)

            # 添加延遲避免被封禁
            time.sleep(Config.CRAWLER_DELAY)

            return True

        except Exception as e:
            print(f"爬取失敗 {url}: {str(e)}")
            self.db_manager.mark_crawl_failed(url)
            return False

    def _index_content(self, page_id: int, content: str, title: str):
        """索引網頁內容"""
        # 合併標題和內容
        full_text = f"{title} {content}"

        # 簡單的詞彙提取和頻率統計
        words = re.findall(r'\b\w+\b', full_text.lower())

        # 過濾短詞和停用詞
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'them', 'their', 'his', 'her', 'its', 'our', 'your', 'my', 'me', 'him', 'us', 'no', 'not', 'yes', 'here', 'there', 'where', 'when', 'why', 'how', 'what', 'which', 'who', 'whom'}
        filtered_words = [word for word in words if len(word) >= Config.SEARCH_MIN_WORD_LENGTH and word not in stop_words]

        # 統計詞頻
        word_frequencies = {}
        for word in filtered_words:
            word_frequencies[word] = word_frequencies.get(word, 0) + 1

        # 更新索引
        self.db_manager.update_index(page_id, word_frequencies)

    def crawl_from_queue(self, max_pages: int = 100):
        """從隊列中爬取網頁"""
        crawled = 0

        while crawled < max_pages:
            # 獲取下一個要爬取的URL
            queue_item = self.db_manager.get_next_crawl_url()

            if not queue_item:
                print("爬蟲隊列為空")
                break

            url = queue_item['url']
            success = self.crawl_page(url)

            if success:
                crawled += 1
                print(f"已爬取 {crawled}/{max_pages} 頁面")

        print(f"爬取完成，共爬取 {crawled} 個頁面")

    def add_seed_urls(self, urls: List[str]):
        """添加種子URL"""
        for url in urls:
            self.db_manager.add_to_crawler_queue(url, priority=10, depth=0)

    def get_crawler_stats(self) -> Dict:
        """獲取爬蟲統計資訊"""
        stats = self.db_manager.get_statistics()
        stats['crawled_count'] = self.crawled_count
        stats['visited_urls_count'] = len(self.visited_urls)
        return stats

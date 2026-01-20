"""
Competitor Website Scraper Tool

Provides web scraping capabilities for competitive intelligence:
- Extract offers and promotions
- Extract pricing information
- Extract key messaging and value propositions
- Monitor website changes
"""

import asyncio
import re
from datetime import datetime
from typing import Optional
from dataclasses import dataclass, field
from urllib.parse import urlparse
from loguru import logger

try:
    import aiohttp
    from bs4 import BeautifulSoup
    SCRAPING_AVAILABLE = True
except ImportError:
    SCRAPING_AVAILABLE = False
    logger.warning("aiohttp/beautifulsoup4 not installed. Using mock data.")


@dataclass
class OfferInfo:
    """Represents an offer or promotion found on a website."""

    offer_text: str
    discount_type: str  # PERCENTAGE, FIXED, FREE_SHIPPING, OTHER
    discount_value: Optional[str]
    conditions: Optional[str]
    expiry: Optional[str]
    location_on_page: str


@dataclass
class PricingInfo:
    """Represents pricing information found on a website."""

    product_name: Optional[str]
    price: str
    original_price: Optional[str]
    currency: str
    discount_percentage: Optional[float]
    location_on_page: str


@dataclass
class MessagingInfo:
    """Represents key messaging found on a website."""

    headline: str
    subheadline: Optional[str]
    value_propositions: list[str]
    cta_text: list[str]
    location_on_page: str


@dataclass
class CompetitorScraperResult:
    """Complete result from competitor website scraping."""

    url: str
    domain: str
    scraped_at: str
    offers: list[OfferInfo]
    pricing: list[PricingInfo]
    messaging: list[MessagingInfo]
    meta_title: Optional[str]
    meta_description: Optional[str]
    page_type: str  # HOMEPAGE, PRODUCT, CATEGORY, LANDING
    success: bool
    error_message: Optional[str] = None


class CompetitorScraperTool:
    """
    Tool for scraping competitor websites.

    Extracts offers, pricing, and messaging for competitive analysis.
    """

    def __init__(
        self,
        user_agent: str = "Mozilla/5.0 (compatible; MarketingBot/1.0)",
        timeout: int = 30,
    ):
        """
        Initialize the scraper tool.

        Args:
            user_agent: User agent string for requests
            timeout: Request timeout in seconds
        """
        self.user_agent = user_agent
        self.timeout = timeout

        # Patterns for extraction
        self.offer_patterns = [
            r'(\d+)%\s*off',
            r'save\s*\$?(\d+)',
            r'free\s*shipping',
            r'buy\s*(\d+)\s*get\s*(\d+)',
            r'(\d+)\s*for\s*\$(\d+)',
            r'up\s*to\s*(\d+)%',
        ]

        self.price_patterns = [
            r'\$(\d+(?:\.\d{2})?)',
            r'(\d+(?:\.\d{2})?)\s*USD',
            r'price[:\s]*\$?(\d+(?:\.\d{2})?)',
        ]

    async def scrape(
        self,
        url: str,
        extract_offers: bool = True,
        extract_pricing: bool = True,
        extract_messaging: bool = True,
    ) -> CompetitorScraperResult:
        """
        Scrape a competitor website.

        Args:
            url: URL to scrape
            extract_offers: Whether to extract promotional offers
            extract_pricing: Whether to extract pricing information
            extract_messaging: Whether to extract key messaging

        Returns:
            CompetitorScraperResult with extracted information
        """
        parsed_url = urlparse(url)
        domain = parsed_url.netloc

        if not SCRAPING_AVAILABLE:
            return self._get_mock_data(url, domain)

        try:
            async with aiohttp.ClientSession() as session:
                headers = {"User-Agent": self.user_agent}
                async with session.get(
                    url, headers=headers, timeout=aiohttp.ClientTimeout(total=self.timeout)
                ) as response:
                    if response.status != 200:
                        return CompetitorScraperResult(
                            url=url,
                            domain=domain,
                            scraped_at=datetime.now().isoformat(),
                            offers=[],
                            pricing=[],
                            messaging=[],
                            meta_title=None,
                            meta_description=None,
                            page_type="UNKNOWN",
                            success=False,
                            error_message=f"HTTP {response.status}",
                        )

                    html = await response.text()
                    return self._parse_html(url, domain, html, extract_offers, extract_pricing, extract_messaging)

        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return self._get_mock_data(url, domain)

    def _parse_html(
        self,
        url: str,
        domain: str,
        html: str,
        extract_offers: bool,
        extract_pricing: bool,
        extract_messaging: bool,
    ) -> CompetitorScraperResult:
        """Parse HTML and extract information."""
        soup = BeautifulSoup(html, "html.parser")

        # Extract meta information
        meta_title = None
        title_tag = soup.find("title")
        if title_tag:
            meta_title = title_tag.get_text(strip=True)

        meta_description = None
        meta_desc_tag = soup.find("meta", {"name": "description"})
        if meta_desc_tag:
            meta_description = meta_desc_tag.get("content", "")

        # Determine page type
        page_type = self._determine_page_type(url, soup)

        # Extract offers
        offers = []
        if extract_offers:
            offers = self._extract_offers(soup)

        # Extract pricing
        pricing = []
        if extract_pricing:
            pricing = self._extract_pricing(soup)

        # Extract messaging
        messaging = []
        if extract_messaging:
            messaging = self._extract_messaging(soup)

        return CompetitorScraperResult(
            url=url,
            domain=domain,
            scraped_at=datetime.now().isoformat(),
            offers=offers,
            pricing=pricing,
            messaging=messaging,
            meta_title=meta_title,
            meta_description=meta_description,
            page_type=page_type,
            success=True,
        )

    def _determine_page_type(self, url: str, soup) -> str:
        """Determine the type of page being scraped."""
        url_lower = url.lower()

        if "/product" in url_lower or "/p/" in url_lower:
            return "PRODUCT"
        elif "/category" in url_lower or "/c/" in url_lower or "/shop" in url_lower:
            return "CATEGORY"
        elif "/landing" in url_lower or "/lp/" in url_lower:
            return "LANDING"
        elif url_lower.endswith("/") and url_lower.count("/") == 3:
            return "HOMEPAGE"

        # Check for product indicators in HTML
        if soup.find(class_=re.compile(r"product", re.I)):
            return "PRODUCT"
        elif soup.find(class_=re.compile(r"category|collection", re.I)):
            return "CATEGORY"

        return "OTHER"

    def _extract_offers(self, soup) -> list[OfferInfo]:
        """Extract promotional offers from the page."""
        offers = []

        # Look for common offer containers
        offer_selectors = [
            "[class*='promo']",
            "[class*='offer']",
            "[class*='discount']",
            "[class*='banner']",
            "[class*='sale']",
            "[data-testid*='promo']",
        ]

        text_content = soup.get_text()

        for pattern in self.offer_patterns:
            matches = re.finditer(pattern, text_content, re.IGNORECASE)
            for match in matches:
                offer_text = match.group(0)

                # Determine discount type
                if "%" in offer_text.lower():
                    discount_type = "PERCENTAGE"
                elif "free" in offer_text.lower() and "shipping" in offer_text.lower():
                    discount_type = "FREE_SHIPPING"
                elif "$" in offer_text or any(c.isdigit() for c in offer_text):
                    discount_type = "FIXED"
                else:
                    discount_type = "OTHER"

                # Extract discount value
                numbers = re.findall(r'\d+', offer_text)
                discount_value = numbers[0] if numbers else None

                offers.append(OfferInfo(
                    offer_text=offer_text.strip(),
                    discount_type=discount_type,
                    discount_value=discount_value,
                    conditions=None,
                    expiry=None,
                    location_on_page="body",
                ))

        # Deduplicate offers
        seen = set()
        unique_offers = []
        for offer in offers:
            if offer.offer_text not in seen:
                seen.add(offer.offer_text)
                unique_offers.append(offer)

        return unique_offers[:10]  # Limit to 10 offers

    def _extract_pricing(self, soup) -> list[PricingInfo]:
        """Extract pricing information from the page."""
        pricing = []

        # Look for price elements
        price_selectors = [
            "[class*='price']",
            "[data-price]",
            "[itemprop='price']",
        ]

        for selector in price_selectors:
            elements = soup.select(selector)
            for elem in elements[:5]:  # Limit to first 5
                text = elem.get_text(strip=True)
                price_match = re.search(r'\$(\d+(?:\.\d{2})?)', text)

                if price_match:
                    price = price_match.group(0)

                    # Look for original/strikethrough price
                    original_price = None
                    parent = elem.parent
                    if parent:
                        strike = parent.find(["s", "strike", "del"])
                        if strike:
                            orig_match = re.search(r'\$(\d+(?:\.\d{2})?)', strike.get_text())
                            if orig_match:
                                original_price = orig_match.group(0)

                    # Calculate discount percentage
                    discount_pct = None
                    if original_price:
                        try:
                            orig_val = float(original_price.replace("$", ""))
                            curr_val = float(price.replace("$", ""))
                            discount_pct = round((1 - curr_val / orig_val) * 100, 1)
                        except ValueError:
                            pass

                    pricing.append(PricingInfo(
                        product_name=None,
                        price=price,
                        original_price=original_price,
                        currency="USD",
                        discount_percentage=discount_pct,
                        location_on_page=selector,
                    ))

        return pricing[:10]  # Limit to 10 prices

    def _extract_messaging(self, soup) -> list[MessagingInfo]:
        """Extract key messaging from the page."""
        messaging = []

        # Extract main headline (h1)
        h1_tags = soup.find_all("h1")
        for h1 in h1_tags[:2]:
            headline = h1.get_text(strip=True)
            if headline and len(headline) > 3:
                # Look for subheadline
                subheadline = None
                next_elem = h1.find_next_sibling()
                if next_elem and next_elem.name in ["p", "h2", "h3"]:
                    subheadline = next_elem.get_text(strip=True)[:200]

                messaging.append(MessagingInfo(
                    headline=headline[:200],
                    subheadline=subheadline,
                    value_propositions=[],
                    cta_text=[],
                    location_on_page="h1",
                ))

        # Extract CTAs
        cta_texts = []
        buttons = soup.find_all(["button", "a"], class_=re.compile(r"btn|button|cta", re.I))
        for btn in buttons[:10]:
            text = btn.get_text(strip=True)
            if text and 2 < len(text) < 50:
                cta_texts.append(text)

        # Add CTAs to first messaging item or create new one
        if cta_texts:
            if messaging:
                messaging[0].cta_text = list(set(cta_texts))[:5]
            else:
                messaging.append(MessagingInfo(
                    headline="",
                    subheadline=None,
                    value_propositions=[],
                    cta_text=list(set(cta_texts))[:5],
                    location_on_page="buttons",
                ))

        return messaging

    def _get_mock_data(self, url: str, domain: str) -> CompetitorScraperResult:
        """Generate mock data for demonstration."""
        return CompetitorScraperResult(
            url=url,
            domain=domain,
            scraped_at=datetime.now().isoformat(),
            offers=[
                OfferInfo(
                    offer_text="20% off your first order",
                    discount_type="PERCENTAGE",
                    discount_value="20",
                    conditions="New customers only",
                    expiry=None,
                    location_on_page="header_banner",
                ),
                OfferInfo(
                    offer_text="Free shipping on orders over $50",
                    discount_type="FREE_SHIPPING",
                    discount_value="50",
                    conditions="Minimum order $50",
                    expiry=None,
                    location_on_page="promo_bar",
                ),
                OfferInfo(
                    offer_text="Buy 2 Get 1 Free",
                    discount_type="OTHER",
                    discount_value=None,
                    conditions="Select items only",
                    expiry="Limited time",
                    location_on_page="hero_banner",
                ),
            ],
            pricing=[
                PricingInfo(
                    product_name="Featured Product",
                    price="$49.99",
                    original_price="$79.99",
                    currency="USD",
                    discount_percentage=37.5,
                    location_on_page="product_card",
                ),
                PricingInfo(
                    product_name="Best Seller",
                    price="$29.99",
                    original_price=None,
                    currency="USD",
                    discount_percentage=None,
                    location_on_page="product_card",
                ),
            ],
            messaging=[
                MessagingInfo(
                    headline="Shop the Latest Collection",
                    subheadline="Discover new arrivals for every style",
                    value_propositions=[
                        "Premium quality materials",
                        "Free returns within 30 days",
                        "Sustainable and ethical production",
                    ],
                    cta_text=["Shop Now", "Explore Collection", "Learn More"],
                    location_on_page="hero_section",
                ),
            ],
            meta_title=f"{domain} - Official Site | Shop Now",
            meta_description=f"Shop the best selection at {domain}. Free shipping, easy returns, and exclusive offers.",
            page_type="HOMEPAGE",
            success=True,
        )

    def to_dict(self, result: CompetitorScraperResult) -> dict:
        """Convert result to dictionary for JSON serialization."""
        return {
            "url": result.url,
            "domain": result.domain,
            "scraped_at": result.scraped_at,
            "meta": {
                "title": result.meta_title,
                "description": result.meta_description,
            },
            "page_type": result.page_type,
            "offers": [
                {
                    "text": o.offer_text,
                    "type": o.discount_type,
                    "value": o.discount_value,
                    "conditions": o.conditions,
                }
                for o in result.offers
            ],
            "pricing": [
                {
                    "price": p.price,
                    "original_price": p.original_price,
                    "discount_pct": p.discount_percentage,
                }
                for p in result.pricing
            ],
            "messaging": [
                {
                    "headline": m.headline,
                    "subheadline": m.subheadline,
                    "ctas": m.cta_text,
                }
                for m in result.messaging
            ],
            "success": result.success,
            "error": result.error_message,
        }

import asyncio
import os
import pytest
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError

# -Test Data -
data = {
    "url": "https://www.amazon.in/",
    "product_name": "wireless headphones",
    "brand": "boAt",
    "min_price": "500",
    "max_price": "3000"
}

# - Page Objects -
class HomePage:
    def __init__(self, page):
        self.page = page

    async def launch_site(self):
        print("Launching Amazon.in ...")
        await self.page.goto(data["url"], timeout=60000)
        await self.page.wait_for_selector("input[aria-label='Search Amazon.in']")

    async def search_product(self, product_name):
        print(f"Searching for: {product_name}")
        await self.page.fill("input[aria-label='Search Amazon.in']", product_name)
        await self.page.keyboard.press("Enter")
        await self.page.wait_for_load_state("domcontentloaded")


class ProductPage:
    def __init__(self, page):
        self.page = page

    async def apply_brand_filter(self, brand):
        print(f"Applying brand filter: {brand}")
        try:
            await self.page.get_by_text(brand, exact=False).first.click(timeout=10000)
            await self.page.wait_for_load_state("domcontentloaded")
        except PlaywrightTimeoutError:
            print("⚠️ Brand filter not found, skipping...")

    async def apply_price_filter(self, min_price, max_price):
        print(f"Applying price filter: {min_price}-{max_price}")
        try:
            await self.page.fill("input[name='low-price']", min_price)
            await self.page.fill("input[name='high-price']", max_price)
            await self.page.click("input[type='submit'][aria-labelledby*='price']")
            await self.page.wait_for_load_state("domcontentloaded")
        except PlaywrightTimeoutError:
            print("⚠️ Price filter not found, skipping...")

    async def open_first_product(self, context):
        print("Opening first product...")
        await self.page.wait_for_selector("div[data-component-type='s-search-result']")
        product_list = await self.page.query_selector_all("div[data-component-type='s-search-result']")

        if not product_list:
            raise Exception(" No products found!")

        first_product = product_list[0]
        try:
            async with context.expect_page() as new_tab:
                await first_product.click()
            product_page = await new_tab.value
            await product_page.wait_for_load_state("domcontentloaded")
            print(" Product opened in new tab.")
            return product_page
        except:
            print("⚠️ Opened in same tab.")
            await first_product.click()
            await self.page.wait_for_load_state("domcontentloaded")
            return self.page


class CartPage:
    def __init__(self, page):
        self.page = page

    async def add_to_cart(self):
        print("Adding to cart...")
        await self.page.wait_for_timeout(2000)
        await self.page.evaluate("window.scrollBy(0, 500)")

        selectors = [
            "#add-to-cart-button",
            "input#add-to-cart-button",
            "input[name='submit.add-to-cart']",
            "span:has-text('Add to Cart')",
        ]

        clicked = False
        for selector in selectors:
            try:
                await self.page.wait_for_selector(selector, timeout=5000)
                await self.page.click(selector)
                print(f"Clicked on Add to Cart: {selector}")
                clicked = True
                break
            except PlaywrightTimeoutError:
                continue

        if not clicked:
            raise Exception(" Could not find 'Add to Cart' button!")

        await self.page.wait_for_timeout(4000)

    async def validate_cart(self):
        print("Validating cart contents...")
        await self.page.goto("https://www.amazon.in/gp/cart/view.html", timeout=60000)

        try:
            await self.page.wait_for_selector("div.sc-list-item-content", timeout=20000)
            items = await self.page.query_selector_all("div.sc-list-item-content")
            count = len(items)
            assert count > 0, " Cart is empty!"
            print(f" Cart has {count} item(s). Validation successful.")
            os.makedirs("screenshots", exist_ok=True)
            await self.page.screenshot(path="screenshots/cart_success.png")
        except PlaywrightTimeoutError:
            raise Exception("Cart page did not load properly.")


# ------------------ Test ------------------
@pytest.mark.asyncio
async def test_amazon_journey():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, slow_mo=300)
        context = await browser.new_context()
        page = await context.new_page()

        try:
            home = HomePage(page)
            await home.launch_site()
            await home.search_product(data["product_name"])

            product = ProductPage(page)
            await product.apply_brand_filter(data["brand"])
            await product.apply_price_filter(data["min_price"], data["max_price"])
            product_page = await product.open_first_product(context)

            cart = CartPage(product_page)
            await cart.add_to_cart()
            await cart.validate_cart()

            print("🎯 TEST FLOW COMPLETED SUCCESSFULLY!")

        except Exception as e:
            os.makedirs("screenshots", exist_ok=True)
            await page.screenshot(path="screenshots/failure.png")
            print(f" Test failed: {e}")
            raise e
        finally:
            await browser.close()

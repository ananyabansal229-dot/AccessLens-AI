
import asyncio
import ipaddress
import socket

from urllib.parse import urlsplit

from playwright.async_api import async_playwright


# -----------------------------------------
# AccessLens AI - Website Scanner
# -----------------------------------------

MAX_ITEMS = 50
PAGE_TIMEOUT = 20000


# -----------------------------------------
# URL Validation
# -----------------------------------------

def validate_public_url(url: str) -> str:

    try:
        parsed = urlsplit(url)

        if parsed.scheme not in ("http", "https"):
            raise ValueError("Only HTTP and HTTPS URLs are allowed.")

        if not parsed.hostname:
            raise ValueError("A valid website hostname is required.")

        if parsed.username or parsed.password:
            raise ValueError("URLs containing credentials are not allowed.")

        if parsed.port not in (None, 80, 443):
            raise ValueError("Only standard HTTP and HTTPS ports are allowed.")

        hostname = parsed.hostname

        if hostname.lower() == "localhost":
            raise ValueError("Localhost URLs are not allowed.")

        if hostname.lower().endswith(".local"):
            raise ValueError("Local network hostnames are not allowed.")

        # Check IP addresses directly.
        try:
            addresses = [ipaddress.ip_address(hostname)]
        except ValueError:

            # Resolve the hostname.
            records = socket.getaddrinfo(
                hostname,
                None,
                type=socket.SOCK_STREAM
            )

            addresses = [
                ipaddress.ip_address(record[4][0])
                for record in records
            ]

        if not addresses:
            raise ValueError("Website hostname could not be resolved.")

        # Reject private, loopback, reserved and non-global IP addresses.
        for address in addresses:

            if not address.is_global:
                raise ValueError(
                    "Websites resolving to non-public IP addresses are blocked."
                )

        return url

    except ValueError:
        raise

    except (socket.gaierror, OSError):
        raise ValueError("Unable to resolve the website hostname.")


# -----------------------------------------
# Website Scanning Function
# -----------------------------------------

async def scan_website(url: str) -> dict:

    validate_public_url(url)

    async with async_playwright() as playwright:

        browser = await playwright.chromium.launch(
            headless=True
        )

        context = await browser.new_context(
            service_workers="block"
        )

        # Validate every browser network request,
        # including redirects and subresources.
        async def protect_request(route):

            request_url = route.request.url

            if not request_url.startswith(("http://", "https://")):
                await route.abort("blockedbyclient")
                return

            try:
                await asyncio.to_thread(
                    validate_public_url,
                    request_url
                )

                await route.continue_()

            except (ValueError, Exception):
                await route.abort("blockedbyclient")

        await context.route("**/*", protect_request)

        page = await context.new_page()

        page.set_default_timeout(PAGE_TIMEOUT)

        try:

            response = await page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=PAGE_TIMEOUT
            )

            if response is None:
                raise RuntimeError(
                    "Website did not return a valid response."
                )

            if response.status >= 400:
                raise RuntimeError(
                    f"Website returned HTTP status {response.status}."
                )

            # Extract basic website information.
            website_data = await page.evaluate(
                """() => {

                    const description =
                        document.querySelector(
                            'meta[name="description"]'
                        )?.content || "";

                    const headings = Array.from(
                        document.querySelectorAll(
                            "h1, h2, h3, h4, h5, h6"
                        )
                    ).map(element => ({
                        tag: element.tagName.toLowerCase(),
                        text: element.innerText.trim()
                    }));

                    const images = Array.from(
                        document.querySelectorAll("img")
                    ).map(image => ({
                        src: image.currentSrc || image.src,
                        alt: image.getAttribute("alt"),
                        has_alt_attribute:
                            image.hasAttribute("alt")
                    }));

                    const links = Array.from(
                        document.querySelectorAll("a")
                    ).map(link => ({
                        text: link.innerText.trim(),
                        href: link.href
                    }));

                    const forms = Array.from(
                        document.querySelectorAll("form")
                    ).map(form => ({
                        input_count: form.querySelectorAll(
                            "input, select, textarea, button"
                        ).length
                    }));

                    return {
                        title: document.title,
                        description: description,
                        headings: headings,
                        images: images,
                        links: links,
                        forms: forms
                    };
                }"""
            )

            return {
                "success": True,
                "url": url,
                "final_url": page.url,
                "http_status": response.status,
                "page_title": website_data["title"],
                "description": website_data["description"],
                "headings": website_data["headings"][:MAX_ITEMS],
                "images": website_data["images"][:MAX_ITEMS],
                "links": website_data["links"][:MAX_ITEMS],
                "forms": website_data["forms"][:MAX_ITEMS],
                "summary": {
                    "total_headings": len(website_data["headings"]),
                    "total_images": len(website_data["images"]),
                    "total_links": len(website_data["links"]),
                    "total_forms": len(website_data["forms"])
                }
            }

        finally:

            await browser.close()

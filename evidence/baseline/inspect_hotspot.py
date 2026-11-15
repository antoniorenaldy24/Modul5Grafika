from playwright.sync_api import sync_playwright

def inspect():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto('http://localhost:8743/index.html')
        page.wait_for_timeout(3000)
        
        script = """() => {
            const s = document.querySelector('button[slot="hotspot-relief"]');
            return {
                attrs: s.getAttributeNames().map(n => [n, s.getAttribute(n)]),
                style: s.getAttribute('style'),
                opacity: window.getComputedStyle(s).opacity,
                display: window.getComputedStyle(s).display
            };
        }"""
        res1 = page.evaluate(script)
        print("Front (initial):", res1)
        
        page.evaluate("() => { document.querySelector('model-viewer').cameraOrbit = '215deg 75deg 1.2m'; }")
        page.wait_for_timeout(1000)
        res2 = page.evaluate(script)
        print("Back (215deg):", res2)
        browser.close()

if __name__ == '__main__':
    inspect()

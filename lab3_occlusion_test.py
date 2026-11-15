"""Lab 3.2 — Empirical Hotspot Occlusion Test.

Tests model-viewer's occlusion culling behavior across various camera azimuths
(front 35 deg, side 90 deg, back 180 deg, diagonal back 215 deg, side 270 deg)
and logs computed opacity, data-visible attribute, and display status.
"""
from playwright.sync_api import sync_playwright

ORBITS = [
    ("front_default_35deg", "35deg 75deg 1.2m"),
    ("side_right_90deg", "90deg 75deg 1.2m"),
    ("back_straight_180deg", "180deg 75deg 1.2m"),
    ("back_diagonal_215deg", "215deg 75deg 1.2m"),
    ("side_left_270deg", "270deg 75deg 1.2m"),
]

def main():
    print("=== Lab 3.2: Hotspot Occlusion Culling Empirical Test ===")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto("http://localhost:8743/index.html")
        page.wait_for_timeout(3000)

        for name, orbit in ORBITS:
            page.evaluate(f"() => {{ document.querySelector('model-viewer').cameraOrbit = '{orbit}'; }}")
            page.wait_for_timeout(1000)

            state = page.evaluate("""() => {
                const buttons = Array.from(document.querySelectorAll('.hotspot'));
                return buttons.map(b => ({
                    slot: b.slot,
                    visibleAttr: b.hasAttribute('data-visible'),
                    opacity: window.getComputedStyle(b).opacity,
                    display: window.getComputedStyle(b).display
                }));
            }""")
            print(f"\n--- Camera Orbit: {name} ({orbit}) ---")
            for item in state:
                status = "VISIBLE (1.0)" if float(item['opacity']) > 0.5 else "OCCLUDED (0.25)"
                print(f"  {item['slot']:16}: {status} (opacity={item['opacity']}, data-visible={item['visibleAttr']})")

        browser.close()
    print("\n[ok] Occlusion test sweep completed.")

if __name__ == "__main__":
    main()

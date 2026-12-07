"""Render the real PULSO pages from a running HTTP server with Playwright."""
import argparse
import asyncio
from pathlib import Path

from playwright.async_api import async_playwright, expect

ROOT = Path(__file__).resolve().parents[1]


async def render(base_url, output, executable, static_site):
    output.mkdir(parents=True, exist_ok=True)
    errors = []
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(executable_path=executable)
        page = await browser.new_page(viewport={'width': 1440, 'height': 1000}, reduced_motion='reduce')
        page.on('pageerror', lambda error: errors.append(str(error)))

        await page.goto(base_url)
        await expect(page.locator('#kpi-cpa')).not_to_have_text('—')
        await expect(page.locator('#api-indicator')).to_contain_text('Demo estática' if static_site else 'API local')
        await expect(page.locator('#source-label')).to_contain_text('DATOS SINTÉTICOS')
        await page.evaluate('document.fonts.ready')
        await page.screenshot(style='.toast { visibility: hidden }', path=output / 'dashboard.png', full_page=True)

        async with page.expect_download() as download:
            await page.locator('#export-button').click()
        assert (await download.value).suggested_filename.endswith('.csv')

        await page.locator('[data-experiment="EXP-103"]').click()
        await expect(page.locator('#experiment-select')).to_have_value('EXP-103')
        await expect(page.locator('.lift-number')).to_have_text('+25.5%')
        await expect(page.locator('[data-view="experiments"]')).to_have_attribute('aria-current', 'page')
        await expect(page.locator('#section-title')).to_be_focused()
        await page.screenshot(style='.toast { visibility: hidden }', path=output / 'experiments.png', full_page=True)

        await page.locator('[data-view="studio"]').click()
        await page.locator('#market-select').select_option('PT-BR')
        await expect(page.locator('#preview-market')).to_have_text('PT-BR')
        await page.locator('#variant-select').select_option('A')
        await expect(page.locator('#landing-link')).to_have_attribute('href', 'landing.html?market=PT-BR&variant=A')
        await page.locator('#variant-select').select_option('B')
        await page.locator('#generate-brief').click()
        await expect(page.locator('#brief-result')).to_contain_text('RULES ENGINE')
        await page.screenshot(style='.toast { visibility: hidden }', path=output / 'studio.png', full_page=True)

        await page.locator('[data-view="localization"]').click()
        await expect(page.locator('.locale-card')).to_have_count(3)
        await page.screenshot(style='.toast { visibility: hidden }', path=output / 'localization.png', full_page=True)

        await page.locator('[data-view="operations"]').click()
        await page.locator('#preview-alerts').click()
        await expect(page.locator('#alert-preview')).to_contain_text('Slack')
        if static_site:
            await expect(page.locator('#import-csv')).to_be_disabled()
            await page.locator('#decision-note').fill('Revisión de la demo de portafolio')
            await page.locator('#record-review').click()
            await expect(page.locator('#review-result')).to_contain_text('guardada en este navegador')
            await expect(page.locator('.audit-row')).to_have_count(1)
        else:
            await expect(page.locator('#import-csv')).to_be_enabled()

        await page.set_viewport_size({'width': 390, 'height': 844})
        await page.locator('#mobile-menu').click()
        await expect(page.locator('#mobile-menu')).to_have_attribute('aria-expanded', 'true')
        await page.keyboard.press('Escape')
        await expect(page.locator('#mobile-menu')).to_be_focused()
        await page.locator('#mobile-menu').click()
        await page.locator('[data-view="overview"]').click()
        await expect(page.locator('#section-title')).to_have_text('Visión general')
        await page.locator('#market-select').select_option('ALL')
        await expect(page.locator('#market-select')).to_be_enabled()
        assert await page.evaluate('document.documentElement.scrollWidth === innerWidth')
        await page.screenshot(style='.toast { visibility: hidden }', path=output / 'mobile.png', full_page=True)

        await page.set_viewport_size({'width': 1440, 'height': 960})
        await page.goto(f'{base_url.rstrip("/")}/landing.html?market=PT-BR&variant=B')
        await expect(page.locator('html')).to_have_attribute('lang', 'pt-BR')
        await expect(page.locator('#landing-cta')).to_have_text('Conhecer a plataforma ↗')
        await page.screenshot(style='.toast { visibility: hidden }', path=output / 'landing.png', full_page=True)
        await page.locator('#landing-cta').click()
        await expect(page.get_by_role('dialog')).to_be_visible()
        await page.keyboard.press('Escape')
        await expect(page.get_by_role('dialog')).to_be_hidden()
        await expect(page.locator('#landing-cta')).to_be_focused()

        for width in (320, 390, 768):
            await page.set_viewport_size({'width': width, 'height': 844})
            assert await page.evaluate('document.documentElement.scrollWidth === innerWidth')
        await browser.close()

    assert not errors, errors
    print(f'Browser checks passed. Captures written to {output}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default='http://127.0.0.1:8765/')
    parser.add_argument('--output', type=Path, default=ROOT / 'docs' / 'screenshots')
    parser.add_argument('--chromium', help='Path to a preinstalled Chromium executable')
    parser.add_argument('--static', action='store_true', help='Expect the static demo rather than the local API')
    args = parser.parse_args()
    asyncio.run(render(args.url, args.output, args.chromium, args.static))

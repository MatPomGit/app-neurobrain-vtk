"""Real Chromium/Trame smoke test using only generated synthetic NIfTI data."""
import os
import subprocess
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from io import BytesIO

import nibabel as nib
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]


def phantom(root):
    shape = (24, 24, 24)
    xyz = np.indices(shape)
    data = np.sum(xyz, axis=0).astype(np.float32)
    labels = np.zeros(shape, dtype=np.uint16)
    labels[5:12, 6:18, 6:18] = 17
    labels[13:19, 6:18, 6:18] = 2024
    paths = [root / "image.nii.gz", root / "mask.nii.gz"]
    for path, array in zip(paths, (data, labels)):
        img = nib.Nifti1Image(array, np.eye(4))
        img.header.set_xyzt_units("mm")
        nib.save(img, path)
    return paths


def wait_server(process, url):
    deadline = time.monotonic() + 35
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError("Trame exited before startup")
        try:
            with urlopen(url, timeout=1) as reply:
                if reply.status == 200:
                    return
        except OSError:
            time.sleep(.2)
    raise RuntimeError("Trame startup timeout")


def main():
    with TemporaryDirectory(prefix="neurobrain-smoke-") as work:
        root = Path(work)
        source, mask = phantom(root)
        env = dict(os.environ, NEUROBRAIN_DATA_ROOT=work, PYTHONUNBUFFERED="1")
        command = [sys.executable, "-c", "from app import main; main(open_browser=False)"]
        server = subprocess.Popen(command, cwd=ROOT / "src/web", env=env)
        url = "http://127.0.0.1:8080/"
        try:
            wait_server(server, url)
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(headless=True, args=[
                    "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
                try:
                    page = browser.new_page(viewport={"width": 1440, "height": 1100})
                    page.set_default_timeout(30_000)
                    page.goto(url)
                    page.get_by_role("button", name="Otwórz demo syntetyczne").click()
                    expect(page.get_by_text("Demo: 2 etykiety.", exact=True)).to_be_visible(timeout=60_000)
                    expect(page.get_by_text("Syntetyczny fantom geometryczny.", exact=False)).to_be_visible()
                    expect(page.locator('img[src^="data:image/png;base64,"]')).to_have_count(3)
                    page.get_by_role("button", name="Wyczyść sesję").click()
                    expect(page.get_by_text("Sesja wyczyszczona", exact=True)).to_be_visible()
                    page.get_by_label("Lokalna ścieżka MRI", exact=False).fill(str(source))
                    page.get_by_label("Opcjonalna maska NIfTI", exact=False).fill(str(mask))
                    page.get_by_label("Maska z etykietami FreeSurfer aseg/aparc").check()
                    page.get_by_role("button", name="Import / segmentacja").click()
                    expect(page.get_by_text("Gotowe: 2 etykiet", exact=False)).to_be_visible(timeout=60_000)
                    expect(page.get_by_text("Hipokamp", exact=False).first).to_be_visible()
                    expect(page.locator('img[src^="data:image/png;base64,"]')).to_have_count(3)
                    page.wait_for_function("""() => [...document.querySelectorAll('img[src^="data:image/png;base64,"]')].every(i => i.complete && i.naturalWidth > 0)""")
                    expect(page.get_by_text("Zakręt przedśrodkowy", exact=False).first).to_be_visible()
                    search = page.get_by_label("Szukaj struktury PL/EN lub ID").and_(page.locator("input"))
                    search.fill("2024")
                    expect(page.get_by_text("Hipokamp", exact=False).first).not_to_be_visible()
                    expect(page.get_by_text("Zakręt przedśrodkowy", exact=False).first).to_be_visible()
                    search.fill("")
                    expect(page.get_by_text("Hipokamp", exact=False).first).to_be_visible()
                    right = page.locator("details").filter(has=page.get_by_text("Prawa", exact=True))
                    right.get_by_role("button", name="Izoluj grupę", exact=True).click()
                    expect(page.get_by_label("Hipokamp", exact=False).and_(page.locator("input[type=checkbox]"))).not_to_be_checked()
                    expect(page.get_by_label("Zakręt przedśrodkowy", exact=False).and_(page.locator("input[type=checkbox]"))).to_be_checked()
                    right.get_by_role("button", name="Przełącz grupę", exact=True).click()
                    expect(page.get_by_label("Zakręt przedśrodkowy", exact=False).and_(page.locator("input[type=checkbox]"))).not_to_be_checked()
                    page.get_by_role("button", name="Wszystkie", exact=True).click()
                    expect(page.get_by_label("Hipokamp", exact=False).and_(page.locator("input[type=checkbox]"))).to_be_checked()
                    canvas = page.locator("canvas").first
                    expect(canvas).to_be_visible()
                    page.get_by_role("button", name="Reset widoku").click()
                    # Screenshot stays in RAM; reject a uniform/empty canvas.
                    deadline = time.monotonic() + 15
                    while True:
                        rgb = np.asarray(Image.open(BytesIO(canvas.screenshot())).convert("RGB"))
                        if np.max(np.ptp(rgb, axis=(0, 1))) > 20:
                            break
                        if time.monotonic() >= deadline:
                            raise AssertionError("VTK canvas has no visible geometry")
                        page.wait_for_timeout(250)
                    page.get_by_role("button", name="Wyczyść sesję").click()
                    expect(page.get_by_text("Sesja wyczyszczona")).to_be_visible()
                    expect(page.locator('img[src^="data:image/png;base64,"]')).to_have_count(0)
                    print("BROWSER_SMOKE_PASS: synthetic phantom, 3 MPR, VTK canvas, clear session")
                finally:
                    browser.close()
        finally:
            server.terminate()
            try:
                server.wait(timeout=10)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()


if __name__ == "__main__":
    main()

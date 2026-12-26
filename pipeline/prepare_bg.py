from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter

def main():
    src = Path("assets/galaxy_raw.jpg")
    out = Path("assets/bg_galaxy.jpg")
    img = Image.open(src).convert("RGB")
    w, h = img.size

    # Cắt bỏ thanh trạng thái phía trên (~10%) và nút X/loa/chấm tròn phía dưới (~13%)
    crop_top = int(h * 0.10)
    crop_bottom = int(h * 0.87)
    img = img.crop((0, crop_top, w, crop_bottom))

    # Xoay 90 độ sang ngang để hợp khung 16:9
    img = img.rotate(90, expand=True)
    rw, rh = img.size

    # Crop giữa theo tỉ lệ 16:9
    target_ratio = 16 / 9
    if rw / rh > target_ratio:
        new_w = int(rh * target_ratio)
        left = (rw - new_w) // 2
        img = img.crop((left, 0, left + new_w, rh))
    else:
        new_h = int(rw / target_ratio)
        top = (rh - new_h) // 2
        img = img.crop((0, top, rw, top + new_h))

    img = img.resize((1280, 720), Image.Resampling.LANCZOS)

    # Hạ độ sáng/tương phản nhẹ để vùng lõi trắng không lóa chữ + blur mịn
    img = ImageEnhance.Brightness(img).enhance(0.62)
    img = ImageEnhance.Contrast(img).enhance(1.12)
    img = img.filter(ImageFilter.GaussianBlur(radius=3.5))

    # Tạo lớp vignette tối nhẹ ở 4 góc
    import math
    vignette = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    px = vignette.load()
    cx, cy = 640.0, 360.0
    max_d = math.hypot(cx, cy)
    for y in range(0, 720, 2):
        for x in range(0, 1280, 2):
            d = math.hypot(x - cx, y - cy) / max_d
            alpha = int(min(185, max(0, (d - 0.35) / 0.65) ** 1.6 * 185))
            c = (5, 8, 17, alpha)
            px[x, y] = c
            if x + 1 < 1280: px[x + 1, y] = c
            if y + 1 < 720: px[x, y + 1] = c
            if x + 1 < 1280 and y + 1 < 720: px[x + 1, y + 1] = c

    out_img = Image.alpha_composite(img.convert("RGBA"), vignette).convert("RGB")
    out_img.save(str(out), quality=92)
    print(f"Saved processed background: {out} ({out_img.size})")

if __name__ == "__main__":
    main()

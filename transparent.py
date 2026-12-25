"""يشيل الخلفيات البنية/البيج ويترك النص الأبيض بس"""
import numpy as np
from PIL import Image

BROWN = np.array([105, 89, 73], float)


def strip_bg(img):
    a = np.array(img.convert("RGBA"), float)
    v = 255 - BROWN
    t = ((a[..., :3] - BROWN) @ v) / (v @ v)  # 0 = بني ، 1 = أبيض
    alpha = a[..., 3] * np.clip((t - 0.78) / 0.17, 0, 1)
    out = np.full(a.shape, 255.0)
    out[..., 3] = alpha
    return Image.fromarray(out.round().astype(np.uint8), "RGBA")

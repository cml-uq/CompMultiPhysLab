"""Build the site's logo, icons, social card and homepage animation from the group's simulations.

The artwork is drawn by py/logo/render_logos.py (imported from --logo-dir), from the
simulation results that py/logo/logo_runs.py writes to py/logo/output/:

  badge    The D2Q9 stencil inside the Hysing et al. (2009) Case 2 rising bubble at t = 3 s,
           liquid coloured by velocity magnitude, in a round badge ("A2 stencil badge").
  favicon  The bubble cap with the stencil ("A favicon"), for the smallest icons.
  letters  The letters CML as liquid relaxing under surface tension ("B letters"): a looping
           melt-and-reform animation and its first frame as a still image.

    python tools/logo/make_brand.py --logo-dir <path-to>/py/logo

Writes, under the site folder (--site, default: this repository):
    assets/brand/badge-light.png, badge-dark.png    logo (resized by Hugo, brand/mark.html)
    assets/brand/letters.mp4, letters.png           homepage hero (home/hero-art.html)
    static/brand/*.png, favicon.ico, site.webmanifest, and root copies of the icons
    static/img/social-card.png                      default link-preview image
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import Circle, PathPatch  # noqa: E402
from PIL import Image  # noqa: E402
from scipy.ndimage import gaussian_filter, zoom  # noqa: E402

NAME = 'Computational Multiphysics Laboratory'
SHORT = 'CML'
AFFIL = ('School of Mechanical and Mining Engineering', 'The University of Queensland')


def load_renderer(logo_dir):
    sys.path.insert(0, str(Path(logo_dir).resolve()))
    import render_logos as R
    return R


# ------------------------------------------------------------------ badge and favicon

def draw_badge(R, ax, b, ring):
    """The A2 badge without its caption: velocity-coloured liquid in a disc, gas in white."""
    path, im = R.bubble_mark(ax, b, field_on='liquid')
    v = path.vertices
    cx, cy = 0.5, 0.5 * (v[:, 1].min() + v[:, 1].max())
    radius = 0.47
    disc = Circle((cx, cy), radius, transform=ax.transData, facecolor='none', edgecolor='none')
    ax.add_patch(disc)
    im.set_clip_path(disc)
    fill = ax.add_patch(PathPatch(path, facecolor=R.PAPER, edgecolor='none', zorder=2))
    fill.set_clip_path(disc)
    # Line widths as in the A2 draft (badge 3.31 in wide), scaled with the badge's size here.
    k = ax.get_position().width * ax.figure.get_figwidth() / 3.31
    lw = 2.5 * k
    ax.add_patch(Circle((cx, cy), radius, facecolor='none', edgecolor=ring, lw=lw, zorder=4))
    R.stencil(ax, R.stencil_centre(b), 0.07, R.PURPLE, 2.4 * k, 0.013)
    pad = 0.01 + lw / 72 / (ax.get_position().width * ax.figure.get_figwidth())
    ax.set_xlim(cx - radius - pad, cx + radius + pad)
    ax.set_ylim(cy - radius - pad, cy + radius + pad)
    ax.set_aspect('equal')
    ax.axis('off')


def badge_image(R, b, px, ring, background=None, scale=1.0):
    """Badge as a px x px RGBA image; optional square background, badge scaled to `scale`."""
    size = 3.3
    fig = plt.figure(figsize=(size, size), dpi=px / size)
    if background:
        fig.patch.set_facecolor(background)
    m = (1 - scale) / 2
    ax = fig.add_axes((m, m, scale, scale))
    draw_badge(R, ax, b, ring)
    with tempfile.NamedTemporaryFile(suffix='.png') as tmp:
        fig.savefig(tmp.name, dpi=px / size, transparent=background is None)
        plt.close(fig)
        return Image.open(tmp.name).convert('RGBA').copy()


def favicon_image(R, b, px):
    """The A favicon (bubble cap with stencil) at px x px, transparent."""
    fig = plt.figure(figsize=(1, 1), dpi=px, facecolor='none')
    ax = fig.add_axes((0, 0, 1, 1))
    path, _ = R.bubble_mark(ax, b)
    v = path.vertices
    span = max(np.ptp(v[:, 0]), np.ptp(v[:, 1])) / 2 + 0.01
    mx, my = v[:, 0].mean(), (v[:, 1].max() + v[:, 1].min()) / 2
    ax.set_xlim(mx - span, mx + span)
    ax.set_ylim(my - span, my + span)
    ax.axis('off')
    R.stencil(ax, R.stencil_centre(b), 0.08, R.PAPER, 1.4 * px / 128, 0.016)
    with tempfile.NamedTemporaryFile(suffix='.png') as tmp:
        fig.savefig(tmp.name, dpi=px, transparent=True)
        plt.close(fig)
        return Image.open(tmp.name).convert('RGBA').copy()


def write_icons(R, b, site):
    assets = site / 'assets/brand'
    brand = site / 'static/brand'
    assets.mkdir(parents=True, exist_ok=True)
    brand.mkdir(parents=True, exist_ok=True)
    badge_image(R, b, 1024, R.PURPLE).save(assets / 'badge-light.png', optimize=True)
    badge_image(R, b, 1024, '#F4F3F6').save(assets / 'badge-dark.png', optimize=True)
    badge_image(R, b, 512, R.PURPLE).save(brand / 'badge-512.png', optimize=True)
    for px, name in ((180, 'apple-touch-icon.png'), (192, 'android-chrome-192x192.png'),
                     (512, 'android-chrome-512x512.png')):
        badge_image(R, b, px, R.PURPLE, background='#ffffff', scale=0.9).convert('RGB').save(brand / name)
    badge_image(R, b, 512, R.PURPLE, background='#ffffff', scale=0.72).convert('RGB').save(
        brand / 'maskable-icon-512x512.png')
    fav = {px: favicon_image(R, b, px) for px in (16, 32, 48)}
    fav[16].save(brand / 'favicon-16x16.png')
    fav[32].save(brand / 'favicon-32x32.png')
    fav[48].save(brand / 'favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)], append_images=[fav[16], fav[32]])

    manifest = {
        'name': NAME, 'short_name': SHORT, 'description': f'{NAME} ({SHORT}), {AFFIL[1]}',
        'start_url': '../', 'scope': '../',  # relative to /brand/, so a sub-path deployment works
        'icons': [
            {'src': 'android-chrome-192x192.png', 'sizes': '192x192', 'type': 'image/png', 'purpose': 'any'},
            {'src': 'android-chrome-512x512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any'},
            {'src': 'maskable-icon-512x512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'},
        ],
        'theme_color': R.PURPLE, 'background_color': '#ffffff', 'display': 'standalone',
    }
    (brand / 'site.webmanifest').write_text(json.dumps(manifest, indent=2) + '\n')
    # Root copies replace the Congo theme's default icons (browsers ask for /favicon.ico).
    for name in ('favicon.ico', 'favicon-16x16.png', 'favicon-32x32.png', 'apple-touch-icon.png',
                 'android-chrome-192x192.png', 'android-chrome-512x512.png'):
        shutil.copyfile(brand / name, site / 'static' / name)
    root = (brand / 'site.webmanifest').read_text().replace('"src": "', '"src": "brand/')
    (site / 'static/site.webmanifest').write_text(root.replace('"../"', '"./"'))


def write_social_card(R, b, path):
    w, h = 1200, 630
    fig = plt.figure(figsize=(w / 100, h / 100), dpi=100, facecolor=R.PAPER)
    ax = fig.add_axes((60 / w, 75 / h, 480 / w, 480 / h))
    draw_badge(R, ax, b, R.PURPLE)
    fig.text(590 / w, 1 - 230 / h, SHORT, fontsize=84, fontweight='bold', color=R.INK, va='baseline')
    fig.text(593 / w, 1 - 300 / h, NAME, fontsize=21, color=R.INK, va='baseline')
    fig.text(593 / w, 1 - 370 / h, AFFIL[0], fontsize=17, color='#524E5C', va='baseline')
    fig.text(593 / w, 1 - 402 / h, AFFIL[1], fontsize=17, color='#524E5C', va='baseline')
    fig.text(593 / w, 1 - 540 / h, 'Logo: D2Q9 lattice in a rising bubble, phase-field lattice Boltzmann simulation',
             fontsize=11, color='#706C7B', va='baseline', style='italic')
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=100)
    plt.close(fig)


# ------------------------------------------------------------------ letters animation

def letters_frame(R, ax, field, grad, cmap):
    f = gaussian_filter(zoom(field.astype(float), 3, order=3), 1.0)
    x, y = np.arange(f.shape[0]), np.arange(f.shape[1])
    im = ax.imshow(grad.T, origin='lower', cmap=cmap, extent=[0, f.shape[0], 0, f.shape[1]], aspect='equal')
    patch = PathPatch(R.contour_path(f, 0.5, x, y), facecolor='none', edgecolor='none')
    ax.add_patch(patch)
    im.set_clip_path(patch)


def write_letters(R, logo_dir, site, fps=15, hold=(14, 10)):
    d = np.load(Path(logo_dir) / 'output/letters.npz')
    frames = list(d['frames'].astype(np.float32))
    sequence = [frames[0]] * hold[0] + frames + [frames[-1]] * hold[1] + frames[-2:0:-1]
    nx, ny = frames[0].shape
    W, H = 3 * nx, 3 * ny
    # Crop to the letters over the whole animation, with a margin.
    occupied = np.any(np.stack(frames) > 0.5, axis=0)
    xs, ys = np.flatnonzero(occupied.any(axis=1)), np.flatnonzero(occupied.any(axis=0))
    m = 6
    x0, x1 = 3 * max(xs[0] - m, 0), 3 * min(xs[-1] + m, nx)
    y0, y1 = 3 * max(ys[0] - m, 0), 3 * min(ys[-1] + m, ny)
    grad = np.linspace(0, 1, H)[None, :].repeat(W, axis=0)
    cmap = LinearSegmentedColormap.from_list('g', [R.PURPLE, '#7A4FA8', R.TEAL])
    px_w = 960
    px_h = int(round(px_w * (y1 - y0) / (x1 - x0) / 2)) * 2
    fig = plt.figure(figsize=(px_w / 100, px_h / 100), dpi=100, facecolor='white')
    ax = fig.add_axes((0, 0, 1, 1))
    out = site / 'assets/brand'
    with tempfile.TemporaryDirectory() as tmp:
        for i, f in enumerate(sequence):
            ax.clear()
            ax.set_facecolor('white')
            letters_frame(R, ax, f, grad, cmap)
            ax.set_xlim(x0, x1)
            ax.set_ylim(y0, y1)
            ax.axis('off')
            fig.savefig(f'{tmp}/f{i:04d}.png', dpi=100, facecolor='white')
            if i == 0:
                shutil.copyfile(f'{tmp}/f0000.png', out / 'letters.png')
        plt.close(fig)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', f'{tmp}/f%04d.png',
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '24', '-preset', 'slow',
                        '-movflags', '+faststart', '-an', str(out / 'letters.mp4')], check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--logo-dir', required=True, help='py/logo folder (render_logos.py and output/)')
    ap.add_argument('--site', default=str(Path(__file__).resolve().parents[2]), help='site root folder')
    ap.add_argument('--nx', type=int, default=128, help='bubble resolution (output/bubble_nx<NX>.npz)')
    args = ap.parse_args()
    site = Path(args.site)
    R = load_renderer(args.logo_dir)
    R.OUT = Path(args.logo_dir).resolve() / 'output'
    b = R.bubble_data(args.nx)
    write_icons(R, b, site)
    write_social_card(R, b, site / 'static/img/social-card.png')
    write_letters(R, args.logo_dir, site)
    print('wrote brand assets under', site)


if __name__ == '__main__':
    main()

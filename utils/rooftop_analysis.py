"""
Rooftop analysis with classical OpenCV (no deep-learning model).

Pipeline
--------
1. Edge-preserving smoothing (bilateral filter) so concrete texture and stains
   stop looking like edges.
2. Colour clustering (k-means in CIE Lab). The cluster that dominates the
   centre of the image is taken as the main roof material; clusters with a
   similar colour are merged into it (stains, patches, faded paint).
3. Roof footprint: the main connected roof region, with holes filled.
4. Obstacles: anything inside the footprint that is not roof material
   (skylights, water tanks, stair rooms, AC units, deep shadows).
5. Usable area: roof surface minus an edge setback and a safety gap around
   every obstacle, with slivers too thin for a panel removed.
6. Panel layout: real-size modules packed on a grid aligned with the roof's
   main direction, so capacity comes from a panel count rather than a guess.

Everything that depends on size uses metres via "m_per_px" (ground
resolution of the image), so results scale correctly with the image.
"""

from dataclasses import dataclass, field
import math

import cv2
import numpy as np

# Longest side the analysis runs at. Larger images are downscaled first,
# which keeps the analysis fast and the results stable.
MAX_SIDE = 1200

# Weights applied to (L, a, b) before clustering. Chroma is boosted a little
# so that brown stains or green moss separate from grey concrete.
LAB_WEIGHTS = np.array([1.0, 1.6, 1.6], dtype=np.float32)

# Overlay colours (RGB)
COLOR_USABLE = (52, 211, 153)
COLOR_OBSTACLE = (239, 68, 68)
COLOR_RESTRICTED = (250, 204, 21)
COLOR_OUTLINE = (56, 189, 248)
COLOR_PANEL = (30, 64, 175)


@dataclass
class RooftopResult:
    overlay: np.ndarray            # RGB image: zones + panel layout
    zone_map: np.ndarray           # RGB image: clean colour-coded zones
    footprint_m2: float            # whole roof outline
    roof_surface_m2: float         # open roof material inside the outline
    obstacle_m2: float             # skylights, tanks, structures, shadows
    usable_m2: float               # after setbacks and obstacle gaps
    obstacle_count: int
    panel_count: int
    capacity_kwp: float
    panel_area_m2: float           # area actually covered by panels
    roof_angle_deg: float          # angle of the roof's main edge in the image
    m_per_px: float                # ground resolution used (original image)
    notes: list = field(default_factory=list)


# ---------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------

def zoom_to_m_per_px(zoom, latitude, device_pixel_ratio=1.0):
    """Ground resolution of a Web-Mercator map tile (Google/Bing/OSM)."""
    return (156543.03392 * math.cos(math.radians(latitude))
            / (2 ** zoom) / device_pixel_ratio)


def _centre_weights(h, w):
    """Gaussian weight map that favours the middle of the image."""
    ys = np.linspace(-1, 1, h, dtype=np.float32)[:, None]
    xs = np.linspace(-1, 1, w, dtype=np.float32)[None, :]
    return np.exp(-(xs ** 2 + ys ** 2) / (2 * 0.45 ** 2))


def _ellipse(radius_px):
    r = max(1, int(round(radius_px)))
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def _remove_small(mask, min_px):
    """Drop connected components smaller than "min_px" pixels."""
    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    keep = np.zeros(n, dtype=bool)
    keep[1:] = stats[1:, cv2.CC_STAT_AREA] >= min_px
    return np.where(keep[labels], 255, 0).astype(np.uint8)


def _fill_holes(mask):
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL,
                                   cv2.CHAIN_APPROX_SIMPLE)
    filled = np.zeros_like(mask)
    cv2.drawContours(filled, contours, -1, 255, thickness=cv2.FILLED)
    return filled


# ---------------------------------------------------------------------
# 1-3. Roof material and footprint
# ---------------------------------------------------------------------

def _segment_roof(bgr, mpp, k=6, merge_dist=22.0):
    """Returns (roof material mask, roof footprint mask, Lab image)."""
    h, w = bgr.shape[:2]

    smooth = cv2.bilateralFilter(bgr, d=9, sigmaColor=40, sigmaSpace=9)
    lab = cv2.cvtColor(smooth, cv2.COLOR_BGR2LAB).astype(np.float32)
    feats = lab.reshape(-1, 3) * LAB_WEIGHTS

    # k-means on a fixed random sample (fast, deterministic), then assign all
    rng = np.random.default_rng(0)
    n = feats.shape[0]
    sample = feats[rng.choice(n, size=min(n, 40000), replace=False)]
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.5)
    cv2.setRNGSeed(0)
    _, _, centers = cv2.kmeans(sample, k, None, criteria, 3,
                               cv2.KMEANS_PP_CENTERS)
    dists = ((feats[:, None, :] - centers[None, :, :]) ** 2).sum(-1)
    labels = dists.argmin(1).reshape(h, w)

    # Main roof material = cluster with the most centre-weighted pixels
    weights = _centre_weights(h, w)
    scores = np.array([weights[labels == i].sum() for i in range(k)])
    main = int(scores.argmax())
    cd = np.sqrt(((centers - centers[main]) ** 2).sum(1))

    # Roof material = main cluster plus clusters with a similar colour
    material = np.isin(labels, np.where(cd <= merge_dist)[0])
    material = material.astype(np.uint8) * 255
    material = cv2.morphologyEx(material, cv2.MORPH_OPEN, _ellipse(0.15 / mpp))

    # Footprint: bridge thin parapets/joints, keep the main component
    bridged = cv2.morphologyEx(material, cv2.MORPH_CLOSE, _ellipse(0.6 / mpp))
    n_c, comp, stats, _ = cv2.connectedComponentsWithStats(bridged, 8)
    if n_c <= 1:
        return material, np.zeros_like(material), lab
    comp_scores = [weights[comp == i].sum() for i in range(1, n_c)]
    best = 1 + int(np.argmax(comp_scores))
    main_area = stats[best, cv2.CC_STAT_AREA]
    keep = [best] + [i for i in range(1, n_c)
                     if i != best and stats[i, cv2.CC_STAT_AREA] >= 0.25 * main_area]
    footprint = np.isin(comp, keep).astype(np.uint8) * 255
    footprint = _fill_holes(footprint)
    footprint = cv2.morphologyEx(footprint, cv2.MORPH_OPEN, _ellipse(0.3 / mpp))

    surface = cv2.bitwise_and(material, footprint)
    return surface, footprint, lab


# ---------------------------------------------------------------------
# 4. Obstacles vs. stains
# ---------------------------------------------------------------------

# A candidate is a real obstacle if it is very different from the roof
# (skylights, deep shadows, white tanks) or if it has sharp edges
# (structures). Soft-edged, similar-coloured patches are stains or
# weathering and stay usable.
STRONG_CONTRAST = 45.0   # weighted Lab distance
MIN_CONTRAST = 15.0
SHARP_EDGE = 20.0        # 75th percentile gradient along the boundary


def _classify_obstacles(candidates, surface, lab, bgr):
    """Keep only the candidates that are real obstacles."""
    obstacles = np.zeros_like(candidates)
    if not candidates.any() or not surface.any():
        return candidates

    ref = np.median(lab[surface > 0], axis=0)
    gray = cv2.cvtColor(cv2.GaussianBlur(bgr, (3, 3), 0),
                        cv2.COLOR_BGR2GRAY).astype(np.float32)
    mag = cv2.magnitude(cv2.Scharr(gray, cv2.CV_32F, 1, 0),
                        cv2.Scharr(gray, cv2.CV_32F, 0, 1)) / 16.0
    ring = cv2.morphologyEx(candidates, cv2.MORPH_GRADIENT,
                            np.ones((3, 3), np.uint8))

    n, labels, stats, _ = cv2.connectedComponentsWithStats(candidates, 8)
    for i in range(1, n):
        x, y, w, h = stats[i, :4]
        sl = (slice(max(0, y - 1), y + h + 1), slice(max(0, x - 1), x + w + 1))
        comp = labels[sl] == i
        contrast = float(np.linalg.norm(
            (np.median(lab[sl][comp], axis=0) - ref) * LAB_WEIGHTS))
        edge_px = mag[sl][(ring[sl] > 0) & cv2.dilate(
            comp.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)]
        edge = float(np.percentile(edge_px, 75)) if edge_px.size else 0.0
        if contrast >= MIN_CONTRAST and (contrast >= STRONG_CONTRAST
                                         or edge >= SHARP_EDGE):
            obstacles[sl][comp] = 255
    return obstacles


# ---------------------------------------------------------------------
# 6. Panel layout
# ---------------------------------------------------------------------

def _roof_angle(footprint):
    contours, _ = cv2.findContours(footprint, cv2.RETR_EXTERNAL,
                                   cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return 0.0
    cnt = max(contours, key=cv2.contourArea)
    (_, _), (rw, rh), ang = cv2.minAreaRect(cnt)
    if rw < rh:
        ang += 90.0
    # Normalise to (-45, 45] so we rotate the smallest amount
    ang = ((ang + 45.0) % 90.0) - 45.0
    return float(ang)


def _pack_panels(usable, angle_deg, pw_px, ph_px, row_gap_px, fill=0.97):
    """Grid-pack panels into "usable". Returns list of 4-point polygons."""
    h, w = usable.shape
    centre = (w / 2.0, h / 2.0)
    diag = int(math.ceil(math.hypot(w, h)))
    M = cv2.getRotationMatrix2D(centre, angle_deg, 1.0)
    M[0, 2] += (diag - w) / 2.0
    M[1, 2] += (diag - h) / 2.0
    rot = cv2.warpAffine(usable, M, (diag, diag), flags=cv2.INTER_NEAREST,
                         borderValue=0)
    integ = cv2.integral((rot > 0).astype(np.uint8))
    Minv = cv2.invertAffineTransform(M)

    best = []
    for cw, ch in ((pw_px, ph_px), (ph_px, pw_px)):
        cw_i, ch_i = int(round(cw)), int(round(ch))
        if cw_i < 2 or ch_i < 2:
            continue
        pitch_y = ch + row_gap_px
        need = fill * cw_i * ch_i
        for oy in np.linspace(0, pitch_y, 4, endpoint=False):
            for ox in np.linspace(0, cw, 4, endpoint=False):
                ys = np.arange(oy, diag - ch_i, pitch_y).round().astype(int)
                xs = np.arange(ox, diag - cw_i, cw).round().astype(int)
                if len(xs) == 0 or len(ys) == 0:
                    continue
                Y, X = np.meshgrid(ys, xs, indexing="ij")
                s = (integ[Y + ch_i, X + cw_i] - integ[Y, X + cw_i]
                     - integ[Y + ch_i, X] + integ[Y, X])
                ok = s >= need
                if ok.sum() > len(best):
                    best = [(x, y, cw_i, ch_i)
                            for x, y in zip(X[ok], Y[ok])]

    polys = []
    for x, y, cw_i, ch_i in best:
        pts = np.array([[x, y, 1], [x + cw_i, y, 1],
                        [x + cw_i, y + ch_i, 1], [x, y + ch_i, 1]],
                       dtype=np.float32)
        polys.append((pts @ Minv.T).astype(np.float32))
    return polys


# ---------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------

def analyze_rooftop(img_pil,
                    m_per_px=0.10,
                    setback_m=0.6,
                    obstacle_gap_m=0.5,
                    panel_size_m=(2.278, 1.134),
                    panel_watt=550,
                    row_gap_m=0.4):
    """
    Analyse a top-down rooftop image.

    Args:
        img_pil: PIL image (satellite/drone view, roughly centred on the roof)
        m_per_px: ground resolution of the uploaded image in metres per pixel
        setback_m: clear walkway kept along the roof edge
        obstacle_gap_m: clearance kept around obstacles (shade + access)
        panel_size_m: module length and width in metres
        panel_watt: module rating in Wp
        row_gap_m: gap between panel rows (tilt shading and cleaning access)
    """
    rgb = np.asarray(img_pil.convert("RGB"))
    h0, w0 = rgb.shape[:2]
    scale = min(1.0, MAX_SIDE / max(h0, w0))
    if scale < 1.0:
        rgb = cv2.resize(rgb, (int(w0 * scale), int(h0 * scale)),
                         interpolation=cv2.INTER_AREA)
    mpp = m_per_px / scale          # metres per pixel at working size
    px_m2 = mpp * mpp
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    notes = []

    surface, footprint, lab = _segment_roof(bgr, mpp)

    # Obstacle candidates: inside the outline but not roof material
    candidates = cv2.bitwise_and(footprint, cv2.bitwise_not(surface))
    candidates = _remove_small(candidates, int(0.3 / px_m2) + 1)
    obstacles = _classify_obstacles(candidates, surface, lab, bgr)
    # Everything in the outline that is not a real obstacle is roof surface
    # (stains, patches, faded paint and specks too small to matter)
    surface = footprint.copy()
    surface[obstacles > 0] = 0
    n_obs = cv2.connectedComponents(obstacles, connectivity=8)[0] - 1

    # Usable area: edge setback + clearance around obstacles
    padded = cv2.copyMakeBorder(footprint, 1, 1, 1, 1, cv2.BORDER_CONSTANT, 0)
    dist_edge = cv2.distanceTransform(padded, cv2.DIST_L2, 5)[1:-1, 1:-1]
    usable = np.where((surface > 0) & (dist_edge > setback_m / mpp), 255, 0)
    usable = usable.astype(np.uint8)
    if n_obs:
        usable[cv2.dilate(obstacles, _ellipse(obstacle_gap_m / mpp)) > 0] = 0
    # Remove slivers narrower than half a panel and patches smaller than one
    usable = cv2.morphologyEx(usable, cv2.MORPH_OPEN,
                              _ellipse(0.5 * panel_size_m[1] / (2 * mpp)))
    usable = _remove_small(usable,
                           int(panel_size_m[0] * panel_size_m[1] / px_m2))

    # Panel layout aligned with the roof
    angle = _roof_angle(footprint)
    # Each separate usable patch gets its own grid offset
    panels = []
    n_p, patches = cv2.connectedComponents(usable, connectivity=8)
    for i in range(1, n_p):
        panels += _pack_panels(np.where(patches == i, 255, 0).astype(np.uint8),
                               angle,
                               panel_size_m[0] / mpp, panel_size_m[1] / mpp,
                               row_gap_m / mpp)
    panel_count = len(panels)
    capacity_kwp = panel_count * panel_watt / 1000.0

    footprint_m2 = float((footprint > 0).sum() * px_m2)
    if footprint_m2 == 0:
        notes.append("No roof could be found. Try a tighter crop centred "
                     "on the roof.")
    elif (footprint > 0).mean() > 0.97:
        notes.append("The roof fills the whole image, so its outline may be "
                     "cut off. Include a little ground around the building.")
    if panel_count == 0 and footprint_m2 > 0:
        notes.append("No full panel fits. Check the image scale "
                     "(metres per pixel) or reduce the setbacks.")

    # ---------------- visualisation ----------------
    restricted = cv2.bitwise_and(surface, cv2.bitwise_not(usable))

    overlay = rgb.copy()
    for mask, col, a in ((restricted, COLOR_RESTRICTED, 0.30),
                         (usable, COLOR_USABLE, 0.35),
                         (obstacles, COLOR_OBSTACLE, 0.50)):
        m = mask > 0
        overlay[m] = (overlay[m] * (1 - a) + np.array(col) * a).astype(np.uint8)
    contours, _ = cv2.findContours(footprint, cv2.RETR_EXTERNAL,
                                   cv2.CHAIN_APPROX_SIMPLE)
    lw = max(1, int(round(max(overlay.shape[:2]) / 500)))
    cv2.drawContours(overlay, contours, -1, COLOR_OUTLINE, lw, cv2.LINE_AA)
    panel_layer = overlay.copy()
    for p in panels:
        cv2.fillPoly(panel_layer, [p.round().astype(np.int32)], COLOR_PANEL,
                     cv2.LINE_AA)
    overlay = cv2.addWeighted(panel_layer, 0.75, overlay, 0.25, 0)
    for p in panels:
        cv2.polylines(overlay, [p.round().astype(np.int32)], True,
                      (255, 255, 255), 1, cv2.LINE_AA)

    zone = np.zeros_like(rgb)
    zone[footprint > 0] = (75, 85, 99)
    zone[restricted > 0] = COLOR_RESTRICTED
    zone[usable > 0] = COLOR_USABLE
    zone[obstacles > 0] = COLOR_OBSTACLE

    return RooftopResult(
        overlay=overlay,
        zone_map=zone,
        footprint_m2=footprint_m2,
        roof_surface_m2=float((surface > 0).sum() * px_m2),
        obstacle_m2=float((obstacles > 0).sum() * px_m2),
        usable_m2=float((usable > 0).sum() * px_m2),
        obstacle_count=int(n_obs),
        panel_count=panel_count,
        capacity_kwp=capacity_kwp,
        panel_area_m2=panel_count * panel_size_m[0] * panel_size_m[1],
        roof_angle_deg=angle,
        m_per_px=m_per_px,
        notes=notes,
    )


def extract_rooftop(img_pil, m_per_px=0.10):
    """Backward-compatible wrapper: returns (zone map, usable area in m²)."""
    r = analyze_rooftop(img_pil, m_per_px=m_per_px)
    return r.zone_map, r.usable_m2

import math

STAGES = [
    (0, "Seed", "\U0001F331"),
    (20, "Sprout", "\U0001F33F"),
    (50, "Sapling", "\U0001F33E"),
    (100, "Budding Plant", "\U0001F337"),
    (180, "Blooming Flower", "\U0001F338"),
    (280, "Full Bloom Tree", "\U0001F333"),
]

def get_stage(points):
    stage = STAGES[0]
    for threshold, name, emoji in STAGES:
        if points >= threshold:
            stage = (threshold, name, emoji)
    return stage

def next_stage_info(points):
    for threshold, name, emoji in STAGES:
        if points < threshold:
            return threshold, name
    return None, "Max Growth"

def plant_svg(points, width=260, height=300):
    threshold, name, emoji = get_stage(points)
    idx = [i for i, s in enumerate(STAGES) if s[0] == threshold][0]

    cx = width // 2
    ground_y = height - 50
    parts = []

    # pot
    parts.append(
        f'<polygon points="{cx-50},{ground_y} {cx+50},{ground_y} {cx+35},{ground_y+40} {cx-35},{ground_y+40}" '
        f'fill="#c97b4a" stroke="#8a5330" stroke-width="2" />'
    )
    parts.append(
        f'<rect x="{cx-55}" y="{ground_y-8}" width="110" height="8" fill="#a85f37" stroke="#8a5330" />'
    )

    if idx == 0:
        # just a seed
        parts.append(f'<ellipse cx="{cx}" cy="{ground_y-8}" rx="8" ry="6" fill="#8b5e3c" />')
        svg = "".join(parts)
        return f'''
        <svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">
            <text x="{cx}" y="25" text-anchor="middle" font-size="16" font-weight="bold" fill="#2e7d32">{emoji} {name} ({points} pts)</text>
            {svg}
            <text x="{cx}" y="{ground_y-30}" text-anchor="middle" font-size="12" font-style="italic" fill="#6d4c41">a tiny seed, waiting...</text>
        </svg>
        '''

    # stem
    stem_height = min(20 + idx * 35, 180)
    top_y = ground_y - stem_height
    parts.append(f'<line x1="{cx}" y1="{ground_y}" x2="{cx}" y2="{top_y}" stroke="#3f8f3f" stroke-width="6" stroke-linecap="round" />')

    # leaves
    leaf_pairs = min(idx, 4)
    for i in range(leaf_pairs):
        y = ground_y - 20 - i * (stem_height / (leaf_pairs + 1))
        parts.append(f'<ellipse cx="{cx-18}" cy="{y}" rx="12" ry="8" fill="#4caf50" />')
        parts.append(f'<ellipse cx="{cx+18}" cy="{y}" rx="12" ry="8" fill="#4caf50" />')

    # flower
    if idx >= 3:
        petal_color = "#ff8fb1" if idx < 5 else "#ffd54f"
        for angle_i in range(6):
            ang = angle_i * (360 / 6)
            dx = 18 * math.cos(math.radians(ang))
            dy = 18 * math.sin(math.radians(ang))
            parts.append(f'<circle cx="{cx+dx}" cy="{top_y+dy}" r="12" fill="{petal_color}" />')
        parts.append(f'<circle cx="{cx}" cy="{top_y}" r="10" fill="#ffca28" />')

    svg = "".join(parts)
    return f'''
    <svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">
        <text x="{cx}" y="25" text-anchor="middle" font-size="16" font-weight="bold" fill="#2e7d32">{emoji} {name} ({points} pts)</text>
        {svg}
    </svg>
    '''
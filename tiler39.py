#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Add a padding parameter which changes how many cols are added around animations i.e. the padding ones, right now it's always doing 2.'
"""
#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
    Scale-west is showing tiles on the left before the others get there.
    
    it's still wrong, the left touching tiles show up and disappear before the others, scale-west should be the inverse of scale-east instead of making the left touching tiles show at a different speed.
    
    make this function fade-in, FILL the screen first then fade-out
    get_scale_keyframes
    
    Fix get_opacity_keyframes to hold like get_scale_keyframes;
"""
import argparse
import math
import json
import uuid

ANIMATION_MAPPING = {
    'scale': 'scale',
    'opacity': 'opacity',
    'move': 'move',
}

# Mapping from abbreviations to full direction names
DIRECTION_MAPPING = {
    'north': 'north',
    'n': 'north',
    'u': 'north',
    'up': 'north',

    'south': 'south',
    's': 'south',
    'd': 'south',
    'down': 'south',

    'west': 'west',
    'w': 'west',
    'l': 'west',
    'left': 'west',

    'east': 'east',
    'e': 'east',
    'r': 'east',
    'right': 'east',
    
    'northeast': 'northeast',
    'ne': 'northeast',
    'ur': 'northeast',
    'upright': 'northeast',

    'northwest': 'northwest',
    'nw': 'northwest',
    'ul': 'northwest',
    'upleft': 'northwest',

    'southeast': 'southeast',
    'se': 'southeast',
    'dr': 'southeast',
    'downright': 'southeast',

    'southwest': 'southwest',
    'sw': 'southwest',
    'dl': 'southwest',
    'downleft': 'southwest',
}

def get_wave_position(animation_type, row, col, rows, cols):
    """Normalized position (0..1) of a tile in a directional wave, clamped."""
    direction = animation_type.split("-", 1)[1]
    denom = rows - 1 + cols - 1
    if direction == "north":
        position = (rows - 1 - row) / (rows - 1) if rows > 1 else 0
    elif direction == "south":
        position = row / (rows - 1) if rows > 1 else 0
    elif direction == "east":
        position = col / (cols - 1) if cols > 1 else 0
    elif direction == "west":
        position = (cols - 1 - col) / (cols - 1) if cols > 1 else 0
    elif direction == "northeast":
        position = (row + col) / denom if (rows > 1 or cols > 1) else 0
    elif direction == "northwest":
        position = (row + (cols - 1 - col)) / denom if (rows > 1 or cols > 1) else 0
    elif direction == "southeast":
        position = ((rows - 1 - row) + col) / denom if (rows > 1 or cols > 1) else 0
    elif direction == "southwest":
        position = ((rows - 1 - row) + (cols - 1 - col)) / denom if (rows > 1 or cols > 1) else 0
    else:
        position = 0
    return max(0.0, min(1.0, position))

def normalize_animation_type(animation_type):
    """Normalize animation type by converting abbreviations to full direction names."""
    if animation_type is None:
        return None
    
    # If it's a non-directional animation or a move animation, return as is
    if animation_type in ['scale', 'opacity']:
        return animation_type
    
    # Check if it's a directional animation (scale-<direction> or opacity-<direction>)
    parts = animation_type.split('-', 1)
    if len(parts) == 2:
        prefix, direction = parts
        if prefix in ANIMATION_MAPPING and direction in DIRECTION_MAPPING:
            return f"{prefix}-{DIRECTION_MAPPING[direction]}"
    
    # If it doesn't match any pattern, return the original
    return animation_type

def generate_animation_choices():
    """Generate all valid animation choices including abbreviations."""
    choices = ["scale", "opacity", "move"]
    
    # Add directional scale and opacity animations with abbreviations
    for direction, abbrevs in [
        ('north', ['n', 'u', 'up']),
        ('south', ['s', 'd', 'down']),
        ('west', ['w', 'l', 'left']),
        ('east', ['e', 'r', 'right']),
        ('northeast', ['ne', 'ur', 'upright']),
        ('northwest', ['nw', 'ul', 'upleft']),
        ('southeast', ['se', 'dr', 'downright']),
        ('southwest', ['sw', 'dl', 'downleft'])
    ]:
        for prefix in ['scale', 'opacity', 'move']:
            choices.append(f"{prefix}-{direction}")
            for ab in abbrevs:
                choices.append(f"{prefix}-{ab}")
        
    return choices

def generate_triangle(x, y, size, inverted=False, fill="white", stroke="black", stroke_width=1):
    """Generate SVG path for an equilateral triangle."""
    height = size * math.sqrt(3) / 2
    
    if inverted:
        points = [
            (x, y + height/2),              # Bottom point
            (x - size/2, y - height/2),     # Top left
            (x + size/2, y - height/2)      # Top right
        ]
    else:
        points = [
            (x, y - height/2),              # Top point
            (x - size/2, y + height/2),     # Bottom left
            (x + size/2, y + height/2)      # Bottom right
        ]
    
    points_str = ' '.join([f"{p[0]},{p[1]}" for p in points])
    return f'<polygon points="{points_str}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>'

def generate_square(x, y, size, fill="white", stroke="black", stroke_width=1):
    """Generate SVG path for a square."""
    half_size = size / 2
    points = [
        (x - half_size, y - half_size),  # Top left
        (x + half_size, y - half_size),  # Top right
        (x + half_size, y + half_size),  # Bottom right
        (x - half_size, y + half_size)   # Bottom left
    ]
    points_str = ' '.join([f"{p[0]},{p[1]}" for p in points])
    return f'<polygon points="{points_str}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>'

def generate_hexagon(x, y, size, fill="white", stroke="black", stroke_width=1):
    """Generate SVG path for a regular hexagon with flat top."""
    points = []
    for i in range(6):
        angle = math.pi / 3 * i
        angle += math.pi / 6
        px = x + size * math.cos(angle)
        py = y + size * math.sin(angle)
        points.append((px, py))
    points_str = ' '.join([f"{p[0]},{p[1]}" for p in points])
    return f'<polygon points="{points_str}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>'

def rotate_point(x, y, cx, cy, angle_degrees):
    """Rotate a point (x, y) around a center point (cx, cy) by the given angle in degrees."""
    angle_rad = math.radians(angle_degrees)
    cos_angle = math.cos(angle_rad)
    sin_angle = math.sin(angle_rad)
    
    tx = x - cx
    ty = y - cy
    
    rx = tx * cos_angle - ty * sin_angle
    ry = tx * sin_angle + ty * cos_angle
    
    return rx + cx, ry + cy

def calculate_expanded_dimensions(width, height, rotation_degrees):
    """Calculate how much we need to expand the grid to cover the canvas after rotation."""
    if rotation_degrees == 0:
        return width, height
    
    half_diag = math.sqrt((width/2)**2 + (height/2)**2)
    expanded_width = 2 * half_diag
    expanded_height = 2 * half_diag
    
    return expanded_width, expanded_height

def is_triangle_inside_after_rotation(x, y, size, inverted, width, height, rotation):
    """Check if a triangle is at least partially inside the document boundaries after rotation."""
    height_tri = size * math.sqrt(3) / 2
    
    if inverted:
        points = [
            (x, y + height_tri/2),
            (x - size/2, y - height_tri/2),
            (x + size/2, y - height_tri/2)
        ]
    else:
        points = [
            (x, y - height_tri/2),
            (x - size/2, y + height_tri/2),
            (x + size/2, y + height_tri/2)
        ]
    
    cx, cy = width/2, height/2
    rotated_points = []
    for px, py in points:
        rx, ry = rotate_point(px, py, cx, cy, rotation)
        rotated_points.append((rx, ry))
    
    for px, py in rotated_points:
        if 0 <= px <= width and 0 <= py <= height:
            return True
    
    for i in range(3):
        x1, y1 = rotated_points[i]
        x2, y2 = rotated_points[(i + 1) % 3]
        
        if (x1 <= 0 and x2 >= 0) or (x1 >= 0 and x2 <= 0):
            if x1 != x2:
                y_at_x0 = y1 + (y2 - y1) * (0 - x1) / (x2 - x1)
                if 0 <= y_at_x0 <= height:
                    return True
        
        if (x1 <= width and x2 >= width) or (x1 >= width and x2 <= width):
            if x1 != x2:
                y_at_xwidth = y1 + (y2 - y1) * (width - x1) / (x2 - x1)
                if 0 <= y_at_xwidth <= height:
                    return True
        
        if (y1 <= 0 and y2 >= 0) or (y1 >= 0 and y2 <= 0):
            if y1 != y2:
                x_at_y0 = x1 + (x2 - x1) * (0 - y1) / (y2 - y1)
                if 0 <= x_at_y0 <= width:
                    return True
        
        if (y1 <= height and y2 >= height) or (y1 >= height and y2 <= height):
            if y1 != y2:
                x_at_yheight = x1 + (x2 - x1) * (height - y1) / (y2 - y1)
                if 0 <= x_at_yheight <= width:
                    return True
    
    return False

def is_square_inside_after_rotation(x, y, size, width, height, rotation):
    """Check if a square is at least partially inside the document boundaries after rotation."""
    half_size = size / 2
    
    points = [
        (x - half_size, y - half_size),
        (x + half_size, y - half_size),
        (x + half_size, y + half_size),
        (x - half_size, y + half_size)
    ]
    
    cx, cy = width/2, height/2
    rotated_points = []
    for px, py in points:
        rx, ry = rotate_point(px, py, cx, cy, rotation)
        rotated_points.append((rx, ry))
    
    for px, py in rotated_points:
        if 0 <= px <= width and 0 <= py <= height:
            return True
    
    for i in range(4):
        x1, y1 = rotated_points[i]
        x2, y2 = rotated_points[(i + 1) % 4]
        
        if (x1 <= 0 and x2 >= 0) or (x1 >= 0 and x2 <= 0):
            if x1 != x2:
                y_at_x0 = y1 + (y2 - y1) * (0 - x1) / (x2 - x1)
                if 0 <= y_at_x0 <= height:
                    return True
        
        if (x1 <= width and x2 >= width) or (x1 >= width and x2 <= width):
            if x1 != x2:
                y_at_xwidth = y1 + (y2 - y1) * (width - x1) / (x2 - x1)
                if 0 <= y_at_xwidth <= height:
                    return True
        
        if (y1 <= 0 and y2 >= 0) or (y1 >= 0 and y2 <= 0):
            if y1 != y2:
                x_at_y0 = x1 + (x2 - x1) * (0 - y1) / (y2 - y1)
                if 0 <= x_at_y0 <= width:
                    return True
        
        if (y1 <= height and y2 >= height) or (y1 >= height and y2 <= height):
            if y1 != y2:
                x_at_yheight = x1 + (x2 - x1) * (height - y1) / (y2 - y1)
                if 0 <= x_at_yheight <= width:
                    return True
    
    return False

def is_hexagon_inside_after_rotation(x, y, size, width, height, rotation):
    """Check if a hexagon is at least partially inside the document boundaries after rotation."""
    points = []
    for i in range(6):
        angle = math.pi / 3 * i
        angle += math.pi / 6
        px = x + size * math.cos(angle)
        py = y + size * math.sin(angle)
        points.append((px, py))
    
    cx, cy = width/2, height/2
    rotated_points = []
    for px, py in points:
        rx, ry = rotate_point(px, py, cx, cy, rotation)
        rotated_points.append((rx, ry))
    
    for px, py in rotated_points:
        if 0 <= px <= width and 0 <= py <= height:
            return True
    
    for i in range(6):
        x1, y1 = rotated_points[i]
        x2, y2 = rotated_points[(i + 1) % 6]
        
        if (x1 <= 0 and x2 >= 0) or (x1 >= 0 and x2 <= 0):
            if x1 != x2:
                y_at_x0 = y1 + (y2 - y1) * (0 - x1) / (x2 - x1)
                if 0 <= y_at_x0 <= height:
                    return True
        
        if (x1 <= width and x2 >= width) or (x1 >= width and x2 <= width):
            if x1 != x2:
                y_at_xwidth = y1 + (y2 - y1) * (width - x1) / (x2 - x1)
                if 0 <= y_at_xwidth <= height:
                    return True
        
        if (y1 <= 0 and y2 >= 0) or (y1 >= 0 and y2 <= 0):
            if y1 != y2:
                x_at_y0 = x1 + (x2 - x1) * (0 - y1) / (y2 - y1)
                if 0 <= x_at_y0 <= width:
                    return True
        
        if (y1 <= height and y2 >= height) or (y1 >= height and y2 <= height):
            if y1 != y2:
                x_at_yheight = x1 + (x2 - x1) * (height - y1) / (y2 - y1)
                if 0 <= x_at_yheight <= width:
                    return True
    
    return False

def get_scale_keyframes(
    animate_enabled, animation_type=None,
    row=0, col=0, rows=1, cols=1, duration=1.0
):
    """Directional fill, full-screen hold, then deflate in the same sweep order."""
    if not animate_enabled:
        return {"value": {"x": 1, "y": 1}}

    total_frames = max(2, round(duration * 60))

    def kf(time, value):
        return {
            "after": {"x": 1, "y": 1},
            "before": {"x": 0, "y": 0},
            "time": time,
            "value": {"x": value, "y": value},
        }

    if animation_type in (None, "scale"):
        fill_end = max(1, total_frames // 3)
        deflate_start = min(
            total_frames - 1,
            max(fill_end + 1, (2 * total_frames) // 3),
        )
        return {
            "keyframes": [
                kf(0, 0),
                kf(fill_end, 1),
                kf(deflate_start, 1),
                kf(total_frames, 0),
            ]
        }

    if not animation_type.startswith("scale-"):
        return {"value": {"x": 1, "y": 1}}

    position = max(0.0, min(
        1.0, get_wave_position(animation_type, row, col, rows, cols)
    ))

    transition = max(1, round(total_frames * 0.10))
    fill_sweep_end = max(1, round(total_frames * 0.40))
    deflate_sweep_start = min(total_frames - 1, round(total_frames * 0.60))

    fill_start = round(position * max(0, fill_sweep_end - transition))
    fill_end = min(fill_sweep_end, fill_start + transition)

    # Use the same position so deflation follows the same sweep direction.
    deflate_start = deflate_sweep_start + round(
        position * max(
            0, total_frames - deflate_sweep_start - transition
        )
    )
    deflate_end = min(total_frames, deflate_start + transition)

    return {
        "keyframes": [
            kf(0, 0),
            kf(fill_start, 0),
            kf(fill_end, 1),
            kf(deflate_sweep_start, 1),
            kf(deflate_start, 1),
            kf(deflate_end, 0),
        ]
    }
    
def get_tile_wave_position(animation_type, row, col, rows, cols):
    """Return a normalized directional position for a tile."""
    direction = animation_type.split("-", 1)[1]

    if direction in ("east", "west"):
        position = col / (cols - 1) if cols > 1 else 0.0
        if direction == "west":
            position = 1.0 - position
    elif direction == "south":
        position = row / (rows - 1) if rows > 1 else 0.0
    elif direction == "north":
        position = 1.0 - (row / (rows - 1)) if rows > 1 else 0.0
    else:
        position = get_wave_position(animation_type, row, col, rows, cols)

    return max(0.0, min(1.0, position))

def get_opacity_keyframes(
    animate_enabled,
    animation_type=None,
    row=0,
    col=0,
    rows=1,
    cols=1,
    duration=1.0,
):
    """Get opacity keyframes for RAWR format (fade in, hold, fade out)."""
    if not animate_enabled:
        return {"value": 1}

    total_frames = max(2, round(duration * 60))

    def kf(time, value):
        return {
            "after": {"x": 1, "y": 1},
            "before": {"x": 0, "y": 0},
            "time": time,
            "value": value,
        }

    if animation_type in (None, "opacity"):
        fill_end = max(1, total_frames // 3)
        fade_out_start = min(
            total_frames - 1,
            max(fill_end + 1, (2 * total_frames) // 3),
        )
        return {
            "keyframes": [
                kf(0, 0),
                kf(fill_end, 1),
                kf(fade_out_start, 1),
                kf(total_frames, 0),
            ]
        }

    if not animation_type.startswith("opacity-"):
        return {"value": 1}

    position = max(
        0.0,
        min(1.0, get_wave_position(animation_type, row, col, rows, cols)),
    )

    transition = max(1, round(total_frames * 0.10))
    fill_sweep_end = max(1, round(total_frames * 0.40))
    fade_sweep_start = min(total_frames - 1, round(total_frames * 0.60))

    fill_start = round(position * max(0, fill_sweep_end - transition))
    fill_end = min(fill_sweep_end, fill_start + transition)

    # Fade out in the same order as the fill sweep.
    fade_start = fade_sweep_start + round(
        position * max(0, total_frames - fade_sweep_start - transition)
    )
    fade_end = min(total_frames, fade_start + transition)

    return {
        "keyframes": [
            kf(0, 0),
            kf(fill_start, 0),
            kf(fill_end, 1),
            kf(fade_sweep_start, 1),
            kf(fade_start, 1),
            kf(fade_end, 0),
        ]
    }

def get_move_keyframes(animate_enabled, animation_type=None, width=0, height=0, duration=1.0):
    """Get the position keyframes for RAWR format move animations of the entire grid."""
    if not animate_enabled or not animation_type or not animation_type.startswith("move-"):
        return {"value": {"x": width/2, "y": height/2}}
    
    center_x, center_y = width/2, height/2
    
    if animation_type == "move-north":
        start_x, start_y = center_x, center_y + height * 2
        end_x, end_y = center_x, center_y - height * 2
    elif animation_type == "move-south":
        start_x, start_y = center_x, center_y - height * 2
        end_x, end_y = center_x, center_y + height * 2
    elif animation_type == "move-east":
        start_x, start_y = center_x - width * 2, center_y
        end_x, end_y = center_x + width * 2, center_y
    elif animation_type == "move-west":
        start_x, start_y = center_x + width * 2, center_y
        end_x, end_y = center_x - width * 2, center_y
    elif animation_type == "move-northeast":
        start_x, start_y = center_x - width * 2, center_y + height * 2
        end_x, end_y = center_x + width * 2, center_y - height * 2
    elif animation_type == "move-northwest":
        start_x, start_y = center_x + width * 2, center_y + height * 2
        end_x, end_y = center_x - width * 2, center_y - height * 2
    elif animation_type == "move-southeast":
        start_x, start_y = center_x - width * 2, center_y - height * 2
        end_x, end_y = center_x + width * 2, center_y + height * 2
    elif animation_type == "move-southwest":
        start_x, start_y = center_x + width * 2, center_y - height * 2
        end_x, end_y = center_x - width * 2, center_y + height * 2
    else:
        start_x, start_y = center_x, center_y
        end_x, end_y = center_x, center_y
    
    total_frames = int(duration * 60)
    half_frames = total_frames // 2
    
    return {
        "keyframes": [
            {"after": {"x": 0, "y": 0}, "before": {"x": 0, "y": 0}, "time": 0, "value": {"x": start_x, "y": start_y}},
            {"after": {"x": 0, "y": 0}, "before": {"x": 0, "y": 0}, "time": half_frames, "value": {"x": center_x, "y": center_y}},
            {"after": {"x": 0, "y": 0}, "before": {"x": 0, "y": 0}, "time": total_frames, "value": {"x": end_x, "y": end_y}}
        ]
    }

def generate_triangular_tiling_svg(width, height, size, rotation, fill, stroke, stroke_width, animate=None, duration=1.0):
    """Generate an SVG string with a triangular tiling pattern using <use> elements."""
    animate_enabled = animate is not None
    animation_type = normalize_animation_type(animate) if animate_enabled else None
    
    triangle_height = size * math.sqrt(3) / 2
    angle_rad = math.radians(rotation)
    expansion_factor = 1.0 + max(abs(math.cos(angle_rad)), abs(math.sin(angle_rad))) * 1.5
    
    expanded_width = width * expansion_factor
    expanded_height = height * expansion_factor
    
    horizontal_spacing = size / 2
    vertical_spacing = triangle_height
    
    cols = math.ceil(expanded_width / horizontal_spacing) + 12
    rows = math.ceil(expanded_height / vertical_spacing) + 12
    
    start_x = (expanded_width - (cols-1) * horizontal_spacing) / 2
    start_y = (expanded_height - (rows-1) * vertical_spacing) / 2
    
    svg_content = f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">\n'
    svg_content += f'<defs>\n'
    svg_content += f'<clipPath id="canvasClip">\n'
    svg_content += f'<rect x="0" y="0" width="{width}" height="{height}"/>\n'
    svg_content += f'</clipPath>\n'
    
    upright_points = [(0, -triangle_height/2), (-size/2, triangle_height/2), (size/2, triangle_height/2)]
    upright_points_str = ' '.join([f"{p[0]},{p[1]}" for p in upright_points])
    svg_content += f'<polygon id="upright-triangle" points="{upright_points_str}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>\n'
    
    inverted_points = [(0, triangle_height/2), (-size/2, -triangle_height/2), (size/2, -triangle_height/2)]
    inverted_points_str = ' '.join([f"{p[0]},{p[1]}" for p in inverted_points])
    svg_content += f'<polygon id="inverted-triangle" points="{inverted_points_str}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>\n'
    svg_content += f'</defs>\n'
    
    svg_content += f'<g clip-path="url(#canvasClip)">\n'
    
    if animate_enabled and animation_type and animation_type.startswith("move-"):
        move_values = f"0,{height * 2}; 0,0; 0,-{height * 2}" if animation_type == "move-north" else \
                     f"0,-{height * 2}; 0,0; 0,{height * 2}" if animation_type == "move-south" else \
                     f"-{width * 2},0; 0,0; {width * 2},0" if animation_type == "move-east" else \
                     f"{width * 2},0; 0,0; -{width * 2},0" if animation_type == "move-west" else \
                     f"-{width * 2},{height * 2}; 0,0; {width * 2},-{height * 2}" if animation_type == "move-northeast" else \
                     f"{width * 2},{height * 2}; 0,0; -{width * 2},-{height * 2}" if animation_type == "move-northwest" else \
                     f"-{width * 2},-{height * 2}; 0,0; {width * 2},{height * 2}" if animation_type == "move-southeast" else \
                     f"{width * 2},-{height * 2}; 0,0; -{width * 2},{height * 2}"
        svg_content += f'<g>\n'
        svg_content += f'<animateTransform attributeName="transform" type="translate" values="{move_values}" dur="{duration}s" repeatCount="indefinite"/>\n'
    
    svg_content += f'<g transform="translate({width/2}, {height/2})">\n'
    svg_content += f'<g transform="rotate({rotation})">\n'
    svg_content += f'<g transform="translate({-expanded_width/2}, {-expanded_height/2})">\n'
    
    for row in range(rows):
        for col in range(cols):
            x = start_x + col * horizontal_spacing
            y = start_y + row * vertical_spacing
            inverted = (row + col) % 2 == 1
            triangle_id = "inverted-triangle" if inverted else "upright-triangle"
            
            canvas_x = x - expanded_width/2 + width/2
            canvas_y = y - expanded_height/2 + height/2
            final_x, final_y = rotate_point(canvas_x, canvas_y, width/2, height/2, rotation)
            
            viewer_row = final_y / vertical_spacing
            viewer_col = final_x / horizontal_spacing
            
            if animate_enabled and animation_type and (animation_type.startswith("scale") or animation_type == "scale"):
                svg_content += f'<g transform="translate({x},{y})">\n'
                if animation_type == "scale":
                    svg_content += f'<animateTransform attributeName="transform" type="scale" values="0;1;0" dur="{duration}s" repeatCount="indefinite" additive="sum"/>\n'
                else:
                    position = 0
                    if animation_type == "scale-north":
                        position = (rows - 1 - viewer_row) / rows if rows > 0 else 0
                    elif animation_type == "scale-south":
                        position = get_tile_wave_position(animation_type, viewer_row, viewer_col, rows, cols)
                    elif animation_type == "scale-east":
                        position = get_tile_wave_position(animation_type, viewer_row, viewer_col, rows, cols)
                    elif animation_type == "scale-west":
                        position = get_tile_wave_position(animation_type, viewer_row, viewer_col, rows, cols)
                    elif animation_type == "scale-northeast":
                        position = get_tile_wave_position(animation_type, viewer_row, viewer_col, rows, cols)
                    elif animation_type == "scale-northwest":
                        position = get_tile_wave_position(animation_type, viewer_row, viewer_col, rows, cols)
                    elif animation_type == "scale-southeast":
                        position = get_tile_wave_position(animation_type, viewer_row, viewer_col, rows, cols)
                    elif animation_type == "scale-southwest":                        
                        position = get_tile_wave_position(animation_type, viewer_row, viewer_col, rows, cols)
                    
                    inflation_start = position * 0.5
                    deflation_start = 0.5 + position * 0.5
                    key_times = f"0; {inflation_start}; 0.5; {deflation_start}; 1"
                    values = "0; 0; 1; 1; 0"
                    svg_content += f'<animateTransform attributeName="transform" type="scale" keyTimes="{key_times}" values="{values}" dur="{duration}s" repeatCount="indefinite" additive="sum"/>\n'
                svg_content += f'<use href="#{triangle_id}"/>\n</g>\n'
                
            elif animate_enabled and animation_type and (animation_type.startswith("opacity") or animation_type == "opacity"):
                svg_content += f'<g transform="translate({x},{y})">\n'
                if animation_type == "opacity":
                    svg_content += f'<animate attributeName="opacity" values="0;1;0" dur="{duration}s" repeatCount="indefinite"/>\n'
                else:
                    position = 0
                    if animation_type == "opacity-north":
                        position = (rows - 1 - viewer_row) / rows if rows > 0 else 0
                    elif animation_type == "opacity-south":
                        position = viewer_row / rows if rows > 0 else 0
                    elif animation_type == "opacity-east":
                        position = viewer_col / cols if cols > 0 else 0
                    elif animation_type == "opacity-west":
                        position = (cols - 1 - viewer_col) / cols if cols > 0 else 0
                    elif animation_type == "opacity-northeast":
                        position = ((rows - 1 - viewer_row) + viewer_col) / (rows + cols) if (rows + cols) > 0 else 0
                    elif animation_type == "opacity-northwest":
                        position = ((rows - 1 - viewer_row) + (cols - 1 - viewer_col)) / (rows + cols) if (rows + cols) > 0 else 0
                    elif animation_type == "opacity-southeast":
                        position = (viewer_row + viewer_col) / (rows + cols) if (rows + cols) > 0 else 0
                    elif animation_type == "opacity-southwest":
                        position = (viewer_row + (cols - 1 - viewer_col)) / (rows + cols) if (rows + cols) > 0 else 0
                    
                    inflation_start = position * 0.5
                    deflation_start = 0.5 + position * 0.5
                    key_times = f"0; {inflation_start}; 0.5; {deflation_start}; 1"
                    values = "0; 0; 1; 1; 0"
                    svg_content += f'<animate attributeName="opacity" keyTimes="{key_times}" values="{values}" dur="{duration}s" repeatCount="indefinite"/>\n'
                svg_content += f'<use href="#{triangle_id}"/>\n</g>\n'
            else:
                svg_content += f'<g transform="translate({x},{y})">\n<use href="#{triangle_id}"/>\n</g>\n'
    
    svg_content += '\n</g>\n</g>\n</g>\n'
    if animate_enabled and animation_type and animation_type.startswith("move-"):
        svg_content += '\n</g>\n'
    svg_content += '\n</g>\n</svg>'
    return svg_content

def generate_square_tiling(width, height, size, rotation, fill, stroke, stroke_width, animate=None, duration=1.0):
    """Generate a square tiling pattern using <use> elements."""
    animate_enabled = animate is not None
    animation_type = normalize_animation_type(animate) if animate_enabled else None
    
    expanded_width, expanded_height = calculate_expanded_dimensions(width, height, rotation)
    cols = math.ceil(expanded_width / size) + 2
    rows = math.ceil(expanded_height / size) + 2
    
    start_x = (width - (cols-1) * size) / 2
    start_y = (height - (rows-1) * size) / 2
    
    svg_content = f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">\n'
    svg_content += f'<defs>\n'
    half_size = size / 2
    square_points = [(-half_size, -half_size), (half_size, -half_size), (half_size, half_size), (-half_size, half_size)]
    square_points_str = ' '.join([f"{p[0]},{p[1]}" for p in square_points])
    svg_content += f'<polygon id="square" points="{square_points_str}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>\n'
    svg_content += f'</defs>\n<g>\n'
    
    if animate_enabled and animation_type and animation_type.startswith("move-"):
        move_values = f"0,{height * 2}; 0,0; 0,-{height * 2}" if animation_type == "move-north" else \
                     f"0,-{height * 2}; 0,0; 0,{height * 2}" if animation_type == "move-south" else \
                     f"-{width * 2},0; 0,0; {width * 2},0" if animation_type == "move-east" else \
                     f"{width * 2},0; 0,0; -{width * 2},0" if animation_type == "move-west" else \
                     f"-{width * 2},{height * 2}; 0,0; {width * 2},-{height * 2}" if animation_type == "move-northeast" else \
                     f"{width * 2},{height * 2}; 0,0; -{width * 2},-{height * 2}" if animation_type == "move-northwest" else \
                     f"-{width * 2},-{height * 2}; 0,0; {width * 2},{height * 2}" if animation_type == "move-southeast" else \
                     f"{width * 2},-{height * 2}; 0,0; -{width * 2},{height * 2}"
        svg_content += f'<g>\n<animateTransform attributeName="transform" type="translate" values="{move_values}" dur="{duration}s" repeatCount="indefinite"/>\n'
    
    if rotation != 0:
        svg_content += f'<g transform="rotate({rotation} {width/2} {height/2})">\n'
    
    for row in range(rows):
        for col in range(cols):
            x = start_x + col * size + size/2
            y = start_y + row * size + size/2
            
            if is_square_inside_after_rotation(x, y, size, width, height, rotation):
                final_x, final_y = rotate_point(x, y, width/2, height/2, rotation)
                viewer_row = final_y / size
                viewer_col = final_x / size
                
                if animate_enabled and animation_type and (animation_type.startswith("scale") or animation_type == "scale"):
                    svg_content += f'<g transform="translate({x},{y})">\n'
                    if animation_type == "scale":
                        svg_content += f'<animateTransform attributeName="transform" type="scale" values="0;1;0" dur="{duration}s" repeatCount="indefinite" additive="sum"/>\n'
                    else:
                        position = 0
                        if animation_type == "scale-north":
                            position = (rows - 1 - viewer_row) / rows if rows > 0 else 0
                        elif animation_type == "scale-south":
                            position = viewer_row / rows if rows > 0 else 0
                        elif animation_type == "scale-east":
                            position = viewer_col / cols if cols > 0 else 0
                        elif animation_type == "scale-west":
                            position = (cols - 1 - viewer_col) / cols if cols > 0 else 0
                        elif animation_type == "scale-northeast":
                            position = ((rows - 1 - viewer_row) + viewer_col) / (rows + cols) if (rows + cols) > 0 else 0
                        elif animation_type == "scale-northwest":
                            position = ((rows - 1 - viewer_row) + (cols - 1 - viewer_col)) / (rows + cols) if (rows + cols) > 0 else 0
                        elif animation_type == "scale-southeast":
                            position = (viewer_row + viewer_col) / (rows + cols) if (rows + cols) > 0 else 0
                        elif animation_type == "scale-southwest":
                            position = (viewer_row + (cols - 1 - viewer_col)) / (rows + cols) if (rows + cols) > 0 else 0
                        
                        inflation_start = position * 0.5
                        deflation_start = 0.5 + position * 0.5
                        key_times = f"0; {inflation_start}; 0.5; {deflation_start}; 1"
                        values = "0; 0; 1; 1; 0"
                        svg_content += f'<animateTransform attributeName="transform" type="scale" keyTimes="{key_times}" values="{values}" dur="{duration}s" repeatCount="indefinite" additive="sum"/>\n'
                    svg_content += f'<use href="#square"/>\n</g>\n'
                    
                elif animate_enabled and animation_type and (animation_type.startswith("opacity") or animation_type == "opacity"):
                    svg_content += f'<g transform="translate({x},{y})">\n'
                    if animation_type == "opacity":
                        svg_content += f'<animate attributeName="opacity" values="0;1;0" dur="{duration}s" repeatCount="indefinite"/>\n'
                    else:
                        position = 0
                        if animation_type == "opacity-north":
                            position = (rows - 1 - viewer_row) / rows if rows > 0 else 0
                        elif animation_type == "opacity-south":
                            position = viewer_row / rows if rows > 0 else 0
                        elif animation_type == "opacity-east":
                            position = viewer_col / cols if cols > 0 else 0
                        elif animation_type == "opacity-west":
                            position = (cols - 1 - viewer_col) / cols if cols > 0 else 0
                        elif animation_type == "opacity-northeast":
                            position = ((rows - 1 - viewer_row) + viewer_col) / (rows + cols) if (rows + cols) > 0 else 0
                        elif animation_type == "opacity-northwest":
                            position = ((rows - 1 - viewer_row) + (cols - 1 - viewer_col)) / (rows + cols) if (rows + cols) > 0 else 0
                        elif animation_type == "opacity-southeast":
                            position = (viewer_row + viewer_col) / (rows + cols) if (rows + cols) > 0 else 0
                        elif animation_type == "opacity-southwest":
                            position = (viewer_row + (cols - 1 - viewer_col)) / (rows + cols) if (rows + cols) > 0 else 0
                        
                        inflation_start = position * 0.5
                        deflation_start = 0.5 + position * 0.5
                        key_times = f"0; {inflation_start}; 0.5; {deflation_start}; 1"
                        values = "0; 0; 1; 1; 0"
                        svg_content += f'<animate attributeName="opacity" keyTimes="{key_times}" values="{values}" dur="{duration}s" repeatCount="indefinite"/>\n'
                    svg_content += f'<use href="#square"/>\n</g>\n'
                else:
                    svg_content += f'<g transform="translate({x},{y})">\n<use href="#square"/>\n</g>\n'
    
    if rotation != 0:
        svg_content += '\n</g>\n'
    if animate_enabled and animation_type and animation_type.startswith("move-"):
        svg_content += '\n</g>\n'
    svg_content += '\n</g>\n</svg>'
    return svg_content

def generate_hexagonal_tiling(width, height, size, rotation, fill, stroke, stroke_width, animate=None, duration=1.0):
    """Generate a hexagonal tiling pattern using <use> elements."""
    animate_enabled = animate is not None
    animation_type = normalize_animation_type(animate) if animate_enabled else None
    
    hex_radius = size
    hex_width = hex_radius * math.sqrt(3)
    hex_height = hex_radius * 2
    
    expanded_width, expanded_height = calculate_expanded_dimensions(width, height, rotation)
    horizontal_spacing = hex_width
    vertical_spacing = hex_height * 0.75
    
    cols = math.ceil(expanded_width / horizontal_spacing) + 2
    rows = math.ceil(expanded_height / vertical_spacing) + 2
    
    start_x = (width - (cols-1) * horizontal_spacing) / 2
    start_y = (height - (rows-1) * vertical_spacing) / 2
    
    svg_content = f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">\n'
    svg_content += f'<defs>\n'
    hex_points = []
    for i in range(6):
        angle = math.pi / 3 * i + math.pi / 6
        px = hex_radius * math.cos(angle)
        py = hex_radius * math.sin(angle)
        hex_points.append((px, py))
    hex_points_str = ' '.join([f"{p[0]},{p[1]}" for p in hex_points])
    svg_content += f'<polygon id="hexagon" points="{hex_points_str}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>\n'
    svg_content += f'</defs>\n<g>\n'
    
    if animate_enabled and animation_type and animation_type.startswith("move-"):
        move_values = f"0,{height * 2}; 0,0; 0,-{height * 2}" if animation_type == "move-north" else \
                     f"0,-{height * 2}; 0,0; 0,{height * 2}" if animation_type == "move-south" else \
                     f"-{width * 2},0; 0,0; {width * 2},0" if animation_type == "move-east" else \
                     f"{width * 2},0; 0,0; -{width * 2},0" if animation_type == "move-west" else \
                     f"-{width * 2},{height * 2}; 0,0; {width * 2},-{height * 2}" if animation_type == "move-northeast" else \
                     f"{width * 2},{height * 2}; 0,0; -{width * 2},-{height * 2}" if animation_type == "move-northwest" else \
                     f"-{width * 2},-{height * 2}; 0,0; {width * 2},{height * 2}" if animation_type == "move-southeast" else \
                     f"{width * 2},-{height * 2}; 0,0; -{width * 2},{height * 2}"
        svg_content += f'<g>\n<animateTransform attributeName="transform" type="translate" values="{move_values}" dur="{duration}s" repeatCount="indefinite"/>\n'
    
    if rotation != 0:
        svg_content += f'<g transform="rotate({rotation} {width/2} {height/2})">\n'
    
    for row in range(rows):
        for col in range(cols):
            x = start_x + col * horizontal_spacing
            y = start_y + row * vertical_spacing
            if row % 2 == 1:
                x += horizontal_spacing / 2
            
            if is_hexagon_inside_after_rotation(x, y, hex_radius, width, height, rotation):
                final_x, final_y = rotate_point(x, y, width/2, height/2, rotation)
                viewer_row = final_y / vertical_spacing
                viewer_col = final_x / horizontal_spacing
                
                if animate_enabled and animation_type and (animation_type.startswith("scale") or animation_type == "scale"):
                    svg_content += f'<g transform="translate({x},{y})">\n'
                    if animation_type == "scale":
                        svg_content += f'<animateTransform attributeName="transform" type="scale" values="0;1;0" dur="{duration}s" repeatCount="indefinite" additive="sum"/>\n'
                    else:
                        position = 0
                        if animation_type == "scale-north":
                            position = (rows - 1 - viewer_row) / rows if rows > 0 else 0
                        elif animation_type == "scale-south":
                            position = viewer_row / rows if rows > 0 else 0
                        elif animation_type == "scale-east":
                            position = viewer_col / cols if cols > 0 else 0
                        elif animation_type == "scale-west":
                            position = (cols - 1 - viewer_col) / cols if cols > 0 else 0
                        elif animation_type == "scale-northeast":
                            position = ((rows - 1 - viewer_row) + viewer_col) / (rows + cols) if (rows + cols) > 0 else 0
                        elif animation_type == "scale-northwest":
                            position = ((rows - 1 - viewer_row) + (cols - 1 - viewer_col)) / (rows + cols) if (rows + cols) > 0 else 0
                        elif animation_type == "scale-southeast":
                            position = (viewer_row + viewer_col) / (rows + cols) if (rows + cols) > 0 else 0
                        elif animation_type == "scale-southwest":
                            position = (viewer_row + (cols - 1 - viewer_col)) / (rows + cols) if (rows + cols) > 0 else 0
                        
                        # First half: directional scale-up sweep.
# Second half: reverse sweep down.
                        inflation_start = position * 0.5
                        inflation_end = 0.5 + inflation_start
                        deflation_start = 0.5 + (1.0 - position) * 0.5

                        key_times = (
                            f"0; {inflation_start}; {inflation_end}; "
                            f"{deflation_start}; 1"
                        )
                        values = "0; 0; 1; 1; 0"

                        svg_content += f'<animateTransform attributeName="transform" type="scale" keyTimes="{key_times}" values="{values}" dur="{duration}s" repeatCount="indefinite" additive="sum"/>\n'
                    svg_content += f'<use href="#hexagon"/>\n</g>\n'
                    
                elif animate_enabled and animation_type and (animation_type.startswith("opacity") or animation_type == "opacity"):
                    svg_content += f'<g transform="translate({x},{y})">\n'
                    if animation_type == "opacity":
                        svg_content += f'<animate attributeName="opacity" values="0;1;0" dur="{duration}s" repeatCount="indefinite"/>\n'
                    else:
                        position = 0
                        if animation_type == "opacity-north":
                            position = (rows - 1 - viewer_row) / rows if rows > 0 else 0
                        elif animation_type == "opacity-south":
                            position = viewer_row / rows if rows > 0 else 0
                        elif animation_type == "opacity-east":
                            position = viewer_col / cols if cols > 0 else 0
                        elif animation_type == "opacity-west":
                            position = (cols - 1 - viewer_col) / cols if cols > 0 else 0
                        elif animation_type == "opacity-northeast":
                            position = ((rows - 1 - viewer_row) + viewer_col) / (rows + cols) if (rows + cols) > 0 else 0
                        elif animation_type == "opacity-northwest":
                            position = ((rows - 1 - viewer_row) + (cols - 1 - viewer_col)) / (rows + cols) if (rows + cols) > 0 else 0
                        elif animation_type == "opacity-southeast":
                            position = (viewer_row + viewer_col) / (rows + cols) if (rows + cols) > 0 else 0
                        elif animation_type == "opacity-southwest":
                            position = (viewer_row + (cols - 1 - viewer_col)) / (rows + cols) if (rows + cols) > 0 else 0
                        
                        inflation_start = position * 0.5
                        deflation_start = 0.5 + position * 0.5
                        key_times = f"0; {inflation_start}; 0.5; {deflation_start}; 1"
                        values = "0; 0; 1; 1; 0"
                        svg_content += f'<animate attributeName="opacity" keyTimes="{key_times}" values="{values}" dur="{duration}s" repeatCount="indefinite"/>\n'
                    svg_content += f'<use href="#hexagon"/>\n</g>\n'
                else:
                    svg_content += f'<g transform="translate({x},{y})">\n<use href="#hexagon"/>\n</g>\n'
    
    if rotation != 0:
        svg_content += '\n</g>\n'
    if animate_enabled and animation_type and animation_type.startswith("move-"):
        svg_content += '\n</g>\n'
    svg_content += '\n</g>\n</svg>'
    return svg_content

def generate_svg(width, height, corners, tile_size, rotation, fill, stroke, stroke_width, animate=None, duration=1.0, padding=3):
    """Generate the full SVG content with tiled shapes."""
    if corners == 3:
        return generate_triangular_tiling_svg(width, height, tile_size, rotation, fill, stroke, stroke_width, animate, duration)
    elif corners == 4:
        return generate_square_tiling(width, height, tile_size, rotation, fill, stroke, stroke_width, animate, duration)
    elif corners == 6:
        return generate_hexagonal_tiling(width, height, tile_size, rotation, fill, stroke, stroke_width, animate, duration)
    else:
        raise ValueError("Number of corners must be 3, 4, or 6.")

def generate_triangular_tiling(width, height, size, rotation, fill, stroke, stroke_width, animate=None, duration=1.0, padding=3):
    """Generate a RAWR file with a triangular tiling pattern that has no holes or overlaps."""
    animate_enabled = animate is not None
    animation_type = normalize_animation_type(animate) if animate_enabled else None
    
    glaxnimate_data = {
        "assets": {
            "__type__": "Assets",
            "colors": {"__type__": "NamedColorList", "name": "", "uuid": str(uuid.uuid4()), "values": []},
            "compositions": {"__type__": "CompositionList", "name": "", "uuid": str(uuid.uuid4()), "values": []},
            "fonts": {"__type__": "FontList", "name": "", "uuid": str(uuid.uuid4()), "values": []},
            "gradient_colors": {"__type__": "GradientColorsList", "name": "", "uuid": str(uuid.uuid4()), "values": []},
            "gradients": {"__type__": "GradientList", "name": "", "uuid": str(uuid.uuid4()), "values": []},
            "images": {"__type__": "BitmapList", "name": "", "uuid": str(uuid.uuid4()), "values": []},
            "name": "",
            "uuid": str(uuid.uuid4())
        },
        "format": {"format_version": 8, "generator": "Glaxnimate", "generator_version": "0.5.4+appimage-dc26f367"},
        "info": {"author": "", "description": "", "keywords": []},
        "metadata": {}
    }
    
    triangle_height = size * math.sqrt(3) / 2
    expanded_width, expanded_height = calculate_expanded_dimensions(width, height, rotation)
    
    horizontal_spacing = size / 2
    vertical_spacing = triangle_height
    
    cols = math.ceil(expanded_width / horizontal_spacing) + 4
    rows = math.ceil(expanded_height / vertical_spacing) + 4
    
    start_x = (expanded_width - (cols-1) * horizontal_spacing) / 2
    start_y = (expanded_height - (rows-1) * vertical_spacing) / 2
    
    grid_uuid = str(uuid.uuid4())
    grid_composition = {
        "__type__": "Composition",
        "animation": {"__type__": "AnimationContainer", "first_frame": 0, "last_frame": int(duration * 60)},
        "fps": 60, "group_color": "#00000000", "height": expanded_height, "locked": False,
        "name": "Triangle Grid", "shapes": [], "uuid": grid_uuid, "visible": True, "width": expanded_width
    }
    
    upright_triangle_uuid = str(uuid.uuid4())
    upright_triangle_composition = {
        "__type__": "Composition",
        "animation": {"__type__": "AnimationContainer", "first_frame": 0, "last_frame": int(duration * 60)},
        "fps": 60, "group_color": "#00000000", "height": triangle_height, "locked": False,
        "name": "Upright Triangle",
        "shapes": [{
            "__type__": "Layer",
            "animation": {"__type__": "AnimationContainer", "first_frame": 0, "last_frame": int(duration * 60)},
            "auto_orient": False, "group_color": "#00000000", "locked": False,
            "mask": {"__type__": "MaskSettings", "inverted": False, "mask": "NoMask"},
            "name": "Tile", "opacity": {"value": 1}, "parent": None, "render": True,
            "shapes": [{
                "__type__": "Group", "auto_orient": False, "group_color": "#00000000", "locked": False, "name": "Path", "opacity": {"value": 1},
                "shapes": [
                    {"__type__": "Fill", "color": {"value": fill}, "fill_rule": "NonZero", "group_color": "#00000000", "locked": False, "name": "Fill", "opacity": {"value": 1}, "use": None, "uuid": str(uuid.uuid4()), "visible": True},
                    {"__type__": "Stroke", "cap": "ButtCap", "color": {"value": stroke}, "group_color": "#00000000", "join": "MiterJoin", "locked": False, "miter_limit": 4, "name": "Stroke", "opacity": {"value": 1}, "use": None, "uuid": str(uuid.uuid4()), "visible": True, "width": {"value": stroke_width}},
                    {"__type__": "Path", "closed": True, "group_color": "#00000000", "locked": False, "name": "Path", "reversed": False,
                     "shape": {"value": {"closed": True, "points": [
                         {"pos": {"x": size/2, "y": 0}, "tan_in": {"x": size/2, "y": 0}, "tan_out": {"x": size/2, "y": 0}, "type": 0},
                         {"pos": {"x": size, "y": triangle_height}, "tan_in": {"x": size, "y": triangle_height}, "tan_out": {"x": size, "y": triangle_height}, "type": 1},
                         {"pos": {"x": 0, "y": triangle_height}, "tan_in": {"x": 0, "y": triangle_height}, "tan_out": {"x": 0, "y": triangle_height}, "type": 1}
                     ]}}, "uuid": str(uuid.uuid4()), "visible": True}
                ],
                "transform": {"__type__": "Transform", "anchor_point": {"value": {"x": size/2, "y": triangle_height/2}}, "position": {"value": {"x": size/2, "y": triangle_height/2}}, "rotation": {"value": 0}, "scale": {"value": {"x": 1, "y": 1}}},
                "uuid": str(uuid.uuid4()), "visible": True
            }],
            "transform": {"__type__": "Transform", "anchor_point": {"value": {"x": size/2, "y": triangle_height/2}}, "position": {"value": {"x": size/2, "y": triangle_height/2}}, "rotation": {"value": 0}, "scale": {"value": {"x": 1, "y": 1}}},
            "uuid": str(uuid.uuid4()), "visible": True
        }],
        "uuid": upright_triangle_uuid, "visible": True, "width": size
    }
    
    inverted_triangle_uuid = str(uuid.uuid4())
    inverted_triangle_composition = {
        "__type__": "Composition",
        "animation": {"__type__": "AnimationContainer", "first_frame": 0, "last_frame": int(duration * 60)},
        "fps": 60, "group_color": "#00000000", "height": triangle_height, "locked": False,
        "name": "Inverted Triangle",
        "shapes": [{
            "__type__": "Layer",
            "animation": {"__type__": "AnimationContainer", "first_frame": 0, "last_frame": int(duration * 60)},
            "auto_orient": False, "group_color": "#00000000", "locked": False,
            "mask": {"__type__": "MaskSettings", "inverted": False, "mask": "NoMask"},
            "name": "Tile", "opacity": {"value": 1}, "parent": None, "render": True,
            "shapes": [{
                "__type__": "Group", "auto_orient": False, "group_color": "#00000000", "locked": False, "name": "Path", "opacity": {"value": 1},
                "shapes": [
                    {"__type__": "Fill", "color": {"value": fill}, "fill_rule": "NonZero", "group_color": "#00000000", "locked": False, "name": "Fill", "opacity": {"value": 1}, "use": None, "uuid": str(uuid.uuid4()), "visible": True},
                    {"__type__": "Stroke", "cap": "ButtCap", "color": {"value": stroke}, "group_color": "#00000000", "join": "MiterJoin", "locked": False, "miter_limit": 4, "name": "Stroke", "opacity": {"value": 1}, "use": None, "uuid": str(uuid.uuid4()), "visible": True, "width": {"value": stroke_width}},
                    {"__type__": "Path", "closed": True, "group_color": "#00000000", "locked": False, "name": "Path", "reversed": False,
                     "shape": {"value": {"closed": True, "points": [
                         {"pos": {"x": 0, "y": 0}, "tan_in": {"x": 0, "y": 0}, "tan_out": {"x": 0, "y": 0}, "type": 0},
                         {"pos": {"x": size, "y": 0}, "tan_in": {"x": size, "y": 0}, "tan_out": {"x": size, "y": 0}, "type": 1},
                         {"pos": {"x": size/2, "y": triangle_height}, "tan_in": {"x": size/2, "y": triangle_height}, "tan_out": {"x": size/2, "y": triangle_height}, "type": 1}
                     ]}}, "uuid": str(uuid.uuid4()), "visible": True}
                ],
                "transform": {"__type__": "Transform", "anchor_point": {"value": {"x": size/2, "y": triangle_height/2}}, "position": {"value": {"x": size/2, "y": triangle_height/2}}, "rotation": {"value": 0}, "scale": {"value": {"x": 1, "y": 1}}},
                "uuid": str(uuid.uuid4()), "visible": True
            }],
            "transform": {"__type__": "Transform", "anchor_point": {"value": {"x": size/2, "y": triangle_height/2}}, "position": {"value": {"x": size/2, "y": triangle_height/2}}, "rotation": {"value": 0}, "scale": {"value": {"x": 1, "y": 1}}},
            "uuid": str(uuid.uuid4()), "visible": True
        }],
        "uuid": inverted_triangle_uuid, "visible": True, "width": size
    }
    
    if animate_enabled and (animation_type == "scale" or animation_type is None):
        upright_triangle_composition["shapes"][0]["transform"]["scale"] = get_scale_keyframes(animate_enabled, animation_type, 0, 0, 1, 1, duration)
        inverted_triangle_composition["shapes"][0]["transform"]["scale"] = get_scale_keyframes(animate_enabled, animation_type, 0, 0, 1, 1, duration)
    
    for row in range(rows):
        for col in range(cols):
            x = start_x + col * horizontal_spacing
            y = start_y + row * vertical_spacing
            center_x = x + size/2
            center_y = y + triangle_height/2
            x_main = center_x - expanded_width/2 + width/2
            y_main = center_y - expanded_height/2 + height/2
            inverted = (row + col) % 2 == 1
            
            if is_triangle_inside_after_rotation(x_main, y_main, size, inverted, width, height, rotation):
                triangle_uuid = inverted_triangle_uuid if inverted else upright_triangle_uuid
                triangle_name = f"Inverted Triangle {row*cols + col + 1}" if inverted else f"Upright Triangle {row*cols + col + 1}"
                
                precomp_layer = {
                    "__type__": "PreCompLayer", "composition": triangle_uuid, "group_color": "#00000000", "locked": False,
                    "name": triangle_name, "opacity": {"value": 1}, "size": {"height": triangle_height, "width": size},
                    "timing": {"__type__": "StretchableTime", "start_time": 0, "stretch": 1},
                    "transform": {
                        "__type__": "Transform",
                        "anchor_point": {"value": {"x": size/2, "y": triangle_height/2}},
                        "position": {"value": {"x": x + size/2, "y": y + triangle_height/2}},
                        "rotation": {"value": 0}, "scale": {"value": {"x": 1, "y": 1}}
                    },
                    "uuid": str(uuid.uuid4()), "visible": True
                }
                
                if animate_enabled and animation_type and animation_type.startswith("scale-"):
                    final_x, final_y = rotate_point(x_main, y_main, width/2, height/2, rotation)
                    viewer_row = final_y / vertical_spacing
                    viewer_col = final_x / horizontal_spacing
                    precomp_layer["transform"]["scale"] = get_scale_keyframes(animate_enabled, animation_type, viewer_row, viewer_col, rows, cols, duration)
                
                if animate_enabled and animation_type and (animation_type.startswith("opacity-") or animation_type == "opacity"):
                    final_x, final_y = rotate_point(x_main, y_main, width/2, height/2, rotation)
                    viewer_row = final_y / vertical_spacing
                    viewer_col = final_x / horizontal_spacing
                    precomp_layer["opacity"] = get_opacity_keyframes(animate_enabled, animation_type, viewer_row, viewer_col, rows, cols, duration)
                
                grid_composition["shapes"].append(precomp_layer)
    
    main_uuid = str(uuid.uuid4())
    main_composition = {
        "__type__": "Composition",
        "animation": {"__type__": "AnimationContainer", "first_frame": 0, "last_frame": int(duration * 60)},
        "fps": 60, "group_color": "#00000000", "height": height, "locked": False, "name": "Main Composition",
        "shapes": [{
            "__type__": "PreCompLayer", "composition": grid_uuid, "group_color": "#00000000", "locked": False,
            "name": "Triangle Grid Layer", "opacity": {"value": 1}, "size": {"height": expanded_height, "width": expanded_width},
            "timing": {"__type__": "StretchableTime", "start_time": 0, "stretch": 1},
            "transform": {
                "__type__": "Transform", "anchor_point": {"value": {"x": expanded_width/2, "y": expanded_height/2}},
                "position": {"value": {"x": width/2, "y": height/2}}, "rotation": {"value": rotation}, "scale": {"value": {"x": 1, "y": 1}}
            },
            "uuid": str(uuid.uuid4()), "visible": True
        }],
        "uuid": main_uuid, "visible": True, "width": width
    }
    
    if animate_enabled and animation_type and animation_type.startswith("move-"):
        main_composition["shapes"][0]["transform"]["position"] = get_move_keyframes(animate_enabled, animation_type, width, height, duration)
    
    glaxnimate_data["assets"]["compositions"]["values"].extend([main_composition, upright_triangle_composition, inverted_triangle_composition, grid_composition])
    return glaxnimate_data

def generate_rawr_square_tiling(width, height, corners, tile_size, rotation, fill, stroke, stroke_width, animate=None, duration=1.0, padding=3):
    """Generate a RAWR file with a grid of animated square tiles filling the entire canvas."""
    animate_enabled = animate is not None
    animation_type = normalize_animation_type(animate) if animate_enabled else None
    
    glaxnimate_data = {
        "assets": {
            "__type__": "Assets",
            "colors": {"__type__": "NamedColorList", "name": "", "uuid": str(uuid.uuid4()), "values": []},
            "compositions": {"__type__": "CompositionList", "name": "", "uuid": str(uuid.uuid4()), "values": []},
            "fonts": {"__type__": "FontList", "name": "", "uuid": str(uuid.uuid4()), "values": []},
            "gradient_colors": {"__type__": "GradientColorsList", "name": "", "uuid": str(uuid.uuid4()), "values": []},
            "gradients": {"__type__": "GradientList", "name": "", "uuid": str(uuid.uuid4()), "values": []},
            "images": {"__type__": "BitmapList", "name": "", "uuid": str(uuid.uuid4()), "values": []},
            "name": "", "uuid": str(uuid.uuid4())
        },
        "format": {"format_version": 8, "generator": "Glaxnimate", "generator_version": "0.5.4+appimage-dc26f367"},
        "info": {"author": "", "description": "", "keywords": []}, "metadata": {}
    }
    
    canvas_diagonal = math.sqrt(width**2 + height**2)
    expanded_width = canvas_diagonal
    expanded_height = canvas_diagonal

    cols = math.ceil(expanded_width / tile_size) + 4
    rows = math.ceil(expanded_height / tile_size) + 4
    
    start_x = (expanded_width - (cols-1) * tile_size) / 2
    start_y = (expanded_height - (rows-1) * tile_size) / 2
    
    grid_uuid = str(uuid.uuid4())
    grid_composition = {
        "__type__": "Composition",
        "animation": {"__type__": "AnimationContainer", "first_frame": 0, "last_frame": int(duration * 60)},
        "fps": 60, "group_color": "#00000000", "height": expanded_height, "locked": False,
        "name": "Square Grid", "shapes": [], "uuid": grid_uuid, "visible": True, "width": expanded_width
    }
    
    tile_uuid = str(uuid.uuid4())
    tile_composition = {
        "__type__": "Composition",
        "animation": {"__type__": "AnimationContainer", "first_frame": 0, "last_frame": int(duration * 60)},
        "fps": 60, "group_color": "#00000000", "height": tile_size, "locked": False, "name": "Tile",
        "shapes": [{
            "__type__": "Layer",
            "animation": {"__type__": "AnimationContainer", "first_frame": 0, "last_frame": int(duration * 60)},
            "auto_orient": False, "group_color": "#00000000", "locked": False,
            "mask": {"__type__": "MaskSettings", "inverted": False, "mask": "NoMask"},
            "name": "Tile", "opacity": {"value": 1}, "parent": None, "render": True,
            "shapes": [{
                "__type__": "Layer",
                "animation": {"__type__": "AnimationContainer", "first_frame": 0, "last_frame": int(duration * 60)},
                "auto_orient": False, "group_color": "#00000000", "locked": False,
                "mask": {"__type__": "MaskSettings", "inverted": False, "mask": "NoMask"},
                "name": "Rectangle", "opacity": {"value": 1}, "parent": None, "render": True,
                "shapes": [
                    {"__type__": "Fill", "color": {"value": fill}, "fill_rule": "NonZero", "group_color": "#00000000", "locked": False, "name": "Fill", "opacity": {"value": 1}, "use": None, "uuid": str(uuid.uuid4()), "visible": True},
                    {"__type__": "Stroke", "cap": "ButtCap", "color": {"value": stroke}, "group_color": "#00000000", "join": "MiterJoin", "locked": False, "miter_limit": 4, "name": "Stroke", "opacity": {"value": 1}, "use": None, "uuid": str(uuid.uuid4()), "visible": True, "width": {"value": stroke_width}},
                    {"__type__": "Rect", "group_color": "#00000000", "locked": False, "name": "Rectangle", "position": {"value": {"x": 0, "y": 0}}, "reversed": False, "rounded": {"value": 0}, "size": {"value": {"height": tile_size, "width": tile_size}}, "uuid": str(uuid.uuid4()), "visible": True}
                ],
                "transform": {"__type__": "Transform", "anchor_point": {"value": {"x": 0, "y": 0}}, "position": {"value": {"x": tile_size/2, "y": tile_size/2}}, "rotation": {"value": 0}, "scale": {"value": {"x": 1, "y": 1}}},
                "uuid": str(uuid.uuid4()), "visible": True
            }],
            "transform": {"__type__": "Transform", "anchor_point": {"value": {"x": tile_size/2, "y": tile_size/2}}, "position": {"value": {"x": tile_size/2, "y": tile_size/2}}, "rotation": {"value": 0}, "scale": {"value": {"x": 1, "y": 1}}},
            "uuid": str(uuid.uuid4()), "visible": True
        }],
        "uuid": tile_uuid, "visible": True, "width": tile_size
    }
    
    if animate_enabled and (animation_type == "scale" or animation_type is None):
        tile_composition["shapes"][0]["transform"]["scale"] = get_scale_keyframes(animate_enabled, animation_type, 0, 0, 1, 1, duration)
    
    for row in range(rows):
        for col in range(cols):
            x = start_x + col * tile_size
            y = start_y + row * tile_size
            center_x = x + tile_size/2
            center_y = y + tile_size/2
            x_main = center_x - expanded_width/2 + width/2
            y_main = center_y - expanded_height/2 + height/2
            
            if is_square_inside_after_rotation(x_main, y_main, tile_size, width, height, rotation):
                precomp_layer = {
                    "__type__": "PreCompLayer", "composition": tile_uuid, "group_color": "#00000000", "locked": False,
                    "name": f"Tile {row*cols + col + 1}", "opacity": {"value": 1}, "size": {"height": tile_size, "width": tile_size},
                    "timing": {"__type__": "StretchableTime", "start_time": 0, "stretch": 1},
                    "transform": {
                        "__type__": "Transform", "anchor_point": {"value": {"x": tile_size/2, "y": tile_size/2}},
                        "position": {"value": {"x": x + tile_size/2, "y": y + tile_size/2}}, "rotation": {"value": 0}, "scale": {"value": {"x": 1, "y": 1}}
                    },
                    "uuid": str(uuid.uuid4()), "visible": True
                }
                
                if animate_enabled and animation_type and animation_type.startswith("scale-"):
                    final_x, final_y = rotate_point(x_main, y_main, width/2, height/2, rotation)
                    viewer_row = final_y / tile_size
                    viewer_col = final_x / tile_size
                    precomp_layer["transform"]["scale"] = get_scale_keyframes(animate_enabled, animation_type, viewer_row, viewer_col, rows, cols, duration)
                
                if animate_enabled and animation_type and (animation_type.startswith("opacity-") or animation_type == "opacity"):
                    final_x, final_y = rotate_point(x_main, y_main, width/2, height/2, rotation)
                    viewer_row = final_y / tile_size
                    viewer_col = final_x / tile_size
                    precomp_layer["opacity"] = get_opacity_keyframes(animate_enabled, animation_type, viewer_row, viewer_col, rows, cols, duration)
                
                grid_composition["shapes"].append(precomp_layer)
    
    main_uuid = str(uuid.uuid4())
    main_composition = {
        "__type__": "Composition",
        "animation": {"__type__": "AnimationContainer", "first_frame": 0, "last_frame": int(duration * 60)},
        "fps": 60, "group_color": "#00000000", "height": height, "locked": False, "name": "Main Composition",
        "shapes": [{
            "__type__": "PreCompLayer", "composition": grid_uuid, "group_color": "#00000000", "locked": False,
            "name": "Square Grid Layer", "opacity": {"value": 1}, "size": {"height": expanded_height, "width": expanded_width},
            "timing": {"__type__": "StretchableTime", "start_time": 0, "stretch": 1},
            "transform": {
                "__type__": "Transform", "anchor_point": {"value": {"x": expanded_width/2, "y": expanded_height/2}},
                "position": {"value": {"x": width/2, "y": height/2}}, "rotation": {"value": rotation}, "scale": {"value": {"x": 1, "y": 1}}
            },
            "uuid": str(uuid.uuid4()), "visible": True
        }],
        "uuid": main_uuid, "visible": True, "width": width
    }
    
    if animate_enabled and animation_type and animation_type.startswith("move-"):
        main_composition["shapes"][0]["transform"]["position"] = get_move_keyframes(animate_enabled, animation_type, width, height, duration)
    
    glaxnimate_data["assets"]["compositions"]["values"].extend([main_composition, tile_composition, grid_composition])
    return glaxnimate_data

def generate_rawr_hexagonal_tiling(width, height, corners, tile_size, rotation, fill, stroke, stroke_width, animate=None, duration=1.0, padding=3):
    """Generate a RAWR file with a hexagonal tiling pattern that has no holes or overlaps."""
    animate_enabled = animate is not None
    animation_type = normalize_animation_type(animate) if animate_enabled else None
    
    glaxnimate_data = {
        "assets": {
            "__type__": "Assets",
            "colors": {"__type__": "NamedColorList", "name": "", "uuid": str(uuid.uuid4()), "values": []},
            "compositions": {"__type__": "CompositionList", "name": "", "uuid": str(uuid.uuid4()), "values": []},
            "fonts": {"__type__": "FontList", "name": "", "uuid": str(uuid.uuid4()), "values": []},
            "gradient_colors": {"__type__": "GradientColorsList", "name": "", "uuid": str(uuid.uuid4()), "values": []},
            "gradients": {"__type__": "GradientList", "name": "", "uuid": str(uuid.uuid4()), "values": []},
            "images": {"__type__": "BitmapList", "name": "", "uuid": str(uuid.uuid4()), "values": []},
            "name": "", "uuid": str(uuid.uuid4())
        },
        "format": {"format_version": 8, "generator": "Glaxnimate", "generator_version": "0.5.4+appimage-dc26f367"},
        "info": {"author": "", "description": "", "keywords": []}, "metadata": {}
    }
    
    hex_radius = tile_size
    horizontal_spacing = hex_radius * math.sqrt(3)
    vertical_spacing = hex_radius * 1.5
    
    expanded_width, expanded_height = calculate_expanded_dimensions(width, height, rotation)
    cols = math.ceil(expanded_width / horizontal_spacing) + 2
    rows = math.ceil(expanded_height / vertical_spacing) + 2
    
    start_x = (expanded_width - (cols-1) * horizontal_spacing) / 2
    start_y = (expanded_height - (rows-1) * vertical_spacing) / 2
    
    grid_uuid = str(uuid.uuid4())
    grid_composition = {
        "__type__": "Composition",
        "animation": {"__type__": "AnimationContainer", "first_frame": 0, "last_frame": int(duration * 60)},
        "fps": 60, "group_color": "#00000000", "height": expanded_height, "locked": False,
        "name": "Hexagon Grid", "shapes": [], "uuid": grid_uuid, "visible": True, "width": expanded_width
    }
    
    tile_uuid = str(uuid.uuid4())
    hex_composition = {
        "__type__": "Composition",
        "animation": {"__type__": "AnimationContainer", "first_frame": 0, "last_frame": int(duration * 60)},
        "fps": 60, "group_color": "#00000000", "height": hex_radius * 2, "locked": False, "name": "Tile",
        "shapes": [{
            "__type__": "Layer",
            "animation": {"__type__": "AnimationContainer", "first_frame": 0, "last_frame": int(duration * 60)},
            "auto_orient": False, "group_color": "#00000000", "locked": False,
            "mask": {"__type__": "MaskSettings", "inverted": False, "mask": "NoMask"},
            "name": "Tile", "opacity": {"value": 1}, "parent": None, "render": True,
            "shapes": [{
                "__type__": "Group", "auto_orient": False, "group_color": "#00000000", "locked": False, "name": "PolyStar", "opacity": {"value": 1},
                "shapes": [
                    {"__type__": "Fill", "color": {"value": fill}, "fill_rule": "NonZero", "group_color": "#00000000", "locked": False, "name": "Fill", "opacity": {"value": 1}, "use": None, "uuid": str(uuid.uuid4()), "visible": True},
                    {"__type__": "Stroke", "cap": "ButtCap", "color": {"value": stroke}, "group_color": "#00000000", "join": "MiterJoin", "locked": False, "miter_limit": 4, "name": "Stroke", "opacity": {"value": 1}, "use": None, "uuid": str(uuid.uuid4()), "visible": True, "width": {"value": stroke_width}},
                    {"__type__": "PolyStar", "angle": {"value": 180}, "group_color": "#00000000", "inner_radius": {"value": hex_radius}, "inner_roundness": {"value": 0}, "locked": False, "name": "PolyStar", "outer_radius": {"value": hex_radius}, "outer_roundness": {"value": 0}, "points": {"value": 6}, "position": {"value": {"x": 0, "y": 0}}, "reversed": False, "type": "Polygon", "uuid": str(uuid.uuid4()), "visible": True}
                ],
                "transform": {"__type__": "Transform", "anchor_point": {"value": {"x": 0, "y": 0}}, "position": {"value": {"x": hex_radius, "y": hex_radius}}, "rotation": {"value": 0}, "scale": {"value": {"x": 1, "y": 1}}},
                "uuid": str(uuid.uuid4()), "visible": True
            }],
            "transform": {"__type__": "Transform", "anchor_point": {"value": {"x": hex_radius, "y": hex_radius}}, "position": {"value": {"x": hex_radius, "y": hex_radius}}, "rotation": {"value": 0}, "scale": {"value": {"x": 1, "y": 1}}},
            "uuid": str(uuid.uuid4()), "visible": True
        }],
        "uuid": tile_uuid, "visible": True, "width": hex_radius * 2
    }
    
    if animate_enabled and (animation_type == "scale" or animation_type is None):
        hex_composition["shapes"][0]["transform"]["scale"] = get_scale_keyframes(animate_enabled, animation_type, 0, 0, 1, 1, duration)
    
    for row in range(rows):
        for col in range(cols):
            x = start_x + col * horizontal_spacing
            y = start_y + row * vertical_spacing
            if row % 2 == 1:
                x += horizontal_spacing / 2
            
            center_x = x + hex_radius
            center_y = y + hex_radius
            x_main = center_x - expanded_width/2 + width/2
            y_main = center_y - expanded_height/2 + height/2
            
            if is_hexagon_inside_after_rotation(x_main, y_main, hex_radius, width, height, rotation):
                precomp_layer = {
                    "__type__": "PreCompLayer", "composition": tile_uuid, "group_color": "#00000000", "locked": False,
                    "name": f"Composition Layer {row*cols + col + 1}", "opacity": {"value": 1},
                    "size": {"height": hex_radius * 2, "width": hex_radius * 2},
                    "timing": {"__type__": "StretchableTime", "start_time": 0, "stretch": 1},
                    "transform": {
                        "__type__": "Transform", "anchor_point": {"value": {"x": hex_radius, "y": hex_radius}},
                        "position": {"value": {"x": x + hex_radius, "y": y + hex_radius}}, "rotation": {"value": 0}, "scale": {"value": {"x": 1, "y": 1}}
                    },
                    "uuid": str(uuid.uuid4()), "visible": True
                }
                
                if animate_enabled and animation_type and animation_type.startswith("scale-"):
                    final_x, final_y = rotate_point(x_main, y_main, width/2, height/2, rotation)
                    viewer_row = final_y / vertical_spacing
                    viewer_col = final_x / horizontal_spacing
                    precomp_layer["transform"]["scale"] = get_scale_keyframes(animate_enabled, animation_type, viewer_row, viewer_col, rows, cols, duration)
                
                if animate_enabled and animation_type and (animation_type.startswith("opacity-") or animation_type == "opacity"):
                    final_x, final_y = rotate_point(x_main, y_main, width/2, height/2, rotation)
                    viewer_row = final_y / vertical_spacing
                    viewer_col = final_x / horizontal_spacing
                    precomp_layer["opacity"] = get_opacity_keyframes(animate_enabled, animation_type, viewer_row, viewer_col, rows, cols, duration)
                
                grid_composition["shapes"].append(precomp_layer)
    
    main_uuid = str(uuid.uuid4())
    main_composition = {
        "__type__": "Composition",
        "animation": {"__type__": "AnimationContainer", "first_frame": 0, "last_frame": int(duration * 60)},
        "fps": 60, "group_color": "#00000000", "height": height, "locked": False, "name": "Composition",
        "shapes": [{
            "__type__": "PreCompLayer", "composition": grid_uuid, "group_color": "#00000000", "locked": False,
            "name": "Hexagon Grid Layer", "opacity": {"value": 1}, "size": {"height": expanded_height, "width": expanded_width},
            "timing": {"__type__": "StretchableTime", "start_time": 0, "stretch": 1},
            "transform": {
                "__type__": "Transform", "anchor_point": {"value": {"x": expanded_width/2, "y": expanded_height/2}},
                "position": {"value": {"x": width/2, "y": height/2}}, "rotation": {"value": rotation}, "scale": {"value": {"x": 1, "y": 1}}
            },
            "uuid": str(uuid.uuid4()), "visible": True
        }],
        "uuid": main_uuid, "visible": True, "width": width
    }
    
    if animate_enabled and animation_type and animation_type.startswith("move-"):
        main_composition["shapes"][0]["transform"]["position"] = get_move_keyframes(animate_enabled, animation_type, width, height, duration)
    
    glaxnimate_data["assets"]["compositions"]["values"].extend([main_composition, hex_composition, grid_composition])
    return glaxnimate_data

def generate_rawr(width, height, corners, tile_size, rotation, fill, stroke, stroke_width, animate=None, duration=1.0, padding=3):
    """Generate the full RAWR content with tiled shapes."""
    if corners == 3:
        return generate_triangular_tiling(width, height, tile_size, rotation, fill, stroke, stroke_width, animate, duration, padding)
    elif corners == 4:
        return generate_rawr_square_tiling(width, height, corners, tile_size, rotation, fill, stroke, stroke_width, animate, duration, padding)
    elif corners == 6:
        return generate_rawr_hexagonal_tiling(width, height, corners, tile_size, rotation, fill, stroke, stroke_width, animate, duration, padding)
    else:
        raise ValueError("Number of corners must be 3, 4, or 6.")

class CustomHelpParser(argparse.ArgumentParser):
    def print_help(self):
        super().print_help()

    def print_choices(self):
        print("Available choices:")
        for action in self._actions:
            if hasattr(action, 'choices') and action.choices:
                options = ', '.join(action.option_strings)
                choices = ', '.join(str(c) for c in action.choices)
                print(f"{options}: {choices}")
        anim_choices = generate_animation_choices()
        choice_str = ', '.join(anim_choices)
        print("-a, --animation:", choice_str)


def main():
    parser = CustomHelpParser(description="Generate an SVG, HTML, or RAWR file with tiled shapes.")
    parser.add_argument('-w', '--width', type=int, default=1280, help="Width of the canvas (default: 1280)")
    parser.add_argument('-H', '--height', type=int, default=720, help="Height of the canvas (default: 720)")
    parser.add_argument('-c', '--corners', type=int, choices=[3, 4, 6], default=3, required=False, help="Number of corners of the tile (3, 4, or 6)")
    parser.add_argument('-s', '--tile_size', type=float, default=50, help="Size of each tile (default: 50)")
    parser.add_argument('-r', '--rotation', type=float, default=0, help="Rotation angle in degrees (default: 0)")
    parser.add_argument('-f', '--fill', type=str, default="white", help="Fill color of the tiles (default: white)")
    parser.add_argument('-t', '--stroke', type=str, default="black", help="Stroke color of the tiles (default: black)")
    parser.add_argument('-d', '--stroke_width', type=float, default=1, help="Stroke width of the tiles (default: 1)")
    parser.add_argument('-o', '--output', type=str, default="output", help="Output file name without extension (default: output)")
    parser.add_argument('-F', '--format', type=str, choices=["svg", "rawr", "html"], default="svg", help="Output format (svg, rawr, or html) (default: svg)")
    parser.add_argument('-a', '--animate', nargs='?', const='scale', metavar='(scale,opacity,move)-direction', help='-a (scale,opacity,move)-direction')
    parser.add_argument('-D', '--duration', type=float, default=1.0, help="Duration of the whole animation in seconds (default: 1.0)")
    parser.add_argument('-p', '--padding', type=int, default=3, required=False, help="Extra tile rows/columns per side (default: 3)")
    parser.add_argument('--choices', action='store_true', help='Show available choices for animation types.')

    args = parser.parse_args()

    if args.choices:
        parser.print_choices()
        return

    anim_choices = generate_animation_choices()
    if args.animate is not None and args.animate not in anim_choices:
        parser.error(f"Invalid value for --animate: {args.animate!r}")

    args.animate = normalize_animation_type(args.animate)

    if args.format.lower() == "svg":
        svg_content = generate_svg(args.width, args.height, args.corners, args.tile_size, args.rotation, args.fill, args.stroke, args.stroke_width, args.animate, args.duration, args.padding)
        output_file = f"{args.output}.svg"
        with open(output_file, 'w') as f:
            f.write(svg_content)
        print(f"SVG file '{output_file}' generated successfully.")

    elif args.format.lower() == "html":
        svg_content = generate_svg(args.width, args.height, args.corners, args.tile_size, args.rotation, args.fill, args.stroke, args.stroke_width, args.animate, args.duration, args.padding)
        html_content = f"<html><body>\n{svg_content}\n</body></html>"
        output_file = f"{args.output}.html"
        with open(output_file, 'w') as f:
            f.write(html_content)
        print(f"HTML file '{output_file}' generated successfully.")

    elif args.format.lower() == "rawr":
        glaxnimate_data = generate_rawr(args.width, args.height, args.corners, args.tile_size, args.rotation, args.fill, args.stroke, args.stroke_width, args.animate, args.duration, args.padding)
        output_file = f"{args.output}.rawr"
        with open(output_file, 'w') as f:
            json.dump(glaxnimate_data, f, indent=4)
        print(f"RAWR file '{output_file}' generated successfully.")

if __name__ == "__main__":
    main()

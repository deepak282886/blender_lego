# Complete LEGO Blender System - Asset Creation & Technical Specifications

# Part 1: Technical Specifications

## Universal Measurements and Grid System

### Base Unit Definition
- **1 LU (LEGO Unit)** = 8mm in real world
- **1 Stud spacing** = 1 LU = 8mm
- **1 Brick height** = 1.2 LU = 9.6mm
- **1 Plate height** = 0.4 LU = 3.2mm (1/3 of brick height)
- **Stud diameter** = 0.6 LU = 4.8mm
- **Stud height** = 0.225 LU = 1.8mm
- **Wall thickness** = 0.2 LU = 1.6mm

### Coordinate System
- **Origin (0, 0, 0)**: Bottom-left corner of the element
- **X-axis**: Length direction (left to right)
- **Y-axis**: Width direction (front to back)
- **Z-axis**: Height direction (bottom to top)
- **Grid alignment**: All positions snap to 0.5 LU increments

### Standard Element Dimensions
```
Element Type    | X (Length) | Y (Width) | Z (Height)
----------------|------------|-----------|------------
1x1 Brick       | 1.0 LU     | 1.0 LU    | 1.2 LU
2x4 Brick       | 4.0 LU     | 2.0 LU    | 1.2 LU
1x1 Plate       | 1.0 LU     | 1.0 LU    | 0.4 LU
2x4 Plate       | 4.0 LU     | 2.0 LU    | 0.4 LU
```

## Connection Point System

### Stud Positions (Top Connection Points)
- **Stud Grid**: Placed at 1 LU intervals
- **First stud position**: (0.5 LU, 0.5 LU, Z_top)
- **Stud naming**: Stud_X_Y (e.g., Stud_0_0, Stud_1_0)

Example for 2x4 brick:
```
Stud positions (top view):
Y↑
1 | [Stud_0_1] [Stud_1_1] [Stud_2_1] [Stud_3_1]
0 | [Stud_0_0] [Stud_1_0] [Stud_2_0] [Stud_3_0]
  +----------------------------------------→ X
    0         1         2         3         4
```

### Tube Positions (Bottom Connection Points)
- **Standard bricks**: Tubes under each stud position
- **Tube offset**: -0.1 LU from bottom surface
- **Tube naming**: Tube_X_Y (matching stud positions)

### Special Elements Connection Points

#### Technic Holes
- **Hole spacing**: 1 LU intervals
- **Hole diameter**: 0.6 LU
- **Hole position**: Center at 0.6 LU height (half brick)
- **Naming**: Hole_X_Y_Z

#### Side Studs
- **Position**: 0.5 LU from edge
- **Height**: Same as top studs
- **Naming**: SideStud_[Direction]_X_Y
  - Directions: North, South, East, West

## Assembly Rules and Constraints

### Valid Connection Rules
1. **Stud-to-Tube**: A stud can only connect to a tube
2. **Overlap checking**: No two solid parts can occupy same space
3. **Minimum engagement**: At least 1 stud must be engaged
4. **Maximum overhang**: No more than 50% of piece can overhang

### Position Calculation Formula
```python
# New element position based on connection
new_position = base_element.position + connection_offset

# Connection offset calculation
connection_offset = {
    'x': (target_stud_x - source_tube_x) * LU,
    'y': (target_stud_y - source_tube_y) * LU,
    'z': base_element.height
}
```

## Rotation System

### Standard Rotations
- **Allowed rotations**: 0°, 90°, 180°, 270° (on Z-axis)
- **Rotation pivot**: Element center
- **Stud grid alignment**: Must maintain after rotation

### Rotation Matrix
```python
# 90° rotation transformation
rotated_x = -original_y + element_width
rotated_y = original_x
```

## Element Metadata Structure

### Required Metadata for Each Element
```json
{
    "element_id": "brick_2x4",
    "dimensions": {
        "length": 4.0,  // in LU
        "width": 2.0,   // in LU
        "height": 1.2   // in LU
    },
    "connection_points": {
        "studs": [
            {"id": "Stud_0_0", "position": [0.5, 0.5, 1.2]},
            {"id": "Stud_1_0", "position": [1.5, 0.5, 1.2]},
            // ... all stud positions
        ],
        "tubes": [
            {"id": "Tube_0_0", "position": [0.5, 0.5, -0.1]},
            // ... all tube positions
        ],
        "special": [
            // Any special connection points
        ]
    },
    "bounding_box": {
        "min": [0, 0, 0],
        "max": [4.0, 2.0, 1.2]
    },
    "category": "basic_brick",
    "color_slots": ["primary"],
    "physics": {
        "mass": 2.5,  // grams
        "center_of_mass": [2.0, 1.0, 0.6]
    }
}
```

## AI Assembly Instructions Format

### Placement Command Structure
```json
{
    "action": "place",
    "element": "brick_2x4",
    "position": {
        "x": 0,
        "y": 0,
        "z": 0
    },
    "rotation": 0,
    "color": "red",
    "connection": {
        "type": "stud_to_tube",
        "source": "Tube_0_0",
        "target": "Stud_2_1",
        "target_element": "baseplate_16x16"
    }
}
```

### Assembly Sequence Format
```json
{
    "build_id": "house_001",
    "steps": [
        {
            "step": 1,
            "description": "Place foundation",
            "elements": [
                {
                    "element": "plate_4x8",
                    "position": [0, 0, 0],
                    "rotation": 0,
                    "color": "gray"
                }
            ]
        },
        {
            "step": 2,
            "description": "Add walls",
            "elements": [
                // ... multiple elements
            ]
        }
    ]
}
```

## Collision Detection System

### Bounding Box Checks
```python
def check_collision(element_a, element_b):
    # AABB collision detection
    return (element_a.max_x >= element_b.min_x and
            element_a.min_x <= element_b.max_x and
            element_a.max_y >= element_b.min_y and
            element_a.min_y <= element_b.max_y and
            element_a.max_z >= element_b.min_z and
            element_a.min_z <= element_b.max_z)
```

### Connection Validation
```python
def validate_connection(source_element, target_element, connection_type):
    # Check if connection points exist
    # Verify connection types match
    # Ensure no physical overlap
    # Confirm structural stability
    return is_valid
```

## Optimization Guidelines

### Instance Management
- Use object instancing for repeated elements
- Maintain instance transformation matrices
- Group instances by type and color

### LOD (Level of Detail) System
- **LOD 0**: Full detail (studs, logos, inner structure)
- **LOD 1**: Simplified (studs only, no inner detail)
- **LOD 2**: Basic shape (no studs, simplified geometry)
- **Distance thresholds**: Switch LOD based on camera distance

### Memory Optimization
- Share geometry data across instances
- Use efficient data structures for large builds
- Implement spatial partitioning for large scenes

## File Naming Conventions

### Element Files
```
{category}_{type}_{dimensions}.blend
Examples:
- basic_brick_1x1.blend
- basic_brick_2x4.blend
- technic_beam_1x15.blend
- special_slope_45_2x2.blend
```

### Metadata Files
```
{element_file_name}_meta.json
Example:
- basic_brick_2x4_meta.json
```

---

# Part 2: Asset Creation Phases

## Phase 1: Essential Building Blocks
**Basic Bricks**
- 1x1 brick (1.0 x 1.0 x 1.2 LU)
- 1x2 brick (2.0 x 1.0 x 1.2 LU)
- 1x3 brick (3.0 x 1.0 x 1.2 LU)
- 1x4 brick (4.0 x 1.0 x 1.2 LU)
- 1x6 brick (6.0 x 1.0 x 1.2 LU)
- 1x8 brick (8.0 x 1.0 x 1.2 LU)
- 2x2 brick (2.0 x 2.0 x 1.2 LU)
- 2x3 brick (3.0 x 2.0 x 1.2 LU)
- 2x4 brick (4.0 x 2.0 x 1.2 LU)
- 2x6 brick (6.0 x 2.0 x 1.2 LU)
- 2x8 brick (8.0 x 2.0 x 1.2 LU)

**Basic Plates**
- 1x1 plate (1.0 x 1.0 x 0.4 LU)
- 1x2 plate (2.0 x 1.0 x 0.4 LU)
- 1x3 plate (3.0 x 1.0 x 0.4 LU)
- 1x4 plate (4.0 x 1.0 x 0.4 LU)
- 1x6 plate (6.0 x 1.0 x 0.4 LU)
- 1x8 plate (8.0 x 1.0 x 0.4 LU)
- 2x2 plate (2.0 x 2.0 x 0.4 LU)
- 2x3 plate (3.0 x 2.0 x 0.4 LU)
- 2x4 plate (4.0 x 2.0 x 0.4 LU)
- 2x6 plate (6.0 x 2.0 x 0.4 LU)
- 2x8 plate (8.0 x 2.0 x 0.4 LU)

## Phase 2: Common Structural Elements
**Extended Bricks**
- 2x10 brick (10.0 x 2.0 x 1.2 LU)
- 2x12 brick (12.0 x 2.0 x 1.2 LU)
- 1x10 brick (10.0 x 1.0 x 1.2 LU)
- 1x12 brick (12.0 x 1.0 x 1.2 LU)
- 1x16 brick (16.0 x 1.0 x 1.2 LU)

**Extended Plates**
- 2x10 plate (10.0 x 2.0 x 0.4 LU)
- 2x12 plate (12.0 x 2.0 x 0.4 LU)
- 2x16 plate (16.0 x 2.0 x 0.4 LU)
- 4x4 plate (4.0 x 4.0 x 0.4 LU)
- 4x6 plate (6.0 x 4.0 x 0.4 LU)
- 4x8 plate (8.0 x 4.0 x 0.4 LU)
- 4x10 plate (10.0 x 4.0 x 0.4 LU)
- 4x12 plate (12.0 x 4.0 x 0.4 LU)
- 6x6 plate (6.0 x 6.0 x 0.4 LU)
- 6x8 plate (8.0 x 6.0 x 0.4 LU)
- 6x10 plate (10.0 x 6.0 x 0.4 LU)
- 6x12 plate (12.0 x 6.0 x 0.4 LU)
- 8x8 plate (8.0 x 8.0 x 0.4 LU)
- 8x16 plate (16.0 x 8.0 x 0.4 LU)

**Corner Bricks**
- 2x2 corner brick (2.0 x 2.0 x 1.2 LU)
- 2x2 corner plate (2.0 x 2.0 x 0.4 LU)

## Phase 3: Slopes and Angles
**Basic Slopes**
- 1x2 slope 45° (2.0 x 1.0 x 1.2 LU)
- 1x3 slope 45° (3.0 x 1.0 x 1.2 LU)
- 1x4 slope 45° (4.0 x 1.0 x 1.2 LU)
- 2x2 slope 45° (2.0 x 2.0 x 1.2 LU)
- 2x3 slope 45° (3.0 x 2.0 x 1.2 LU)
- 2x4 slope 45° (4.0 x 2.0 x 1.2 LU)

**Inverted Slopes**
- 1x2 inverted slope 45° (2.0 x 1.0 x 1.2 LU)
- 1x3 inverted slope 45° (3.0 x 1.0 x 1.2 LU)
- 2x2 inverted slope 45° (2.0 x 2.0 x 1.2 LU)
- 2x3 inverted slope 45° (3.0 x 2.0 x 1.2 LU)
- 2x4 inverted slope 45° (4.0 x 2.0 x 1.2 LU)

**Wedges**
- 2x2 wedge left (2.0 x 2.0 x 1.2 LU)
- 2x2 wedge right (2.0 x 2.0 x 1.2 LU)
- 3x3 wedge left (3.0 x 3.0 x 1.2 LU)
- 3x3 wedge right (3.0 x 3.0 x 1.2 LU)
- 4x4 wedge (4.0 x 4.0 x 1.2 LU)

**Corner Slopes**
- 2x2 corner slope 45° (2.0 x 2.0 x 1.2 LU)
- 3x3 corner slope 45° (3.0 x 3.0 x 1.2 LU)

## Phase 4: Specialty Bricks
**Modified Bricks**
- 1x1 brick with stud on side (1.0 x 1.0 x 1.2 LU)
  - Side stud at: (0.0, 0.5, 0.6)
- 1x2 brick with studs on side (2.0 x 1.0 x 1.2 LU)
  - Side studs at: (0.0, 0.5, 0.6), (0.0, 1.5, 0.6)
- 1x4 brick with studs on side (4.0 x 1.0 x 1.2 LU)
  - Side studs at 1 LU intervals
- 1x1 brick with stud on 4 sides (1.0 x 1.0 x 1.2 LU)
  - Side studs on all faces
- 1x2 brick with 2 studs on side (2.0 x 1.0 x 1.2 LU)

**Technic Bricks**
- 1x2 Technic brick (2.0 x 1.0 x 1.2 LU)
  - Hole at: (1.0, 0.5, 0.6)
- 1x4 Technic brick (4.0 x 1.0 x 1.2 LU)
  - Holes at 1 LU intervals
- 1x6 Technic brick (6.0 x 1.0 x 1.2 LU)
- 1x8 Technic brick (8.0 x 1.0 x 1.2 LU)
- 1x12 Technic brick (12.0 x 1.0 x 1.2 LU)
- 1x16 Technic brick (16.0 x 1.0 x 1.2 LU)

**Modified Plates**
- 1x1 plate with clip (1.0 x 1.0 x 0.4 LU)
- 1x2 plate with clip (2.0 x 1.0 x 0.4 LU)
- 1x2 plate with handle (2.0 x 1.0 x 0.4 LU)
- 2x2 plate with one stud (jumper) (2.0 x 2.0 x 0.4 LU)
  - Single stud at: (1.0, 1.0, 0.4)
- 1x2 plate with one stud (jumper) (2.0 x 1.0 x 0.4 LU)
  - Single stud at: (1.0, 0.5, 0.4)

## Phase 5: Architectural Elements
**Doors and Windows**
- 1x2x2 window (2.0 x 1.0 x 2.4 LU)
- 1x2x3 window (2.0 x 1.0 x 3.6 LU)
- 1x4x3 window (4.0 x 1.0 x 3.6 LU)
- 1x4x5 window (4.0 x 1.0 x 6.0 LU)
- 1x4x6 window frame (4.0 x 1.0 x 7.2 LU)
- 1x2x3 door (2.0 x 1.0 x 3.6 LU)
- 1x4x6 door frame (4.0 x 1.0 x 7.2 LU)

**Arches**
- 1x3x2 arch (3.0 x 1.0 x 2.4 LU)
- 1x4x2 arch (4.0 x 1.0 x 2.4 LU)
- 1x6x2 arch (6.0 x 1.0 x 2.4 LU)
- 1x8x2 arch (8.0 x 1.0 x 2.4 LU)
- 1x12x3 arch (12.0 x 1.0 x 3.6 LU)

**Panels**
- 1x2x2 panel (2.0 x 1.0 x 2.4 LU)
- 1x2x3 panel (2.0 x 1.0 x 3.6 LU)
- 1x4x3 panel (4.0 x 1.0 x 3.6 LU)
- 1x6x3 panel (6.0 x 1.0 x 3.6 LU)
- 1x4x5 panel (4.0 x 1.0 x 6.0 LU)

**Fences**
- 1x4x2 fence (4.0 x 1.0 x 2.4 LU)
- 1x4x1 fence (4.0 x 1.0 x 1.2 LU)
- 1x6x1 fence (6.0 x 1.0 x 1.2 LU)

## Phase 6: Curved and Round Elements
**Curved Slopes**
- 1x2 curved slope (2.0 x 1.0 x 1.2 LU)
- 1x3 curved slope (3.0 x 1.0 x 1.2 LU)
- 1x4 curved slope (4.0 x 1.0 x 1.2 LU)
- 2x2 curved slope (2.0 x 2.0 x 1.2 LU)
- 2x4 curved slope (4.0 x 2.0 x 1.2 LU)

**Round Elements**
- 1x1 round brick (1.0 x 1.0 x 1.2 LU)
- 1x1 round plate (1.0 x 1.0 x 0.4 LU)
- 2x2 round brick (2.0 x 2.0 x 1.2 LU)
- 2x2 round plate (2.0 x 2.0 x 0.4 LU)
- 4x4 round brick (4.0 x 4.0 x 1.2 LU)
- 4x4 round plate (4.0 x 4.0 x 0.4 LU)
- 6x6 round plate (6.0 x 6.0 x 0.4 LU)
- 8x8 round plate (8.0 x 8.0 x 0.4 LU)

**Cylinders**
- 2x2x2 cylinder (2.0 x 2.0 x 2.4 LU)
- 2x4x2 half cylinder (4.0 x 2.0 x 2.4 LU)
- 4x4x2 cylinder (4.0 x 4.0 x 2.4 LU)

**Cones**
- 1x1 cone (1.0 x 1.0 x 1.2 LU)
- 2x2 cone (2.0 x 2.0 x 1.2 LU)
- 2x2x2 cone (2.0 x 2.0 x 2.4 LU)
- 4x4x2 cone (4.0 x 4.0 x 2.4 LU)

## Phase 7: Decorative and Special Elements
**Tiles**
- 1x1 tile (1.0 x 1.0 x 0.4 LU)
- 1x2 tile (2.0 x 1.0 x 0.4 LU)
- 1x3 tile (3.0 x 1.0 x 0.4 LU)
- 1x4 tile (4.0 x 1.0 x 0.4 LU)
- 1x6 tile (6.0 x 1.0 x 0.4 LU)
- 1x8 tile (8.0 x 1.0 x 0.4 LU)
- 2x2 tile (2.0 x 2.0 x 0.4 LU)
- 2x4 tile (4.0 x 2.0 x 0.4 LU)

**Grilles and Grates**
- 1x2 grille (2.0 x 1.0 x 0.4 LU)
- 1x4 grille (4.0 x 1.0 x 0.4 LU)
- 1x6 grille (6.0 x 1.0 x 0.4 LU)
- 1x8 grille (8.0 x 1.0 x 0.4 LU)
- 2x4 lattice (4.0 x 2.0 x 0.4 LU)

**Special Slopes**
- 1x1 cheese slope (30°) (1.0 x 1.0 x 0.8 LU)
- 1x2x2/3 slope (cheese slope) (2.0 x 1.0 x 0.8 LU)
- 2x2x2 slope 65° (2.0 x 2.0 x 2.4 LU)
- 2x2x3 slope 75° (2.0 x 2.0 x 3.6 LU)
- 1x2x1 curved slope (2.0 x 1.0 x 1.2 LU)

**Brackets**
- 1x2 - 1x2 bracket (2.0 x 2.0 x 1.2 LU)
- 1x2 - 1x4 bracket (4.0 x 2.0 x 1.2 LU)
- 1x2 - 2x2 bracket (2.0 x 2.0 x 1.2 LU)
- 2x2 - 2x2 bracket (2.0 x 2.0 x 1.2 LU)

## Phase 8: Technic and Mechanical
**Axles and Pins**
- Technic axle 2L (2.0 LU length, 0.6 LU diameter)
- Technic axle 3L (3.0 LU length, 0.6 LU diameter)
- Technic axle 4L (4.0 LU length, 0.6 LU diameter)
- Technic axle 6L (6.0 LU length, 0.6 LU diameter)
- Technic axle 8L (8.0 LU length, 0.6 LU diameter)
- Technic pin (1.0 LU length, 0.6 LU diameter)
- Technic pin with friction
- Technic axle pin

**Gears**
- 8-tooth gear (1.0 LU diameter)
- 16-tooth gear (2.0 LU diameter)
- 24-tooth gear (3.0 LU diameter)
- 40-tooth gear (5.0 LU diameter)

**Beams**
- Technic beam 1x3 (3.0 x 1.0 x 1.0 LU)
- Technic beam 1x5 (5.0 x 1.0 x 1.0 LU)
- Technic beam 1x7 (7.0 x 1.0 x 1.0 LU)
- Technic beam 1x9 (9.0 x 1.0 x 1.0 LU)
- Technic beam 1x11 (11.0 x 1.0 x 1.0 LU)
- Technic beam 1x13 (13.0 x 1.0 x 1.0 LU)
- Technic beam 1x15 (15.0 x 1.0 x 1.0 LU)

**Connectors**
- Technic angle connector #1 (90°)
- Technic angle connector #2 (135°)
- Technic angle connector #3 (157.5°)
- Technic angle connector #4 (180°)
- Technic angle connector #5 (112.5°)
- Technic angle connector #6 (90° T-junction)

## Phase 9: Minifigure Accessories
**Basic Accessories**
- Minifigure baseplate (4.0 x 3.0 x 0.4 LU)
- Minifigure seat (2.0 x 2.0 x 2.0 LU)
- Steering wheel (2.0 LU diameter)
- Antenna (0.2 x 0.2 x 3.0 LU)
- Flag (2.0 x 1.5 x 0.1 LU)
- Telescope (0.8 x 0.8 x 3.0 LU)
- Walkie-talkie (0.8 x 0.6 x 1.5 LU)

**Tools and Weapons**
- Wrench (0.5 x 0.3 x 2.0 LU)
- Hammer (0.5 x 0.8 x 2.0 LU)
- Shovel (0.5 x 1.0 x 3.0 LU)
- Pickaxe (1.0 x 0.5 x 2.5 LU)
- Sword (0.3 x 0.3 x 3.0 LU)
- Staff (0.3 x 0.3 x 4.0 LU)
- Gun/Blaster (0.5 x 0.3 x 1.5 LU)

**Decorative Items**
- Flower (1.0 x 1.0 x 0.8 LU)
- Plant leaves (1.5 x 1.5 x 1.0 LU)
- Tree (6.0 x 6.0 x 8.0 LU)
- Rock (2.0 x 1.5 x 1.0 LU)
- Crystal (1.0 x 1.0 x 1.5 LU)
- Flame (1.0 x 1.0 x 1.5 LU)
- Treasure chest (2.0 x 3.0 x 2.0 LU)

## Phase 10: Specialty and Large Elements
**Baseplates**
- 16x16 baseplate (16.0 x 16.0 x 0.1 LU)
- 32x32 baseplate (32.0 x 32.0 x 0.1 LU)
- 48x48 baseplate (48.0 x 48.0 x 0.1 LU)
- 8x16 baseplate (16.0 x 8.0 x 0.1 LU)
- 16x32 baseplate (32.0 x 16.0 x 0.1 LU)

**Large Specialty Pieces**
- Castle wall (16.0 x 2.0 x 7.2 LU)
- Castle turret (6.0 x 6.0 x 8.4 LU)
- Windscreen 2x4x2 (4.0 x 2.0 x 2.4 LU)
- Windscreen 3x6x1 (6.0 x 3.0 x 1.2 LU)
- Windscreen 4x4x1 (4.0 x 4.0 x 1.2 LU)
- Boat hull pieces (various sizes)
- Airplane wings (various sizes)
- Vehicle wheels and tires (various diameters)

**Advanced Architectural**
- Spiral staircase (4.0 x 4.0 x 6.0 LU)
- Curved wall sections (various radii)
- Dome pieces (4.0 x 4.0 x 2.4 LU)
- Bridge elements (8.0 x 4.0 x 2.4 LU)

---

# Part 3: Implementation Guidelines

## Asset Creation Specifications

### Modeling Standards
- **Origin Point**: Bottom-left corner at (0, 0, 0)
- **Scale**: 1 Blender unit = 1 LU = 8mm
- **Orientation**: X-axis = length, Y-axis = width, Z-axis = height
- **Face Normals**: All facing outward
- **Edge Flow**: Clean topology optimized for subdivision

### Connection Points Implementation
- **Studs**: Modeled as cylinders (0.6 LU diameter, 0.225 LU height)
- **Tubes**: Interior cylinders for brick undersides
- **Anti-studs**: Spaces between tubes for plate connections
- **Technic Holes**: 0.6 LU diameter through-holes

### Material Slots
- **Slot 1**: Primary color (main body)
- **Slot 2**: Secondary color (decorative elements)
- **Slot 3**: Transparent (if applicable)
- **Slot 4**: Metallic (if applicable)

### File Structure
```
LEGO_Assets/
├── Phase_01_Basic/
│   ├── Bricks/
│   │   ├── basic_brick_1x1.blend
│   │   ├── basic_brick_1x1_meta.json
│   │   └── ...
│   └── Plates/
│       ├── basic_plate_1x1.blend
│       ├── basic_plate_1x1_meta.json
│       └── ...
├── Phase_02_Structural/
├── Phase_03_Slopes/
└── ...
```

## Quality Assurance Checklist

### For Each Element
- [ ] Correct dimensions in LU
- [ ] All connection points defined and positioned correctly
- [ ] Proper origin placement at bottom-left corner
- [ ] Collision geometry accurate
- [ ] Metadata file complete with all specifications
- [ ] LOD versions created (LOD0, LOD1, LOD2)
- [ ] Material slots configured properly
- [ ] File naming follows convention
- [ ] No inverted normals
- [ ] Clean geometry (no duplicate vertices, no internal faces)

### Connection Point Validation
- [ ] Studs positioned at 0.5 LU offset from edges
- [ ] Tubes aligned with studs above
- [ ] Technic holes centered at proper height
- [ ] Side studs positioned correctly
- [ ] All connection points named consistently

### Performance Optimization
- [ ] Geometry optimized for instancing
- [ ] Unnecessary interior geometry removed
- [ ] LOD switching distances defined
- [ ] Collision meshes simplified
- [ ] Texture coordinates efficient (if used)

## Assembly System Requirements

### Grid Snapping Algorithm
```python
def snap_to_grid(position, grid_size=0.5):
    """Snap position to nearest grid point"""
    return {
        'x': round(position['x'] / grid_size) * grid_size,
        'y': round(position['y'] / grid_size) * grid_size,
        'z': round(position['z'] / grid_size) * grid_size
    }
```

### Connection Validation
```python
def validate_connection(element_a, element_b, connection_type):
    """Validate if two elements can connect"""
    # Check connection type compatibility
    if not is_compatible(connection_type):
        return False
    
    # Check physical overlap
    if check_collision(element_a, element_b):
        return False
    
    # Check structural stability
    if not is_structurally_sound(element_a, element_b):
        return False
    
    return True
```

### Assembly Recording
```python
def record_assembly_step(element, position, rotation, connections):
    """Record an assembly step for replay"""
    return {
        'timestamp': current_time(),
        'element': element.id,
        'position': position,
        'rotation': rotation,
        'connections': connections,
        'color': element.color
    }
```

## Color System

### Standard LEGO Colors (RGB Values)
```json
{
    "colors": {
        "red": [196, 40, 27],
        "yellow": [242, 205, 55],
        "blue": [13, 105, 171],
        "green": [40, 127, 70],
        "white": [245, 245, 245],
        "black": [27, 42, 52],
        "orange": [245, 121, 0],
        "light_gray": [160, 165, 169],
        "dark_gray": [109, 110, 108],
        "brown": [124, 80, 57],
        "tan": [228, 205, 158],
        "pink": [251, 171, 210],
        "purple": [129, 0, 127],
        "lime": [189, 198, 24],
        "dark_blue": [0, 85, 191],
        "transparent_clear": [252, 252, 252, 128],
        "transparent_red": [201, 26, 9, 128],
        "transparent_blue": [0, 133, 184, 128],
        "metallic_silver": [165, 169, 180],
        "metallic_gold": [220, 188, 129]
    }
}
```

## Build Validation System

### Structural Stability Check
```python
def check_stability(assembly):
    """Check if assembly is structurally stable"""
    # Find base elements
    base_elements = find_base_elements(assembly)
    
    # Check if all elements are connected to base
    if not all_connected_to_base(assembly, base_elements):
        return False
    
    # Check for sufficient support
    if not check_support_distribution(assembly):
        return False
    
    # Check for overhangs
    if has_excessive_overhang(assembly):
        return False
    
    return True
```

### Connection Strength Analysis
```python
def analyze_connection_strength(assembly):
    """Analyze strength of connections in assembly"""
    strength_map = {}
    
    for connection in assembly.connections:
        # Calculate connection strength based on:
        # - Number of studs engaged
        # - Type of connection
        # - Load distribution
        strength = calculate_strength(connection)
        strength_map[connection.id] = strength
    
    return strength_map
```

## Performance Optimization Strategies

### Instance Management
```python
class InstanceManager:
    def __init__(self):
        self.instances = {}
        self.geometry_cache = {}
    
    def add_instance(self, element_type, transform):
        """Add instance with shared geometry"""
        if element_type not in self.geometry_cache:
            self.geometry_cache[element_type] = load_geometry(element_type)
        
        instance = create_instance(
            self.geometry_cache[element_type],
            transform
        )
        
        self.instances[instance.id] = instance
        return instance
```

### Spatial Partitioning
```python
class SpatialGrid:
    def __init__(self, cell_size=8.0):  # 8 LU cells
        self.cell_size = cell_size
        self.cells = {}
    
    def add_element(self, element):
        """Add element to spatial grid"""
        cell_coords = self.get_cell_coords(element.position)
        
        if cell_coords not in self.cells:
            self.cells[cell_coords] = []
        
        self.cells[cell_coords].append(element)
    
    def query_region(self, min_pos, max_pos):
        """Get elements in region"""
        elements = []
        
        for cell_coords in self.get_cells_in_region(min_pos, max_pos):
            if cell_coords in self.cells:
                elements.extend(self.cells[cell_coords])
        
        return elements
```

## AI Integration Guidelines

### Command Parser
```python
def parse_assembly_command(command):
    """Parse AI assembly command"""
    try:
        # Validate command structure
        validate_command_structure(command)
        
        # Extract parameters
        action = command['action']
        element = command['element']
        position = command['position']
        rotation = command.get('rotation', 0)
        color = command.get('color', 'default')
        
        # Parse connection information
        connection = parse_connection(command.get('connection'))
        
        return {
            'action': action,
            'element': element,
            'position': position,
            'rotation': rotation,
            'color': color,
            'connection': connection
        }
    except Exception as e:
        return {'error': str(e)}
```

### Assembly Executor
```python
class AssemblyExecutor:
    def __init__(self, scene):
        self.scene = scene
        self.history = []
    
    def execute_command(self, command):
        """Execute assembly command"""
        parsed = parse_assembly_command(command)
        
        if 'error' in parsed:
            return {'success': False, 'error': parsed['error']}
        
        # Load element
        element = self.load_element(parsed['element'])
        
        # Apply transformations
        element.position = parsed['position']
        element.rotation = parsed['rotation']
        element.color = parsed['color']
        
        # Validate placement
        if not self.validate_placement(element):
            return {'success': False, 'error': 'Invalid placement'}
        
        # Make connections
        if parsed['connection']:
            if not self.make_connection(element, parsed['connection']):
                return {'success': False, 'error': 'Connection failed'}
        
        # Add to scene
        self.scene.add_element(element)
        self.history.append(command)
        
        return {'success': True, 'element_id': element.id}
```

## Testing and Validation

### Unit Test Examples
```python
def test_connection_points():
    """Test connection point calculations"""
    brick_2x4 = load_element('basic_brick_2x4')
    
    # Test stud positions
    expected_studs = [
        [0.5, 0.5, 1.2], [1.5, 0.5, 1.2],
        [2.5, 0.5, 1.2], [3.5, 0.5, 1.2],
        [0.5, 1.5, 1.2], [1.5, 1.5, 1.2],
        [2.5, 1.5, 1.2], [3.5, 1.5, 1.2]
    ]
    
    assert brick_2x4.get_stud_positions() == expected_studs

def test_collision_detection():
    """Test collision detection"""
    brick_a = create_element('basic_brick_2x2', position=[0, 0, 0])
    brick_b = create_element('basic_brick_2x2', position=[1, 1, 0])
    brick_c = create_element('basic_brick_2x2', position=[3, 3, 0])
    
    assert check_collision(brick_a, brick_b) == True
    assert check_collision(brick_a, brick_c) == False
```

### Integration Test Examples
```python
def test_assembly_workflow():
    """Test complete assembly workflow"""
    executor = AssemblyExecutor(Scene())
    
    # Place baseplate
    result = executor.execute_command({
        'action': 'place',
        'element': 'basic_plate_4x4',
        'position': {'x': 0, 'y': 0, 'z': 0},
        'color': 'green'
    })
    assert result['success'] == True
    
    # Add brick on top
    result = executor.execute_command({
        'action': 'place',
        'element': 'basic_brick_2x2',
        'position': {'x': 1, 'y': 1, 'z': 0.4},
        'color': 'red',
        'connection': {
            'type': 'stud_to_tube',
            'source': 'Tube_0_0',
            'target': 'Stud_1_1',
            'target_element': 'basic_plate_4x4'
        }
    })
    assert result['success'] == True
```

## Documentation Templates

### Element Documentation
```markdown
# Element: Basic Brick 2x4

## Specifications
- **ID**: basic_brick_2x4
- **Dimensions**: 4.0 x 2.0 x 1.2 LU
- **Category**: Basic Bricks
- **Phase**: 1

## Connection Points
- **Studs**: 8 (4x2 grid)
- **Tubes**: 8 (matching stud positions)
- **Special**: None

## Usage Notes
- Most common brick size
- Ideal for walls and basic structures
- Strong connection with good stability

## Assembly Tips
- Overlap bricks for stronger walls
- Use with plates for height variations
```

### API Documentation Template
```markdown
# Function: place_element

## Description
Places a LEGO element at specified position with optional connections.

## Parameters
- `element_id` (string): ID of element to place
- `position` (dict): XYZ coordinates in LU
- `rotation` (float): Rotation in degrees (0, 90, 180, 270)
- `color` (string): Color name from standard palette
- `connection` (dict, optional): Connection specification

## Returns
- `success` (boolean): Whether placement succeeded
- `element_id` (string): ID of placed element if successful
- `error` (string): Error message if failed

## Example
```python
result = place_element(
    element_id='basic_brick_2x4',
    position={'x': 0, 'y': 0, 'z': 0},
    rotation=90,
    color='red'
)
```
```

This completes the comprehensive document combining both the asset creation phases with detailed dimensions and the technical specifications for the LEGO Blender system. The document now provides everything needed to create the assets and implement the automation system for AI-driven assembly.
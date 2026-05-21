import bpy
import json
import os
import mathutils
from pathlib import Path

# Constants from documentation
LU = 1.0  # 1 LU = 1 Blender unit (representing 8mm in real world)
BRICK_HEIGHT = 1.2  # LU
PLATE_HEIGHT = 0.4  # LU
STUD_DIAMETER = 0.6  # LU
STUD_HEIGHT = 0.225  # LU
WALL_THICKNESS = 0.2  # LU
TUBE_INNER_DIAMETER = 0.4  # LU
TUBE_OUTER_DIAMETER = 0.6  # LU

# Create folder structure for Phase 2
def create_folder_structure():
    base_path = Path(bpy.path.abspath("//LEGO_Assets"))
    folders = [
        "Phase_02_Structural/Extended_Bricks",
        "Phase_02_Structural/Extended_Plates",
        "Phase_02_Structural/Corner_Bricks"
    ]
    
    for folder in folders:
        folder_path = base_path / folder
        folder_path.mkdir(parents=True, exist_ok=True)
    
    return base_path

# Clear scene
def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    
    # Remove all materials
    for material in bpy.data.materials:
        bpy.data.materials.remove(material)

# Create materials
def create_materials():
    # Primary material slot
    mat_primary = bpy.data.materials.new(name="LEGO_Primary")
    mat_primary.use_nodes = True
    
    # Secondary material slot (for future use)
    mat_secondary = bpy.data.materials.new(name="LEGO_Secondary")
    mat_secondary.use_nodes = True
    
    return [mat_primary, mat_secondary]

# Create a single stud
def create_stud(position, name):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32,
        radius=STUD_DIAMETER/2,
        depth=STUD_HEIGHT,
        location=(position[0], position[1], position[2] + STUD_HEIGHT/2)
    )
    stud = bpy.context.active_object
    stud.name = name
    
    # Add "LEGO" text on top (simplified as a small cylinder for now)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=STUD_DIAMETER/6,
        depth=0.05,
        location=(position[0], position[1], position[2] + STUD_HEIGHT)
    )
    logo = bpy.context.active_object
    logo.name = f"{name}_logo"
    
    # Join logo with stud
    bpy.ops.object.select_all(action='DESELECT')
    stud.select_set(True)
    logo.select_set(True)
    bpy.context.view_layer.objects.active = stud
    bpy.ops.object.join()
    
    return stud

# Create underside tubes
def create_tube(position, name, height):
    # Outer cylinder - positioned to extend downward from bottom
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32,
        radius=TUBE_OUTER_DIAMETER/2,
        depth=height - WALL_THICKNESS,
        location=(position[0], position[1], (height - WALL_THICKNESS)/2)
    )
    outer = bpy.context.active_object
    
    # Inner cylinder (hollow) - positioned to extend through entire height
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32,
        radius=TUBE_INNER_DIAMETER/2,
        depth=height,  # Full height to ensure complete hollow
        location=(position[0], position[1], height/2)
    )
    inner = bpy.context.active_object
    
    # Boolean modifier to create hollow tube
    bool_mod = outer.modifiers.new(name="hollow", type='BOOLEAN')
    bool_mod.operation = 'DIFFERENCE'
    bool_mod.object = inner
    
    bpy.context.view_layer.objects.active = outer
    bpy.ops.object.modifier_apply(modifier=bool_mod.name)
    
    # Delete inner cylinder
    bpy.ops.object.select_all(action='DESELECT')
    inner.select_set(True)
    bpy.ops.object.delete()
    
    outer.name = name
    return outer

# Create LEGO brick
def create_brick(width, length, height, element_id):
    clear_scene()
    
    # Create main body
    bpy.ops.mesh.primitive_cube_add(size=1)
    body = bpy.context.active_object
    body.name = f"{element_id}_body"
    
    # Scale to correct dimensions
    body.scale = (length * LU, width * LU, height * LU)
    
    # Position at origin (bottom-left corner at 0,0,0)
    body.location = (length * LU / 2, width * LU / 2, height * LU / 2)
    
    # Apply scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    
    # Create hollow interior with proper wall clearance
    bpy.ops.object.duplicate()
    interior = bpy.context.active_object
    
    # Use different wall thickness for different dimensions
    # Ensure tubes have enough space
    wall_x = WALL_THICKNESS
    wall_y = WALL_THICKNESS
    
    # For narrow bricks, use thinner walls to allow proper tube formation
    if width == 1:
        wall_y = 0.15  # Slightly thinner for 1-wide bricks
    if length == 1:
        wall_x = 0.15  # Slightly thinner for 1-long bricks
    
    # Scale interior to create wall thickness
    scale_x = max(0.1, 1 - (2 * wall_x / length))  # Ensure positive scale
    scale_y = max(0.1, 1 - (2 * wall_y / width))   # Ensure positive scale
    scale_z = 1.1  # Extend through bottom to remove floor
    
    interior.scale = (scale_x, scale_y, scale_z)
    interior.location = (length * LU / 2, width * LU / 2, (height * LU / 2) - WALL_THICKNESS)
    
    # Apply scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    
    # Create a box to remove the bottom surface
    bpy.ops.mesh.primitive_cube_add(size=1)
    bottom_cutter = bpy.context.active_object
    bottom_cutter.scale = (length * LU * 1.1, width * LU * 1.1, WALL_THICKNESS)
    bottom_cutter.location = (length * LU / 2, width * LU / 2, -WALL_THICKNESS / 2)
    
    # Apply scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    
    # Boolean modifier to create hollow brick
    bool_mod = body.modifiers.new(name="hollow", type='BOOLEAN')
    bool_mod.operation = 'DIFFERENCE'
    bool_mod.object = interior
    
    # Apply the modifier
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.modifier_apply(modifier=bool_mod.name)
    
    # Add another boolean to remove the bottom
    bool_mod_bottom = body.modifiers.new(name="remove_bottom", type='BOOLEAN')
    bool_mod_bottom.operation = 'DIFFERENCE'
    bool_mod_bottom.object = bottom_cutter
    
    # Apply the modifier
    bpy.ops.object.modifier_apply(modifier=bool_mod_bottom.name)
    
    # Delete the helper objects
    bpy.ops.object.select_all(action='DESELECT')
    interior.select_set(True)
    bottom_cutter.select_set(True)
    bpy.ops.object.delete()
    
    # Add studs
    studs = []
    stud_positions = []
    for x in range(int(length)):
        for y in range(int(width)):
            pos = ((x + 0.5) * LU, (y + 0.5) * LU, height * LU)
            stud = create_stud(pos, f"Stud_{x}_{y}")
            studs.append(stud)
            stud_positions.append({
                "id": f"Stud_{x}_{y}",
                "position": list(pos)
            })
    
    # Add tubes (according to documentation)
    tubes = []
    tube_positions = []
    
    # For 1x1 bricks, special case
    if width == 1 and length == 1:
        # Single central support
        pos = (0.5 * LU, 0.5 * LU, 0)
        tube = create_tube(pos, "Tube_0_0", height)
        tubes.append(tube)
        tube_positions.append({
            "id": "Tube_0_0",
            "position": [pos[0], pos[1], 0]
        })
    else:
        # Standard bricks: tubes under each stud position
        for x in range(int(length)):
            for y in range(int(width)):
                pos = ((x + 0.5) * LU, (y + 0.5) * LU, 0)
                tube = create_tube(pos, f"Tube_{x}_{y}", height)
                tubes.append(tube)
                tube_positions.append({
                    "id": f"Tube_{x}_{y}",
                    "position": [pos[0], pos[1], 0]
                })
    
    # Join all parts
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True)
    for stud in studs:
        stud.select_set(True)
    for tube in tubes:
        tube.select_set(True)
    
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    
    # Final object
    final_object = bpy.context.active_object
    final_object.name = element_id
    
    # Set origin to bottom-left corner
    bpy.ops.object.select_all(action='DESELECT')
    final_object.select_set(True)
    bpy.context.view_layer.objects.active = final_object
    
    # Move cursor to bottom-left corner
    bpy.context.scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR', center='BOUNDS')
    
    # Add materials
    materials = create_materials()
    for mat in materials:
        final_object.data.materials.append(mat)
    
    # Create metadata
    metadata = {
        "element_id": element_id,
        "dimensions": {
            "length": length,
            "width": width,
            "height": height
        },
        "connection_points": {
            "studs": stud_positions,
            "tubes": tube_positions,
            "special": []
        },
        "bounding_box": {
            "min": [0, 0, 0],
            "max": [length * LU, width * LU, height * LU]
        },
        "category": "extended_brick" if height == BRICK_HEIGHT else "extended_plate",
        "color_slots": ["primary"],
        "physics": {
            "mass": calculate_mass(width, length, height),
            "center_of_mass": [length * LU / 2, width * LU / 2, height * LU / 2]
        }
    }
    
    return final_object, metadata

# Create corner brick
def create_corner_brick(width, length, height, element_id):
    clear_scene()
    
    # Create main L-shaped body using boolean operation
    # First create the full rectangle
    bpy.ops.mesh.primitive_cube_add(size=1)
    body = bpy.context.active_object
    body.scale = (length * LU, width * LU, height * LU)
    body.location = (length * LU / 2, width * LU / 2, height * LU / 2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    
    # Create the cutout for the L-shape
    bpy.ops.mesh.primitive_cube_add(size=1)
    cutout = bpy.context.active_object
    cutout.scale = ((length - 1) * LU, (width - 1) * LU, height * LU * 1.1)
    cutout.location = ((length - 0.5) * LU, (width - 0.5) * LU, height * LU / 2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    
    # Boolean operation to create L-shape
    bool_mod = body.modifiers.new(name="corner_cut", type='BOOLEAN')
    bool_mod.operation = 'DIFFERENCE'
    bool_mod.object = cutout
    
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.modifier_apply(modifier=bool_mod.name)
    
    # Delete cutout
    bpy.ops.object.select_all(action='DESELECT')
    cutout.select_set(True)
    bpy.ops.object.delete()
    
    # Create hollow interior
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    
    # Use the existing body and create interior
    bpy.ops.object.duplicate()
    interior = bpy.context.active_object
    
    # Scale down for wall thickness
    interior.scale = (0.9, 0.9, 1.1)
    interior.location = (length * LU / 2 - 0.05, width * LU / 2 - 0.05, height * LU / 2 - WALL_THICKNESS)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    
    # Create inner cutout
    bpy.ops.mesh.primitive_cube_add(size=1)
    inner_cutout = bpy.context.active_object
    inner_cutout.scale = ((length - 1) * LU, (width - 1) * LU, height * LU * 1.2)
    inner_cutout.location = ((length - 0.5) * LU, (width - 0.5) * LU, height * LU / 2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    
    # Boolean operation for inner L-shape
    bool_mod_inner = interior.modifiers.new(name="inner_corner_cut", type='BOOLEAN')
    bool_mod_inner.operation = 'DIFFERENCE'
    bool_mod_inner.object = inner_cutout
    bpy.context.view_layer.objects.active = interior
    bpy.ops.object.modifier_apply(modifier=bool_mod_inner.name)
    
    # Delete inner cutout
    bpy.ops.object.select_all(action='DESELECT')
    inner_cutout.select_set(True)
    bpy.ops.object.delete()
    
    # Boolean to create hollow
    bool_mod_hollow = body.modifiers.new(name="hollow", type='BOOLEAN')
    bool_mod_hollow.operation = 'DIFFERENCE'
    bool_mod_hollow.object = interior
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.modifier_apply(modifier=bool_mod_hollow.name)
    
    # Delete interior
    bpy.ops.object.select_all(action='DESELECT')
    interior.select_set(True)
    bpy.ops.object.delete()
    
    # Add studs on the L-shape
    studs = []
    stud_positions = []
    
    # Studs on the horizontal part
    for x in range(int(length)):
        pos = ((x + 0.5) * LU, 0.5 * LU, height * LU)
        stud = create_stud(pos, f"Stud_{x}_0")
        studs.append(stud)
        stud_positions.append({
            "id": f"Stud_{x}_0",
            "position": list(pos)
        })
    
    # Studs on the vertical part (excluding the corner)
    for y in range(1, int(width)):
        pos = (0.5 * LU, (y + 0.5) * LU, height * LU)
        stud = create_stud(pos, f"Stud_0_{y}")
        studs.append(stud)
        stud_positions.append({
            "id": f"Stud_0_{y}",
            "position": list(pos)
        })
    
    # Add tubes
    tubes = []
    tube_positions = []
    
    # Tubes under studs
    for x in range(int(length)):
        pos = ((x + 0.5) * LU, 0.5 * LU, 0)
        tube = create_tube(pos, f"Tube_{x}_0", height)
        tubes.append(tube)
        tube_positions.append({
            "id": f"Tube_{x}_0",
            "position": [pos[0], pos[1], 0]
        })
    
    for y in range(1, int(width)):
        pos = (0.5 * LU, (y + 0.5) * LU, 0)
        tube = create_tube(pos, f"Tube_0_{y}", height)
        tubes.append(tube)
        tube_positions.append({
            "id": f"Tube_0_{y}",
            "position": [pos[0], pos[1], 0]
        })
    
    # Join all parts
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True)
    for stud in studs:
        stud.select_set(True)
    for tube in tubes:
        tube.select_set(True)
    
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    
    # Final object
    final_object = bpy.context.active_object
    final_object.name = element_id
    
    # Set origin to bottom-left corner
    bpy.context.scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR', center='BOUNDS')
    
    # Add materials
    materials = create_materials()
    for mat in materials:
        final_object.data.materials.append(mat)
    
    # Create metadata
    metadata = {
        "element_id": element_id,
        "dimensions": {
            "length": length,
            "width": width,
            "height": height
        },
        "connection_points": {
            "studs": stud_positions,
            "tubes": tube_positions,
            "special": []
        },
        "bounding_box": {
            "min": [0, 0, 0],
            "max": [length * LU, width * LU, height * LU]
        },
        "category": "corner_brick" if height == BRICK_HEIGHT else "corner_plate",
        "color_slots": ["primary"],
        "physics": {
            "mass": calculate_mass(width, length, height) * 0.75,  # Reduced mass for L-shape
            "center_of_mass": [length * LU / 3, width * LU / 3, height * LU / 2]
        }
    }
    
    return final_object, metadata

# Calculate mass based on dimensions
def calculate_mass(width, length, height):
    # Approximate mass calculation based on LEGO brick weight
    volume = width * length * height
    density = 0.95  # grams per LU^3 (approximation)
    return round(volume * density, 2)

# Save brick and metadata
def save_element(element, metadata, base_path):
    element_id = metadata["element_id"]
    category = metadata["category"]
    
    # Determine subfolder based on category
    if category == "extended_brick":
        subfolder = "Phase_02_Structural/Extended_Bricks"
    elif category == "extended_plate":
        subfolder = "Phase_02_Structural/Extended_Plates"
    elif category in ["corner_brick", "corner_plate"]:
        subfolder = "Phase_02_Structural/Corner_Bricks"
    else:
        subfolder = "Phase_02_Structural/Other"
    
    # Create file paths
    blend_path = base_path / subfolder / f"{element_id}.blend"
    json_path = base_path / subfolder / f"{element_id}_meta.json"
    
    # Save Blender file
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    
    # Save metadata
    with open(json_path, 'w') as f:
        json.dump(metadata, f, indent=4)
    
    print(f"Saved {element_id} to {blend_path}")
    print(f"Saved metadata to {json_path}")

# Main execution
def main():
    # Create folder structure
    base_path = create_folder_structure()
    
    # Phase 2 Elements from documentation
    phase_2_elements = [
        # Extended Bricks
        (2, 10, BRICK_HEIGHT, "extended_brick_2x10"),
        (2, 12, BRICK_HEIGHT, "extended_brick_2x12"),
        (1, 10, BRICK_HEIGHT, "extended_brick_1x10"),
        (1, 12, BRICK_HEIGHT, "extended_brick_1x12"),
        (1, 16, BRICK_HEIGHT, "extended_brick_1x16"),
        
        # Extended Plates
        (2, 10, PLATE_HEIGHT, "extended_plate_2x10"),
        (2, 12, PLATE_HEIGHT, "extended_plate_2x12"),
        (2, 16, PLATE_HEIGHT, "extended_plate_2x16"),
        (4, 4, PLATE_HEIGHT, "extended_plate_4x4"),
        (4, 6, PLATE_HEIGHT, "extended_plate_4x6"),
        (4, 8, PLATE_HEIGHT, "extended_plate_4x8"),
        (4, 10, PLATE_HEIGHT, "extended_plate_4x10"),
        (4, 12, PLATE_HEIGHT, "extended_plate_4x12"),
        (6, 6, PLATE_HEIGHT, "extended_plate_6x6"),
        (6, 8, PLATE_HEIGHT, "extended_plate_6x8"),
        (6, 10, PLATE_HEIGHT, "extended_plate_6x10"),
        (6, 12, PLATE_HEIGHT, "extended_plate_6x12"),
        (8, 8, PLATE_HEIGHT, "extended_plate_8x8"),
        (8, 16, PLATE_HEIGHT, "extended_plate_8x16"),
    ]
    
    # Corner Elements
    corner_elements = [
        (2, 2, BRICK_HEIGHT, "corner_brick_2x2"),
        (2, 2, PLATE_HEIGHT, "corner_plate_2x2"),
    ]
    
    # Create and save each standard element
    for width, length, height, element_id in phase_2_elements:
        print(f"\nCreating {element_id}...")
        element, metadata = create_brick(width, length, height, element_id)
        save_element(element, metadata, base_path)
    
    # Create and save corner elements
    for width, length, height, element_id in corner_elements:
        print(f"\nCreating {element_id}...")
        element, metadata = create_corner_brick(width, length, height, element_id)
        save_element(element, metadata, base_path)
    
    print("\nPhase 2 assets created successfully!")

if __name__ == "__main__":
    main()
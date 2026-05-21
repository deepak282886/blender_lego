import bpy
import math
from lego_constants import *
from lego_utilities import clear_scene, create_materials, calculate_mass
from lego_components import create_stud, create_tube

def create_corner_slope_45(width, length, height, element_id):
    """Create corner slope 45°"""
    clear_scene()
    
    # Create main body
    bpy.ops.mesh.primitive_cube_add(size=1)
    body = bpy.context.active_object
    body.name = f"{element_id}_body"
    
    # Scale to correct dimensions
    body.scale = (length * LU, width * LU, height * LU)
    body.location = (length * LU / 2, width * LU / 2, height * LU / 2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    
    # Create a corner slope by making two cuts:
    # First cut: Create a 45-degree slope from one corner
    bpy.ops.mesh.primitive_cube_add(size=1)
    cutter1 = bpy.context.active_object
    
    # Position cutter to create corner slope
    cutter_size = max(length, width) * LU * 2
    cutter1.scale = (cutter_size, cutter_size, height * LU * 2)
    cutter1.location = (length * LU * 1.5, width * LU * 1.5, height * LU)
    cutter1.rotation_euler = (0, math.radians(45), math.radians(45))
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    
    # Boolean operation for first cut
    bool_mod1 = body.modifiers.new(name="corner_slope_cut", type='BOOLEAN')
    bool_mod1.operation = 'DIFFERENCE'
    bool_mod1.object = cutter1
    
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.modifier_apply(modifier=bool_mod1.name)
    
    # Delete first cutter
    bpy.ops.object.select_all(action='DESELECT')
    cutter1.select_set(True)
    bpy.ops.object.delete()
    
    # Create hollow interior
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    
    # Create interior shape
    bpy.ops.mesh.primitive_cube_add(size=1)
    interior = bpy.context.active_object
    
    # Interior dimensions
    interior_length = (length * LU) - (2 * WALL_THICKNESS)
    interior_width = (width * LU) - (2 * WALL_THICKNESS)
    interior_height = height * LU
    
    interior.scale = (interior_length, interior_width, interior_height)
    interior.location = (length * LU / 2, width * LU / 2, (height * LU / 2) - WALL_THICKNESS)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    
    # Cut the interior with the same corner slope pattern
    bpy.ops.mesh.primitive_cube_add(size=1)
    interior_cutter = bpy.context.active_object
    interior_cutter.scale = (interior_length * 2, interior_width * 2, interior_height * 2)
    interior_cutter.location = (length * LU * 1.5, width * LU * 1.5, height * LU - WALL_THICKNESS)
    interior_cutter.rotation_euler = (0, math.radians(45), math.radians(45))
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    
    # Apply interior cut
    bool_mod_interior = interior.modifiers.new(name="interior_corner_cut", type='BOOLEAN')
    bool_mod_interior.operation = 'DIFFERENCE'
    bool_mod_interior.object = interior_cutter
    
    bpy.context.view_layer.objects.active = interior
    bpy.ops.object.modifier_apply(modifier=bool_mod_interior.name)
    
    # Delete interior cutter
    bpy.ops.object.select_all(action='DESELECT')
    interior_cutter.select_set(True)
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
    
    # Add studs - only on the flat corner area
    studs = []
    stud_positions = []
    
    # For corner slopes, typically only one stud in the corner
    if width == 2 and length == 2:
        # 2x2 corner slope: one stud in the corner
        pos = (0.5 * LU, 0.5 * LU, height * LU)
        stud = create_stud(pos, f"Stud_0_0")
        studs.append(stud)
        stud_positions.append({
            "id": f"Stud_0_0",
            "position": list(pos)
        })
    elif width == 3 and length == 3:
        # 3x3 corner slope: studs in the corner area
        for x in range(2):
            for y in range(2):
                if x == 0 or y == 0:  # Only in the L-shaped corner
                    pos = ((x + 0.5) * LU, (y + 0.5) * LU, height * LU)
                    stud = create_stud(pos, f"Stud_{x}_{y}")
                    studs.append(stud)
                    stud_positions.append({
                        "id": f"Stud_{x}_{y}",
                        "position": list(pos)
                    })
    
    # Add tubes
    tubes = []
    tube_positions = []
    
    # Corner slope tubes pattern
    if width == 2 and length == 2:
        # 2x2: single center tube
        pos = (1.0 * LU, 1.0 * LU, 0)
        tube = create_tube(pos, f"Tube_0_0")
        tubes.append(tube)
        tube_positions.append({
            "id": f"Tube_0_0",
            "position": [pos[0], pos[1], -0.1]
        })
    elif width == 3 and length == 3:
        # 3x3: tubes in corner pattern
        tube_positions_3x3 = [(1, 1), (1, 2), (2, 1)]
        for i, (x, y) in enumerate(tube_positions_3x3):
            pos = (x * LU, y * LU, 0)
            tube = create_tube(pos, f"Tube_{i}")
            tubes.append(tube)
            tube_positions.append({
                "id": f"Tube_{i}",
                "position": [pos[0], pos[1], -0.1]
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
        "category": "corner_slope",
        "color_slots": ["primary"],
        "physics": {
            "mass": calculate_mass(width, length, height) * 0.4,  # Reduced mass for corner slope
            "center_of_mass": [length * LU / 3, width * LU / 3, height * LU / 3]
        }
    }
    
    return final_object, metadata
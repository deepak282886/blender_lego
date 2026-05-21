"""
iPhone to Nothing Phone Conversion - Step 2: Model Transformation
This script transforms an iPhone model into a Nothing Phone style by:
1. Making the back glass transparent
2. Adding internal components
3. Creating the Glyph Interface LED light strips
4. Adjusting materials for the Nothing Phone aesthetic

Usage:
1. Run from command line: 
   blender --background "C:/Users/deepa/blender_lego/mobile.blend" --python "C:/Users/deepa/blender_lego/convert_to_nothing.py"
2. The transformed model will be saved as "nothing_phone.blend"
"""

import bpy
import json
import os
import bmesh
import math
import random
from mathutils import Vector, Matrix

# -------------------------------------------------------------------------
# Configuration
# -------------------------------------------------------------------------

# File paths
JSON_DATA_PATH = "C:/Users/deepa/blender_lego/phone_model_data.json"
OUTPUT_BLEND = "C:/Users/deepa/blender_lego/nothing_phone.blend"

# Nothing Phone design options
BACK_TRANSPARENCY = 0.8  # 0.0 = opaque, 1.0 = fully transparent
GLYPH_INTENSITY = 5.0    # LED brightness multiplier
GLYPH_COLOR = (0.9, 0.95, 1.0)  # Slightly blue-white color
INTERNAL_DETAIL = 0.7    # 0.0 = minimal internal components, 1.0 = highly detailed

# Materials to identify phone parts based on the extracted data
BACK_GLASS_MATERIALS = ["iphone_se_black_glass", "iphone_se_glass"]
BODY_MATERIALS = ["iphone_se_body"]
CAMERA_MATERIALS = ["iphone_se_cam_lense"]
FLASH_MATERIALS = ["iphone_se_flash"]
SCREEN_MATERIALS = ["iphone_se_screen"]

# -------------------------------------------------------------------------
# Helper Functions
# -------------------------------------------------------------------------

def load_json_data(filepath):
    """Load the extracted model data from JSON"""
    try:
        with open(filepath, 'r') as f:
            data = json.load(f)
        return data
    except Exception as e:
        print(f"Error loading JSON data: {str(e)}")
        return None

def get_material_faces(obj, material_names):
    """Get faces that use the specified materials"""
    # Create a bmesh
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.faces.ensure_lookup_table()
    
    # Map material names to slot indices
    slot_indices = []
    for i, slot in enumerate(obj.material_slots):
        if slot.material and slot.material.name in material_names:
            slot_indices.append(i)
    
    # Find faces with those materials
    faces = [f for f in bm.faces if f.material_index in slot_indices]
    
    # Get face indices
    face_indices = [f.index for f in faces]
    
    # Clean up
    bm.free()
    
    return face_indices

def create_new_material(name, use_nodes=True):
    """Create a new material with nodes"""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = use_nodes
    return mat

def create_transparent_material(name, base_color=(0.8, 0.8, 0.8, 1.0), roughness=0.1, 
                               metallic=0.0, transmission=0.9, ior=1.5):
    """Create a glass-like transparent material"""
    mat = create_new_material(name)
    
    # Get the Principled BSDF node
    principled = mat.node_tree.nodes.get("Principled BSDF")
    if principled:
        # Set base color
        principled.inputs["Base Color"].default_value = base_color
        
        # Set roughness
        principled.inputs["Roughness"].default_value = roughness
        
        # Set metallic
        principled.inputs["Metallic"].default_value = metallic
        
        # Set transmission (handle different naming conventions in Blender versions)
        if "Transmission" in principled.inputs:
            principled.inputs["Transmission"].default_value = transmission
        elif "Transmission Weight" in principled.inputs:
            principled.inputs["Transmission Weight"].default_value = transmission
        
        # Set IOR
        if "IOR" in principled.inputs:
            principled.inputs["IOR"].default_value = ior
        
    # Set material properties
    mat.blend_method = 'HASHED'  # Modern transparent method
    
    return mat

def create_emissive_material(name, color=(1, 1, 1, 1), strength=5.0):
    """Create an emissive (glowing) material for the Glyph Interface"""
    mat = create_new_material(name)
    
    # Get the Principled BSDF node
    principled = mat.node_tree.nodes.get("Principled BSDF")
    
    # Add emission node
    emission = mat.node_tree.nodes.new(type='ShaderNodeEmission')
    emission.inputs["Color"].default_value = color
    
    # Handle different naming for strength input in different Blender versions
    if "Strength" in emission.inputs:
        emission.inputs["Strength"].default_value = strength
    elif "Emission" in emission.inputs:
        emission.inputs["Emission"].default_value = strength
    
    # Connect emission to output
    output = mat.node_tree.nodes.get("Material Output")
    if output:
        if "Surface" in output.inputs:
            mat.node_tree.links.new(emission.outputs["Emission"], output.inputs["Surface"])
    
    return mat

def create_metallic_material(name, base_color=(0.2, 0.2, 0.2, 1.0), roughness=0.3, metallic=0.9):
    """Create a metallic material for internal components"""
    mat = create_new_material(name)
    
    # Get the Principled BSDF node
    principled = mat.node_tree.nodes.get("Principled BSDF")
    if principled:
        # Set values safely for different Blender versions
        if "Base Color" in principled.inputs:
            principled.inputs["Base Color"].default_value = base_color
            
        if "Roughness" in principled.inputs:
            principled.inputs["Roughness"].default_value = roughness
            
        if "Metallic" in principled.inputs:
            principled.inputs["Metallic"].default_value = metallic
    
    return mat

def create_circuit_board_material(name):
    """Create a circuit board material with texture nodes"""
    mat = create_new_material(name)
    
    # Create a procedural texture for circuit patterns
    node_tree = mat.node_tree
    nodes = node_tree.nodes
    links = node_tree.links
    
    # Clear default nodes
    nodes.clear()
    
    try:
        # Create output node
        output = nodes.new(type='ShaderNodeOutputMaterial')
        output.location = (600, 0)
        
        # Create principled node
        principled = nodes.new(type='ShaderNodeBsdfPrincipled')
        principled.location = (400, 0)
        
        # Set metallic and roughness safely
        if "Metallic" in principled.inputs:
            principled.inputs["Metallic"].default_value = 0.2
        if "Roughness" in principled.inputs:
            principled.inputs["Roughness"].default_value = 0.8
        
        # Create noise texture for circuit pattern
        noise = nodes.new(type='ShaderNodeTexNoise')
        noise.location = (0, 100)
        
        # Set noise properties safely
        if "Scale" in noise.inputs:
            noise.inputs["Scale"].default_value = 20.0
        if "Detail" in noise.inputs:
            noise.inputs["Detail"].default_value = 6.0
        
        # Create color ramp for the noise
        color_ramp = nodes.new(type='ShaderNodeValToRGB')
        color_ramp.location = (200, 100)
        
        # Adjust colors for circuit board look
        if hasattr(color_ramp, "color_ramp") and len(color_ramp.color_ramp.elements) >= 2:
            color_ramp.color_ramp.elements[0].color = (0.05, 0.15, 0.05, 1.0)  # Dark green
            color_ramp.color_ramp.elements[1].color = (0.1, 0.3, 0.1, 1.0)     # Light green
        
        # Connect nodes
        if hasattr(noise, "outputs") and "Fac" in noise.outputs:
            links.new(noise.outputs["Fac"], color_ramp.inputs["Fac"])
            
        if hasattr(color_ramp, "outputs") and "Color" in color_ramp.outputs:
            if "Base Color" in principled.inputs:
                links.new(color_ramp.outputs["Color"], principled.inputs["Base Color"])
            
        if hasattr(principled, "outputs") and "BSDF" in principled.outputs:
            if "Surface" in output.inputs:
                links.new(principled.outputs["BSDF"], output.inputs["Surface"])
    
    except Exception as e:
        print(f"Error creating circuit board material: {str(e)}")
        # Create a fallback material
        nodes.clear()
        output = nodes.new(type='ShaderNodeOutputMaterial')
        principled = nodes.new(type='ShaderNodeBsdfPrincipled')
        if "Base Color" in principled.inputs:
            principled.inputs["Base Color"].default_value = (0.1, 0.3, 0.1, 1.0)  # Green
        links.new(principled.outputs[0], output.inputs[0])
    
    return mat

def create_glyph(obj, shape, position, size, depth=0.02):
    """Create a glyph shape for the LED interface"""
    # Deselect all
    bpy.ops.object.select_all(action='DESELECT')
    
    # Create base shape based on type
    if shape == "circle":
        bpy.ops.mesh.primitive_circle_add(vertices=32, radius=size[0], fill_type='NGON', 
                                         location=position)
    elif shape == "ring":
        # In Blender 4.3, 'NONE' is now 'NOTHING'
        try:
            bpy.ops.mesh.primitive_circle_add(vertices=32, radius=size[0], fill_type='NOTHING', 
                                            location=position)
        except TypeError:
            # Try the old value for backward compatibility
            try:
                bpy.ops.mesh.primitive_circle_add(vertices=32, radius=size[0], fill_type='NONE', 
                                                location=position)
            except TypeError:
                # Fall back to creating a filled circle and then deleting the face
                bpy.ops.mesh.primitive_circle_add(vertices=32, radius=size[0], fill_type='NGON', 
                                                location=position)
                # Switch to edit mode and delete the face
                bpy.ops.object.mode_set(mode='EDIT')
                bpy.ops.mesh.select_all(action='SELECT')
                bpy.ops.mesh.delete(type='ONLY_FACE')
                bpy.ops.object.mode_set(mode='OBJECT')
                
        # Convert to mesh to extrude
        bpy.ops.object.convert(target='MESH')
    elif shape == "rectangle":
        bpy.ops.mesh.primitive_cube_add(size=1, location=position)
        # Scale to make it a rectangle
        bpy.context.object.scale[0] = size[0]
        bpy.context.object.scale[1] = size[1]
        bpy.context.object.scale[2] = depth
    elif shape == "line":
        # Create a single edge and extrude it
        bpy.ops.mesh.primitive_plane_add(size=1, location=position)
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.mesh.delete(type='ONLY_FACE')
        bpy.ops.transform.resize(value=(size[0], 0.05, 1))
        bpy.ops.object.mode_set(mode='OBJECT')
    
    # Get the created object
    glyph_obj = bpy.context.active_object
    glyph_obj.name = f"Nothing_Glyph_{shape}"
    
    # Extrude to give it depth - handling different Blender versions
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    
    # Try different extrude approaches for different Blender versions
    try:
        # New Blender 4.3 method
        bpy.ops.mesh.extrude_region_move()
        bpy.ops.transform.translate(value=(0, 0, depth))
    except Exception as e:
        print(f"Extrude method 1 failed: {str(e)}")
        try:
            # Older Blender method
            bpy.ops.mesh.extrude_region_move(TRANSFORM_OT_translate=(0, 0, depth))
        except Exception as e:
            print(f"Extrude method 2 failed: {str(e)}")
            try:
                # Simplest approach
                bpy.ops.mesh.extrude_region()
                bpy.ops.transform.translate(value=(0, 0, depth))
            except Exception as e:
                print(f"All extrude methods failed: {str(e)}")
    
    bpy.ops.object.mode_set(mode='OBJECT')
    
    # Apply transforms
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    
    # Parent to the phone
    glyph_obj.parent = obj
    
    return glyph_obj

def create_internal_component(obj, component_type, position, size, rotation=(0,0,0)):
    """Create an internal component visible through the transparent back"""
    # Deselect all
    bpy.ops.object.select_all(action='DESELECT')
    
    # Create base shape based on type
    if component_type == "chip":
        bpy.ops.mesh.primitive_cube_add(size=1, location=position)
        bpy.context.object.scale[0] = size[0]
        bpy.context.object.scale[1] = size[1]
        bpy.context.object.scale[2] = size[2]
    elif component_type == "battery":
        bpy.ops.mesh.primitive_cube_add(size=1, location=position)
        bpy.context.object.scale[0] = size[0]
        bpy.context.object.scale[1] = size[1]
        bpy.context.object.scale[2] = size[2]
        # Round the edges
        bpy.ops.object.modifier_add(type='BEVEL')
        bpy.context.object.modifiers["Bevel"].width = 0.05
    elif component_type == "board":
        bpy.ops.mesh.primitive_cube_add(size=1, location=position)
        bpy.context.object.scale[0] = size[0]
        bpy.context.object.scale[1] = size[1]
        bpy.context.object.scale[2] = size[2]
    elif component_type == "connector":
        bpy.ops.mesh.primitive_cylinder_add(radius=size[0], depth=size[1], location=position)
        # Rotate it to match the specified orientation
        bpy.context.object.rotation_euler[0] = rotation[0]
        bpy.context.object.rotation_euler[1] = rotation[1]
        bpy.context.object.rotation_euler[2] = rotation[2]
    
    # Get the created object
    component_obj = bpy.context.active_object
    component_obj.name = f"Nothing_Internal_{component_type}"
    
    # Apply transforms
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    
    # Parent to the phone
    component_obj.parent = obj
    
    return component_obj

# -------------------------------------------------------------------------
# Main Conversion Functions
# -------------------------------------------------------------------------

def make_back_transparent(obj, data):
    """Make the back glass panel transparent"""
    print("Creating transparent back panel...")
    
    # Find faces with back glass materials
    back_faces = get_material_faces(obj, BACK_GLASS_MATERIALS)
    
    if not back_faces:
        print("Warning: Could not find back glass faces")
        return
    
    # Create a new transparent material
    transparent_mat = create_transparent_material(
        "Nothing_Back_Glass", 
        base_color=(0.9, 0.9, 0.9, 1.0),
        roughness=0.05,
        transmission=BACK_TRANSPARENCY
    )
    
    # Add the material to the object
    mat_index = len(obj.material_slots)
    obj.data.materials.append(transparent_mat)
    
    # Assign the material to back faces
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.faces.ensure_lookup_table()
    
    for face_idx in back_faces:
        if face_idx < len(bm.faces):
            bm.faces[face_idx].material_index = mat_index
    
    bm.to_mesh(obj.data)
    bm.free()
    
    print(f"Back panel made transparent with {len(back_faces)} faces modified")

def create_glyph_interface(obj, data):
    """Create the Nothing Phone's Glyph Interface (LED strips)"""
    print("Creating Glyph Interface...")
    
    # Find camera and flash locations to position glyphs around
    camera_faces = get_material_faces(obj, CAMERA_MATERIALS)
    flash_faces = get_material_faces(obj, FLASH_MATERIALS)
    
    # Get the center location of camera and flash
    camera_center = None
    flash_center = None
    
    if camera_faces:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.faces.ensure_lookup_table()
        
        # Calculate center of camera faces
        camera_verts = set()
        for face_idx in camera_faces:
            if face_idx < len(bm.faces):
                for v in bm.faces[face_idx].verts:
                    camera_verts.add(v)
        
        if camera_verts:
            camera_center = Vector((0, 0, 0))
            for v in camera_verts:
                camera_center += v.co
            camera_center /= len(camera_verts)
        
        # Calculate center of flash faces
        if flash_faces:
            flash_verts = set()
            for face_idx in flash_faces:
                if face_idx < len(bm.faces):
                    for v in bm.faces[face_idx].verts:
                        flash_verts.add(v)
            
            if flash_verts:
                flash_center = Vector((0, 0, 0))
                for v in flash_verts:
                    flash_center += v.co
                flash_center /= len(flash_verts)
        
        bm.free()
    
    # If we couldn't find camera/flash, use approximate positions
    if not camera_center:
        # Use dimensions to estimate camera position (top-left typically)
        dimensions = obj.dimensions
        camera_center = Vector((dimensions.x * -0.3, dimensions.y * 0.3, dimensions.z * 0.5))
    
    if not flash_center:
        # Use dimensions to estimate flash position (near camera typically)
        dimensions = obj.dimensions
        flash_center = Vector((dimensions.x * -0.3, dimensions.y * 0.2, dimensions.z * 0.5))
    
    # Create emissive material for glyphs
    glyph_mat = create_emissive_material(
        "Nothing_Glyph_Material",
        color=(*GLYPH_COLOR, 1.0),
        strength=GLYPH_INTENSITY
    )
    
    # Create the glyph patterns based on Nothing Phone design
    glyph_objects = []
    
    # Create a larger ring around the camera
    camera_ring = create_glyph(
        obj, 
        "ring", 
        camera_center, 
        (0.3, 0.3), 
        depth=0.02
    )
    camera_ring.data.materials.append(glyph_mat)
    glyph_objects.append(camera_ring)
    
    # Create a small circle for the flash
    flash_circle = create_glyph(
        obj, 
        "circle", 
        flash_center, 
        (0.1, 0.1), 
        depth=0.02
    )
    flash_circle.data.materials.append(glyph_mat)
    glyph_objects.append(flash_circle)
    
    # Create the distinctive exclamation mark shape
    dimensions = obj.dimensions
    exclamation_pos = Vector((dimensions.x * 0.2, 0, dimensions.z * 0.5))
    
    # Vertical line
    line = create_glyph(
        obj, 
        "rectangle", 
        exclamation_pos, 
        (0.05, 0.4), 
        depth=0.02
    )
    line.data.materials.append(glyph_mat)
    glyph_objects.append(line)
    
    # Dot
    dot_pos = exclamation_pos.copy()
    dot_pos.y -= 0.5
    dot = create_glyph(
        obj, 
        "circle", 
        dot_pos, 
        (0.05, 0.05), 
        depth=0.02
    )
    dot.data.materials.append(glyph_mat)
    glyph_objects.append(dot)
    
    # Create bottom connector line
    bottom_line = create_glyph(
        obj, 
        "rectangle", 
        Vector((0, -dimensions.y * 0.4, dimensions.z * 0.5)), 
        (dimensions.x * 0.7, 0.05), 
        depth=0.02
    )
    bottom_line.data.materials.append(glyph_mat)
    glyph_objects.append(bottom_line)
    
    print(f"Created {len(glyph_objects)} Glyph Interface elements")
    return glyph_objects

def create_internal_components(obj, data):
    """Create internal components visible through the transparent back"""
    print("Creating internal components...")
    
    # Create materials for internal components
    circuit_mat = create_circuit_board_material("Nothing_Circuit_Board")
    metal_mat = create_metallic_material(
        "Nothing_Metal_Component",
        base_color=(0.3, 0.3, 0.3, 1.0),
        roughness=0.2,
        metallic=0.9
    )
    chip_mat = create_metallic_material(
        "Nothing_Chip",
        base_color=(0.1, 0.1, 0.1, 1.0),
        roughness=0.1,
        metallic=1.0
    )
    battery_mat = create_new_material("Nothing_Battery")
    principled = battery_mat.node_tree.nodes.get("Principled BSDF")
    if principled:
        principled.inputs["Base Color"].default_value = (0.8, 0.8, 0.8, 1.0)
        principled.inputs["Roughness"].default_value = 0.7
        principled.inputs["Metallic"].default_value = 0.0
    
    # Get dimensions for positioning
    dimensions = obj.dimensions
    z_offset = dimensions.z * 0.45  # Position components just below the back surface
    
    component_objects = []
    
    # Create main circuit board
    board = create_internal_component(
        obj,
        "board",
        (0, 0, z_offset),
        (dimensions.x * 0.8, dimensions.y * 0.8, 0.02)
    )
    board.data.materials.append(circuit_mat)
    component_objects.append(board)
    
    # Create main processor chip
    chip = create_internal_component(
        obj,
        "chip",
        (0, dimensions.y * 0.2, z_offset + 0.02),
        (dimensions.x * 0.15, dimensions.y * 0.15, 0.04)
    )
    chip.data.materials.append(chip_mat)
    component_objects.append(chip)
    
    # Create memory chips
    for i in range(2):
        mem_chip = create_internal_component(
            obj,
            "chip",
            (dimensions.x * 0.2, dimensions.y * (0.1 - i * 0.15), z_offset + 0.02),
            (dimensions.x * 0.1, dimensions.y * 0.1, 0.02)
        )
        mem_chip.data.materials.append(chip_mat)
        component_objects.append(mem_chip)
    
    # Create battery shape
    battery = create_internal_component(
        obj,
        "battery",
        (0, -dimensions.y * 0.2, z_offset + 0.04),
        (dimensions.x * 0.6, dimensions.y * 0.3, 0.08)
    )
    battery.data.materials.append(battery_mat)
    component_objects.append(battery)
    
    # Create various connectors and smaller components
    for i in range(int(6 * INTERNAL_DETAIL)):
        connector = create_internal_component(
            obj,
            "connector",
            (
                random.uniform(-dimensions.x * 0.3, dimensions.x * 0.3),
                random.uniform(-dimensions.y * 0.3, dimensions.y * 0.3),
                z_offset + 0.02
            ),
            (0.02, 0.04),
            rotation=(math.pi/2, 0, 0)
        )
        connector.data.materials.append(metal_mat)
        component_objects.append(connector)
    
    print(f"Created {len(component_objects)} internal components")
    return component_objects

def convert_to_nothing_phone(data_filepath):
    """Main function to convert iPhone to Nothing Phone"""
    # Load the extracted data
    data = load_json_data(data_filepath)
    if not data:
        print("Failed to load model data, aborting conversion")
        return False
    
    print(f"Converting iPhone model '{data['meta']['object_name']}' to Nothing Phone style...")
    
    # Get the phone object
    phone_obj = bpy.data.objects.get(data['meta']['object_name'])
    if not phone_obj:
        print(f"Error: Object '{data['meta']['object_name']}' not found in the scene")
        return False
    
    # Make a copy of the phone to preserve the original
    bpy.ops.object.select_all(action='DESELECT')
    phone_obj.select_set(True)
    bpy.context.view_layer.objects.active = phone_obj
    bpy.ops.object.duplicate()
    
    # Get the duplicated object (the active one)
    nothing_phone_obj = bpy.context.active_object
    nothing_phone_obj.name = "Nothing_Phone"
    
    # Apply transformations to ensure clean geometry
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    
    # Make the back transparent
    make_back_transparent(nothing_phone_obj, data)
    
    # Create internal components
    internal_components = create_internal_components(nothing_phone_obj, data)
    
    # Create the Glyph Interface
    glyph_interface = create_glyph_interface(nothing_phone_obj, data)
    
    # Hide the original phone object
    phone_obj.hide_viewport = True
    phone_obj.hide_render = True
    
    # Set up a basic scene lighting to show off the transparent back
    setup_scene_lighting()
    
    print("iPhone successfully converted to Nothing Phone style!")
    return True

def setup_scene_lighting():
    """Set up scene lighting to showcase the nothing phone transparency"""
    # Remove existing lights
    for obj in bpy.data.objects:
        if obj.type == 'LIGHT':
            bpy.data.objects.remove(obj)
    
    # Create a key light
    bpy.ops.object.light_add(type='AREA', radius=1, location=(3, -3, 5))
    key_light = bpy.context.object
    key_light.name = "Key_Light"
    key_light.data.energy = 300
    
    # Create a fill light
    bpy.ops.object.light_add(type='AREA', radius=1, location=(-3, -3, 3))
    fill_light = bpy.context.object
    fill_light.name = "Fill_Light"
    fill_light.data.energy = 100
    
    # Create a rim light
    bpy.ops.object.light_add(type='AREA', radius=1, location=(0, 5, 0))
    rim_light = bpy.context.object
    rim_light.name = "Rim_Light"
    rim_light.data.energy = 150
    
    # Create a world environment with HDRI
    world = bpy.data.worlds.get("World")
    if world:
        world.use_nodes = True
        nodes = world.node_tree.nodes
        links = world.node_tree.links
        
        # Add an environment texture node
        env_node = nodes.new(type='ShaderNodeTexEnvironment')
        env_node.location = (-300, 300)
        
        # Connect to background
        background = nodes.get("Background")
        if background:
            links.new(env_node.outputs["Color"], background.inputs["Color"])

# -------------------------------------------------------------------------
# Main Script Execution
# -------------------------------------------------------------------------

if __name__ == "__main__":
    print("\nStarting iPhone to Nothing Phone conversion...")
    print(f"Using data from: {JSON_DATA_PATH}")
    
    # Make sure we have a scene
    if not bpy.data.filepath and not bpy.data.scenes:
        bpy.ops.wm.read_factory_settings(use_empty=False)
    
    # Load the blend file if it's not already loaded
    if len(bpy.data.objects) <= 1:  # Only default cube
        try:
            bpy.ops.wm.open_mainfile(filepath="C:/Users/deepa/blender_lego/mobile.blend")
            print("Loaded mobile.blend file")
        except Exception as e:
            print(f"Error loading blend file: {str(e)}")
    
    try:
        # Print more information about available materials for debugging
        print("\nAvailable materials in scene:")
        for i, mat in enumerate(bpy.data.materials):
            print(f"  {i+1}. {mat.name}")
        
        # Check Blender version for compatibility notes
        print(f"\nBlender version: {bpy.app.version_string}")
        
        # Print which BSDF inputs are available
        if bpy.data.materials:
            for mat in bpy.data.materials:
                if mat.use_nodes:
                    for node in mat.node_tree.nodes:
                        if node.type == 'BSDF_PRINCIPLED':
                            print(f"\nPrincipled BSDF inputs in {mat.name}:")
                            for inp in node.inputs:
                                print(f"  - {inp.name}")
                            break
                    break
        
        # Convert the model
        success = convert_to_nothing_phone(JSON_DATA_PATH)
        
        if success:
            # Save the result
            try:
                bpy.ops.wm.save_as_mainfile(filepath=OUTPUT_BLEND)
                print(f"Saved converted model to: {OUTPUT_BLEND}")
            except Exception as e:
                print(f"Error saving blend file: {str(e)}")
        else:
            print("Conversion failed")
            
    except Exception as e:
        import traceback
        print(f"Error during conversion: {str(e)}")
        traceback.print_exc()
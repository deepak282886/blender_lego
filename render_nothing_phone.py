"""
Nothing Phone - Adjustment and Rendering Script
This script adjusts the positioning of components and renders the final model

Usage:
1. Run from command line: 
   blender "C:/Users/deepa/blender_lego/nothing_phone.blend" --python "C:/Users/deepa/blender_lego/render_nothing_phone.py"
2. The rendered image will be saved as "nothing_phone_render.png"
"""

import bpy
import math
import os
from mathutils import Vector

# Configuration
OUTPUT_RENDER = "C:/Users/deepa/blender_lego/nothing_phone_render.png"
RENDER_RESOLUTION_X = 1920
RENDER_RESOLUTION_Y = 1080

def setup_scene_for_render():
    """Set up the scene with proper lighting and render settings"""
    # Use Cycles renderer for better transparency
    bpy.context.scene.render.engine = 'CYCLES'
    
    # Set render resolution
    bpy.context.scene.render.resolution_x = RENDER_RESOLUTION_X
    bpy.context.scene.render.resolution_y = RENDER_RESOLUTION_Y
    bpy.context.scene.render.resolution_percentage = 100
    
    # Setup output format
    bpy.context.scene.render.image_settings.file_format = 'PNG'
    bpy.context.scene.render.filepath = OUTPUT_RENDER
    
    # Improve render quality but keep it fast
    bpy.context.scene.cycles.samples = 128
    
    # Add world environment
    world = bpy.data.worlds["World"]
    world.use_nodes = True
    bg_node = world.node_tree.nodes["Background"]
    bg_node.inputs["Color"].default_value = (0.05, 0.05, 0.05, 1.0)  # Dark gray background
    bg_node.inputs["Strength"].default_value = 1.0

def setup_lighting():
    """Create proper lighting to showcase the phone"""
    # Remove any existing lights
    for obj in bpy.data.objects:
        if obj.type == 'LIGHT':
            bpy.data.objects.remove(obj)
    
    # Create a main key light (top-right)
    bpy.ops.object.light_add(type='AREA', radius=5, location=(3, -2, 4))
    key_light = bpy.context.object
    key_light.name = "Key_Light"
    key_light.data.energy = 500
    key_light.data.color = (1.0, 0.95, 0.9)  # Slightly warm
    
    # Create a fill light (left)
    bpy.ops.object.light_add(type='AREA', radius=5, location=(-4, 0, 2))
    fill_light = bpy.context.object
    fill_light.name = "Fill_Light"
    fill_light.data.energy = 300
    fill_light.data.color = (0.9, 0.95, 1.0)  # Slightly cool
    
    # Create a rim light (behind)
    bpy.ops.object.light_add(type='AREA', radius=3, location=(0, 4, 1))
    rim_light = bpy.context.object
    rim_light.name = "Rim_Light"
    rim_light.data.energy = 400
    
    # Create a small light for the glyph elements to make them pop
    bpy.ops.object.light_add(type='POINT', location=(0, 0, 3))
    glyph_light = bpy.context.object
    glyph_light.name = "Glyph_Light"
    glyph_light.data.energy = 50
    glyph_light.data.color = (1.0, 1.0, 1.0)

def setup_camera():
    """Set up the camera for a nice render angle"""
    # Remove any existing cameras
    for obj in bpy.data.objects:
        if obj.type == 'CAMERA':
            bpy.data.objects.remove(obj)
    
    # Add a new camera
    bpy.ops.object.camera_add(location=(5, -5, 3), rotation=(math.radians(60), 0, math.radians(45)))
    camera = bpy.context.object
    camera.name = "Render_Camera"
    
    # Make this the active camera
    bpy.context.scene.camera = camera
    
    # Set camera properties
    camera.data.lens = 50  # 50mm lens
    camera.data.sensor_width = 36  # 35mm film
    camera.data.dof.use_dof = True
    camera.data.dof.aperture_fstop = 5.6
    
    # Add a tracking constraint to follow the phone
    phone_obj = None
    for obj in bpy.data.objects:
        if "Nothing_Phone" in obj.name:
            phone_obj = obj
            break
    
    if phone_obj:
        constraint = camera.constraints.new(type='TRACK_TO')
        constraint.target = phone_obj
        constraint.track_axis = 'TRACK_NEGATIVE_Z'
        constraint.up_axis = 'UP_Y'

def adjust_materials():
    """Adjust materials for better rendering"""
    # Find and adjust the transparent back material
    for mat in bpy.data.materials:
        if "Nothing_Back_Glass" in mat.name:
            # Increase transparency slightly
            principled = None
            if mat.use_nodes:
                for node in mat.node_tree.nodes:
                    if node.type == 'BSDF_PRINCIPLED':
                        principled = node
                        break
            
            if principled:
                # Adjust transmission for better transparency
                if "Transmission" in principled.inputs:
                    principled.inputs["Transmission"].default_value = 0.95
                elif "Transmission Weight" in principled.inputs:
                    principled.inputs["Transmission Weight"].default_value = 0.95
                
                # Add slight blue tint
                principled.inputs["Base Color"].default_value = (0.9, 0.95, 1.0, 1.0)
                
                # Lower roughness for clearer glass
                principled.inputs["Roughness"].default_value = 0.05
        
        # Increase the emission strength of the glyph material
        elif "Nothing_Glyph_Material" in mat.name:
            if mat.use_nodes:
                for node in mat.node_tree.nodes:
                    if node.type == 'EMISSION':
                        if "Strength" in node.inputs:
                            node.inputs["Strength"].default_value = 10.0
                        elif "Emission" in node.inputs:
                            node.inputs["Emission"].default_value = 10.0

def adjust_component_positions():
    """Reposition the components to better match the Nothing Phone design"""
    # Get the phone object
    phone_obj = None
    for obj in bpy.data.objects:
        if "Nothing_Phone" in obj.name:
            phone_obj = obj
            break
    
    if not phone_obj:
        print("Error: Could not find the Nothing Phone object")
        return
    
    # Get phone dimensions
    dimensions = phone_obj.dimensions
    
    # Set z-position for back surface
    back_z = dimensions.z * 0.45
    
    # Adjust position of internal components
    for obj in bpy.data.objects:
        # Adjust internal components
        if "Nothing_Internal" in obj.name:
            # Position all components on the back surface
            obj.location.z = back_z
            
            # Adjust the position based on type
            if "battery" in obj.name.lower():
                # Center the battery
                obj.location.x = 0
                obj.location.y = -dimensions.y * 0.1
            elif "chip" in obj.name.lower():
                # Move the main chip to the upper part
                obj.location.x = 0
                obj.location.y = dimensions.y * 0.25
            elif "board" in obj.name.lower():
                # Make sure the board is at the back
                obj.location.z = back_z - 0.01
        
        # Adjust glyph components
        elif "Nothing_Glyph" in obj.name:
            # Position all glyph elements slightly above the back surface
            obj.location.z = back_z + 0.01
            
            # Adjust specific glyph elements
            if "ring" in obj.name.lower():
                # Position the camera ring at the top-left
                obj.location.x = -dimensions.x * 0.25
                obj.location.y = dimensions.y * 0.3
            elif "circle" in obj.name.lower() and obj.dimensions.x < dimensions.x * 0.2:
                # Position the small flash circle near the camera
                obj.location.x = -dimensions.x * 0.15
                obj.location.y = dimensions.y * 0.2
            elif "rectangle" in obj.name.lower() and obj.dimensions.y > obj.dimensions.x:
                # Position the vertical rectangle (exclamation mark) on the right
                obj.location.x = dimensions.x * 0.3
                obj.location.y = 0
            elif "rectangle" in obj.name.lower() and obj.dimensions.x > obj.dimensions.y:
                # Position the horizontal rectangle at the bottom
                obj.location.x = 0
                obj.location.y = -dimensions.y * 0.35
            elif "circle" in obj.name.lower() and obj.location.y < 0:
                # Dot for exclamation mark
                obj.location.x = dimensions.x * 0.3
                obj.location.y = -dimensions.y * 0.2

def main():
    print("\nStarting Nothing Phone adjustment and rendering...")
    
    # Adjust component positions
    adjust_component_positions()
    print("Adjusted component positions")
    
    # Set up materials
    adjust_materials()
    print("Adjusted materials")
    
    # Set up lighting
    setup_lighting()
    print("Set up lighting")
    
    # Set up camera
    setup_camera()
    print("Set up camera")
    
    # Set up scene for rendering
    setup_scene_for_render()
    print("Set up render settings")
    
    # Render the image
    print(f"Rendering to {OUTPUT_RENDER}...")
    bpy.ops.render.render(write_still=True)
    print("Rendering complete!")

# Run the script
if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        import traceback
        print(f"Error during rendering: {str(e)}")
        traceback.print_exc()
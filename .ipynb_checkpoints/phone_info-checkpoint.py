"""
iPhone to Nothing Phone Conversion - Step 1: Model Data Extraction
This script extracts all relevant information from an iPhone model in Blender
and saves it to a JSON file for further processing.

Usage:
1. Run from command line: 
   blender --background "C:/Users/deepa/blender_lego/mobile.blend" --python "C:/Users/deepa/blender_lego/phone_info.py"
2. The extracted data will be saved to the specified output path
"""

import bpy
import bmesh
import json
import os
import math
import numpy as np
from mathutils import Vector

def get_object_hierarchy(obj, parent_path=""):
    """Extract object hierarchy with all parent-child relationships"""
    current_path = parent_path + "/" + obj.name if parent_path else obj.name
    hierarchy = {
        "name": obj.name,
        "path": current_path,
        "type": obj.type,
        "location": list(obj.location),
        "rotation": [math.degrees(r) for r in obj.rotation_euler],
        "scale": list(obj.scale),
        "dimensions": list(obj.dimensions),
        "parent": obj.parent.name if obj.parent else None,
        "children": []
    }
    
    # Get all direct children
    for child in obj.children:
        hierarchy["children"].append(get_object_hierarchy(child, current_path))
        
    return hierarchy

def extract_mesh_data(obj):
    """Extract detailed mesh data from an object"""
    if obj.type != 'MESH':
        return None
    
    # Create a bmesh for better access
    mesh_data = {}
    depsgraph = bpy.context.evaluated_depsgraph_get()
    object_eval = obj.evaluated_get(depsgraph)
    mesh = object_eval.to_mesh()
    
    # Get a BMesh representation
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table()
    bm.edges.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    
    # Extract basic mesh data
    mesh_data["vertex_count"] = len(bm.verts)
    mesh_data["edge_count"] = len(bm.edges)
    mesh_data["face_count"] = len(bm.faces)
    mesh_data["polygon_count"] = sum(1 for f in bm.faces if len(f.verts) > 3)
    mesh_data["triangle_count"] = sum(1 for f in bm.faces if len(f.verts) == 3)
    
    # Extract vertices
    mesh_data["vertices"] = [[v.co.x, v.co.y, v.co.z] for v in bm.verts]
    mesh_data["normals"] = [[v.normal.x, v.normal.y, v.normal.z] for v in bm.verts]
    
    # Extract edges
    mesh_data["edges"] = [[e.verts[0].index, e.verts[1].index] for e in bm.edges]
    
    # Extract faces (polygons)
    mesh_data["faces"] = [[v.index for v in f.verts] for f in bm.faces]
    
    # Extract face normals
    mesh_data["face_normals"] = [[f.normal.x, f.normal.y, f.normal.z] for f in bm.faces]
    
    # Extract material indices per face
    mesh_data["face_materials"] = [f.material_index for f in bm.faces]
    
    # Extract UV coordinates if available
    if bm.loops.layers.uv:
        uv_layer = bm.loops.layers.uv.active
        uvs_per_face = []
        for face in bm.faces:
            face_uvs = []
            for loop in face.loops:
                uv = loop[uv_layer].uv
                face_uvs.append([uv.x, uv.y])
            uvs_per_face.append(face_uvs)
        mesh_data["uvs_per_face"] = uvs_per_face
    
    # Extract vertex colors if available
    if bm.loops.layers.color:
        color_layer = bm.loops.layers.color.active
        colors_per_face = []
        for face in bm.faces:
            face_colors = []
            for loop in face.loops:
                color = loop[color_layer]
                face_colors.append([color.r, color.g, color.b, color.a])
            colors_per_face.append(face_colors)
        mesh_data["colors_per_face"] = colors_per_face
    
    # Extract sharp edges
    mesh_data["sharp_edges"] = [e.index for e in bm.edges if e.smooth is False]
    
    # Extract smooth faces
    mesh_data["smooth_faces"] = [f.index for f in bm.faces if f.smooth]
    
    # Clean up
    bm.free()
    object_eval.to_mesh_clear()
    
    return mesh_data

def extract_material_nodes(material):
    """Extract detailed material node information"""
    if not material or not material.use_nodes:
        return None
    
    nodes_data = {}
    links_data = []
    
    # Extract node information
    for node in material.node_tree.nodes:
        node_data = {
            "type": node.type,
            "name": node.name,
            "label": node.label,
            "location": [node.location.x, node.location.y],
            "width": node.width,
            "height": node.height,
        }
        
        # Safely add properties that might not exist in all Blender versions
        if hasattr(node, "use_custom_color"):
            node_data["use_custom_color"] = node.use_custom_color
            
        if hasattr(node, "color"):
            node_data["color"] = list(node.color)
        
        # Extract node specific properties based on type
        if node.type == 'BSDF_PRINCIPLED' and hasattr(node.inputs, "get"):
            # Safely get inputs that might not exist in all Blender versions
            if "Base Color" in node.inputs:
                node_data["base_color"] = list(node.inputs["Base Color"].default_value)
            if "Metallic" in node.inputs:
                node_data["metallic"] = node.inputs["Metallic"].default_value
            if "Specular" in node.inputs:
                node_data["specular"] = node.inputs["Specular"].default_value
            if "Roughness" in node.inputs:
                node_data["roughness"] = node.inputs["Roughness"].default_value
            if "IOR" in node.inputs:
                node_data["ior"] = node.inputs["IOR"].default_value
            if "Transmission" in node.inputs:
                node_data["transmission"] = node.inputs["Transmission"].default_value
            
        elif node.type == 'TEX_IMAGE' and node.image:
            image_data = {
                "name": node.image.name,
            }
            
            # Safely add properties that might not exist in all Blender versions
            if hasattr(node.image, "filepath"):
                image_data["filepath"] = node.image.filepath
                
            if hasattr(node.image, "size") and len(node.image.size) >= 2:
                image_data["size"] = [node.image.size[0], node.image.size[1]]
                
            if hasattr(node.image, "colorspace_settings") and hasattr(node.image.colorspace_settings, "name"):
                image_data["colorspace"] = node.image.colorspace_settings.name
                
            node_data["image"] = image_data
            
        # Extract input socket information
        node_data["inputs"] = {}
        for i, input in enumerate(node.inputs):
            if hasattr(input, "default_value"):
                if isinstance(input.default_value, float):
                    node_data["inputs"][input.name] = input.default_value
                else:
                    try:
                        node_data["inputs"][input.name] = list(input.default_value)
                    except:
                        pass
        
        nodes_data[node.name] = node_data
    
    # Extract node links
    for link in material.node_tree.links:
        try:
            link_data = {
                "from_node": link.from_node.name,
                "from_socket": link.from_socket.name,
                "to_node": link.to_node.name,
                "to_socket": link.to_socket.name
            }
            links_data.append(link_data)
        except:
            # Skip links that might be broken
            continue
    
    return {
        "nodes": nodes_data,
        "links": links_data
    }

def extract_material_data(obj):
    """Extract detailed material information from an object"""
    materials_data = {}
    
    for slot_idx, slot in enumerate(obj.material_slots):
        if not slot.material:
            continue
            
        mat = slot.material
        mat_data = {
            "name": mat.name,
            "use_nodes": mat.use_nodes,
            "slot_index": slot_idx,
        }
        
        # Safely add properties that might not be available in all Blender versions
        if hasattr(mat, "diffuse_color"):
            mat_data["diffuse_color"] = list(mat.diffuse_color)
        
        if hasattr(mat, "metallic"):
            mat_data["metallic"] = mat.metallic
            
        if hasattr(mat, "roughness"):
            mat_data["roughness"] = mat.roughness
            
        if hasattr(mat, "blend_method"):
            mat_data["blend_method"] = mat.blend_method
            
        if hasattr(mat, "shadow_method"):
            mat_data["shadow_method"] = mat.shadow_method
            
        if hasattr(mat, "alpha_threshold"):
            mat_data["alpha_threshold"] = mat.alpha_threshold
        
        # Extract node tree if available
        if mat.use_nodes:
            mat_data["node_tree"] = extract_material_nodes(mat)
            
        materials_data[mat.name] = mat_data
    
    return materials_data

def extract_modifiers(obj):
    """Extract modifier information from an object"""
    modifiers_data = {}
    
    for mod in obj.modifiers:
        mod_data = {
            "name": mod.name,
            "type": mod.type,
            "show_viewport": mod.show_viewport,
            "show_render": mod.show_render
        }
        
        # Extract specific modifier parameters based on type
        if mod.type == 'SUBSURF':
            mod_data["levels"] = mod.levels
            mod_data["render_levels"] = mod.render_levels
            
        elif mod.type == 'SOLIDIFY':
            mod_data["thickness"] = mod.thickness
            mod_data["offset"] = mod.offset
            
        elif mod.type == 'BEVEL':
            mod_data["width"] = mod.width
            mod_data["segments"] = mod.segments
            
        # Add more modifier types as needed
            
        modifiers_data[mod.name] = mod_data
    
    return modifiers_data

def extract_constraints(obj):
    """Extract constraint information from an object"""
    constraints_data = {}
    
    for constraint in obj.constraints:
        constraint_data = {
            "name": constraint.name,
            "type": constraint.type,
            "influence": constraint.influence,
            "mute": constraint.mute
        }
        
        # Extract specific constraint parameters based on type
        if constraint.type == 'COPY_LOCATION':
            constraint_data["target"] = constraint.target.name if constraint.target else None
            constraint_data["use_x"] = constraint.use_x
            constraint_data["use_y"] = constraint.use_y
            constraint_data["use_z"] = constraint.use_z
            
        # Add more constraint types as needed
            
        constraints_data[constraint.name] = constraint_data
    
    return constraints_data

def identify_phone_components(obj, hierarchy):
    """Attempt to identify common phone components based on object names and materials"""
    components = {}
    
    # Keywords to identify common phone parts
    component_keywords = {
        "screen": ["screen", "display", "glass", "lcd"],
        "back_panel": ["back", "cover", "panel", "housing"],
        "camera": ["camera", "lens", "cam"],
        "buttons": ["button", "key", "switch", "power", "volume"],
        "speakers": ["speaker", "audio", "sound"],
        "ports": ["port", "usb", "lightning", "charger", "headphone"],
        "internal": ["circuit", "board", "pcb", "component", "internal", "battery"]
    }
    
    # Recursively check object and its children
    def check_object(obj_data, path=""):
        obj_name = obj_data["name"].lower()
        current_path = f"{path}/{obj_name}" if path else obj_name
        
        # Check if this object matches any component keywords
        for component_type, keywords in component_keywords.items():
            for keyword in keywords:
                if keyword in obj_name:
                    if component_type not in components:
                        components[component_type] = []
                    components[component_type].append({
                        "name": obj_data["name"],
                        "path": current_path
                    })
                    break
        
        # Check children
        for child in obj_data["children"]:
            check_object(child, current_path)
    
    # Start recursive check
    check_object(hierarchy)
    
    return components

def extract_phone_model_data(obj_name=None):
    """Main function to extract all relevant data from a phone model"""
    # Get the phone object
    if obj_name:
        phone_obj = bpy.data.objects.get(obj_name)
        if not phone_obj:
            raise ValueError(f"Object '{obj_name}' not found in the scene")
    else:
        # If no object name provided, use the active object
        phone_obj = bpy.context.active_object
        if not phone_obj:
            # In background mode, there might not be an active object
            # Try to find the first mesh object
            for obj in bpy.data.objects:
                if obj.type == 'MESH':
                    phone_obj = obj
                    break
            if not phone_obj:
                raise ValueError("No suitable objects found in the scene")
    
    print(f"Extracting data from object: {phone_obj.name}")
    
    # Create our data structure
    phone_data = {
        "meta": {
            "blender_version": bpy.app.version_string,
            "extraction_time": bpy.context.scene.render.fps,
            "object_name": phone_obj.name
        },
        "hierarchy": None,
        "mesh": None,
        "materials": None,
        "modifiers": None,
        "constraints": None,
        "components": None
    }
    
    # Extract object hierarchy
    print("Extracting object hierarchy...")
    phone_data["hierarchy"] = get_object_hierarchy(phone_obj)
    
    # Extract mesh data
    print("Extracting mesh data...")
    phone_data["mesh"] = extract_mesh_data(phone_obj)
    
    # Extract material data
    print("Extracting material data...")
    phone_data["materials"] = extract_material_data(phone_obj)
    
    # Extract modifiers
    print("Extracting modifiers...")
    phone_data["modifiers"] = extract_modifiers(phone_obj)
    
    # Extract constraints
    print("Extracting constraints...")
    phone_data["constraints"] = extract_constraints(phone_obj)
    
    # Try to identify phone components
    print("Identifying phone components...")
    phone_data["components"] = identify_phone_components(phone_obj, phone_data["hierarchy"])
    
    # Extract children mesh data if they exist
    if phone_obj.children:
        print(f"Found {len(phone_obj.children)} child objects, extracting their data...")
        phone_data["children_data"] = {}
        
        for child in phone_obj.children:
            child_data = {
                "mesh": extract_mesh_data(child),
                "materials": extract_material_data(child),
                "modifiers": extract_modifiers(child),
                "constraints": extract_constraints(child)
            }
            phone_data["children_data"][child.name] = child_data
    
    return phone_data

def save_to_json(data, filepath):
    """Save extracted data to a JSON file"""
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)
    print(f"Data saved to: {filepath}")

def extract_and_save(obj_name=None, output_path=None):
    """Extract data and save to file"""
    # Default output path if none provided
    if not output_path:
        # Save to Blender's temp directory
        output_path = os.path.join(bpy.app.tempdir, "phone_model_data.json")
    
    try:
        # Extract the data
        phone_data = extract_phone_model_data(obj_name)
        
        # Save to JSON
        save_to_json(phone_data, output_path)
        
        return f"Successfully extracted data from {'the selected object' if not obj_name else obj_name} and saved to {output_path}"
        
    except Exception as e:
        return f"Error: {str(e)}"

# Run the extraction
if __name__ == "__main__":
    # Make sure we have a scene
    if not bpy.data.filepath and not bpy.data.scenes:
        bpy.ops.wm.read_factory_settings(use_empty=False)
    
    # Specify the path for output
    OUTPUT_FILE_PATH = "C:/Users/deepa/blender_lego/phone_model_data.json"
    
    print("Starting phone model extraction script...")
    print(f"Blender version: {bpy.app.version_string}")
    print(f"Output will be saved to: {OUTPUT_FILE_PATH}")
    print(f"Number of objects in scene: {len(bpy.data.objects)}")
    
    # List all objects for debugging
    print("\nAvailable objects in scene:")
    for i, obj in enumerate(bpy.data.objects):
        print(f"  {i+1}. {obj.name} (Type: {obj.type})")
    
    # Find a likely phone object in the scene
    # When running in background mode, we need to find the phone object automatically
    likely_phone_obj = None
    
    # First try to find objects with names containing "phone", "iphone", "mobile"
    phone_keywords = ["phone", "iphone", "mobile", "smartphone", "cell"]
    for obj in bpy.data.objects:
        obj_name_lower = obj.name.lower()
        if any(keyword in obj_name_lower for keyword in phone_keywords):
            likely_phone_obj = obj.name
            print(f"Found likely phone object by name: {likely_phone_obj}")
            break
    
    # If no matching name, try to find a complex mesh object
    if not likely_phone_obj:
        # Look for objects with significant vertices that might be phones
        best_candidate = None
        highest_vertex_count = 0
        
        for obj in bpy.data.objects:
            if obj.type == 'MESH' and hasattr(obj.data, "vertices"):
                vertex_count = len(obj.data.vertices)
                if vertex_count > highest_vertex_count:
                    highest_vertex_count = vertex_count
                    best_candidate = obj.name
        
        if best_candidate and highest_vertex_count > 100:  # Assuming phones have reasonable complexity
            likely_phone_obj = best_candidate
            print(f"Found likely phone object by complexity: {likely_phone_obj} with {highest_vertex_count} vertices")
    
    # If we still don't have a likely phone object, use the first mesh object
    if not likely_phone_obj:
        for obj in bpy.data.objects:
            if obj.type == 'MESH':
                likely_phone_obj = obj.name
                print(f"No phone object identified, using first mesh object: {likely_phone_obj}")
                break
    
    # If no mesh objects found at all
    if not likely_phone_obj:
        print("No suitable objects found in the scene!")
        exit(1)
    
    try:
        # Extract and save the data
        result = extract_and_save(likely_phone_obj, OUTPUT_FILE_PATH)
        print(result)
    except Exception as e:
        import traceback
        print(f"Error during extraction: {str(e)}")
        traceback.print_exc()
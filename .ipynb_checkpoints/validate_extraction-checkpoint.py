"""
Validation script for phone model data extraction
This script loads and validates the phone_model_data.json file
to ensure all necessary information was extracted correctly.

Usage:
1. Run this script in Python: python validate_extraction.py
"""

import json
import os
import sys

def load_json_data(filepath):
    """Load the extracted JSON data"""
    try:
        with open(filepath, 'r') as f:
            data = json.load(f)
        return data
    except Exception as e:
        print(f"Error loading JSON file: {str(e)}")
        return None

def validate_data(data):
    """Validate that all expected data is present and properly structured"""
    # Check basic structure
    required_keys = ["meta", "hierarchy", "mesh", "materials"]
    missing_keys = [key for key in required_keys if key not in data]
    if missing_keys:
        print(f"Missing required sections: {', '.join(missing_keys)}")
        return False
    
    # Validate meta information
    if "object_name" not in data["meta"]:
        print("Missing object name in meta section")
        return False
    
    # Validate mesh data
    mesh = data.get("mesh", {})
    if not mesh:
        print("Mesh data is empty")
        return False
    
    required_mesh_keys = ["vertices", "faces"]
    missing_mesh_keys = [key for key in required_mesh_keys if key not in mesh]
    if missing_mesh_keys:
        print(f"Missing required mesh data: {', '.join(missing_mesh_keys)}")
        return False
    
    # Check if we have enough geometry
    vertex_count = len(mesh.get("vertices", []))
    face_count = len(mesh.get("faces", []))
    
    print(f"Mesh statistics:")
    print(f"  - Vertices: {vertex_count}")
    print(f"  - Faces: {face_count}")
    
    if vertex_count < 10:
        print("WARNING: Very few vertices detected. This might not be a detailed phone model.")
    
    if face_count < 10:
        print("WARNING: Very few faces detected. This might not be a detailed phone model.")
    
    # Check materials
    materials = data.get("materials", {})
    if not materials:
        print("WARNING: No materials found")
    else:
        print(f"Materials found: {len(materials)}")
        for mat_name in materials:
            print(f"  - {mat_name}")
    
    # Check for components identification
    components = data.get("components", {})
    if not components:
        print("WARNING: No phone components were identified automatically")
    else:
        print("Identified components:")
        for comp_type, comp_list in components.items():
            print(f"  - {comp_type}: {len(comp_list)} object(s)")
    
    # Check for child objects
    children_data = data.get("children_data", {})
    if not children_data:
        print("WARNING: No child objects found. This might be a single-object phone model.")
    else:
        print(f"Child objects found: {len(children_data)}")
        for child_name in children_data:
            print(f"  - {child_name}")
    
    return True

def provide_recommendations(data):
    """Provide recommendations based on the extracted data"""
    print("\nRECOMMENDATIONS:")
    
    # Check if we have enough detail for a Nothing Phone conversion
    mesh = data.get("mesh", {})
    vertex_count = len(mesh.get("vertices", []))
    face_count = len(mesh.get("faces", []))
    
    if vertex_count < 500 or face_count < 500:
        print("- The model appears to be low-poly. You might want to subdivide it")
        print("  before adding Nothing Phone details for better visual quality.")
    
    # Check if we identified components
    components = data.get("components", {})
    if not components:
        print("- No phone components were automatically identified.")
        print("  You'll need to manually identify which parts of the model are the")
        print("  back panel, camera, buttons, etc. in your conversion script.")
    
    # Check if materials support transparency
    materials = data.get("materials", {})
    has_transparent_material = False
    
    for mat_name, mat_data in materials.items():
        node_tree = mat_data.get("node_tree", {})
        nodes = node_tree.get("nodes", {})
        
        for node_name, node in nodes.items():
            if node.get("type") == "BSDF_PRINCIPLED" and "transmission" in node and node["transmission"] > 0:
                has_transparent_material = True
                break
    
    if not has_transparent_material:
        print("- No transparent materials found. You'll need to create a new")
        print("  transparent material for the Nothing Phone's back panel.")
    
    # Provide next steps
    print("\nNEXT STEPS:")
    print("1. Create a script to modify the materials for transparency")
    print("2. Add internal components using the extracted geometry as a guide")
    print("3. Create the Glyph Interface (LED strips) around the components")
    print("4. Optimize the model for the final result")

def main():
    filepath = "C:/Users/deepa/blender_lego/phone_model_data.json"
    
    if not os.path.exists(filepath):
        print(f"Error: File not found at {filepath}")
        return
    
    print(f"Loading data from {filepath}")
    data = load_json_data(filepath)
    
    if not data:
        print("Failed to load data")
        return
    
    print(f"\nEXTRACTION VALIDATION:")
    is_valid = validate_data(data)
    
    if is_valid:
        print("\nData validation successful! The extraction appears to be complete.")
        provide_recommendations(data)
    else:
        print("\nData validation failed. The extraction may be incomplete.")

if __name__ == "__main__":
    main()
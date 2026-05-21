import bpy
import json
from pathlib import Path

def create_folder_structure():
    """Create folder structure for Phase 3 assets"""
    base_path = Path(bpy.path.abspath("//LEGO_Assets"))
    folders = [
        "Phase_03_Slopes/Basic_Slopes",
        "Phase_03_Slopes/Inverted_Slopes",
        "Phase_03_Slopes/Wedges",
        "Phase_03_Slopes/Corner_Slopes"
    ]
    
    for folder in folders:
        folder_path = base_path / folder
        folder_path.mkdir(parents=True, exist_ok=True)
    
    return base_path

def clear_scene():
    """Clear the current Blender scene"""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    
    # Remove all materials
    for material in bpy.data.materials:
        bpy.data.materials.remove(material)

def create_materials():
    """Create LEGO materials"""
    # Primary material slot
    mat_primary = bpy.data.materials.new(name="LEGO_Primary")
    mat_primary.use_nodes = True
    
    # Secondary material slot (for future use)
    mat_secondary = bpy.data.materials.new(name="LEGO_Secondary")
    mat_secondary.use_nodes = True
    
    return [mat_primary, mat_secondary]

def calculate_mass(width, length, height):
    """Calculate mass based on dimensions"""
    # Approximate mass calculation based on LEGO brick weight
    volume = width * length * height
    density = 0.95  # grams per LU^3 (approximation)
    return round(volume * density, 2)

def save_element(element, metadata, base_path):
    """Save brick and metadata"""
    element_id = metadata["element_id"]
    category = metadata["category"]
    
    # Determine subfolder based on category
    if category == "basic_slope":
        subfolder = "Phase_03_Slopes/Basic_Slopes"
    elif category == "inverted_slope":
        subfolder = "Phase_03_Slopes/Inverted_Slopes"
    elif category == "wedge":
        subfolder = "Phase_03_Slopes/Wedges"
    elif category == "corner_slope":
        subfolder = "Phase_03_Slopes/Corner_Slopes"
    else:
        subfolder = "Phase_03_Slopes/Other"
    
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
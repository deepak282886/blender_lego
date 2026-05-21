import bpy
import bmesh
import math
import os
import json

# Constants
LU = 1.0  # LEGO Unit
STUD_DIAMETER = 0.48
STUD_HEIGHT = 0.17
WALL_THICKNESS = 0.12
BRICK_HEIGHT = 1.2
TUBE_OUTER_DIAMETER = 0.64
TUBE_INNER_DIAMETER = 0.48

class BasicSlopeGenerator:
    def __init__(self, output_dir=None):
        """Initialize the Basic Slope Generator"""
        if output_dir is None:
            self.output_dir = os.path.join(os.getcwd(), "LEGO_Assets", "Phase_03_Slopes", "Basic_Slopes")
        else:
            self.output_dir = output_dir
            
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Define all basic slope variations
        self.slope_variations = [
            {"name": "slope_45_1x2", "width": 1, "length": 2, "height": 1},
            {"name": "slope_45_1x3", "width": 1, "length": 3, "height": 1},
            {"name": "slope_45_1x4", "width": 1, "length": 4, "height": 1},
            {"name": "slope_45_2x2", "width": 2, "length": 2, "height": 1},
            {"name": "slope_45_2x3", "width": 2, "length": 3, "height": 1},
            {"name": "slope_45_2x4", "width": 2, "length": 4, "height": 1},
        ]
    
    def create_slope_body(self, width, length, height):
        """Create the main slope body geometry with proper hollow interior"""
        vertices = []
        faces = []
        
        # Calculate dimensions
        width_lu = width * LU
        length_lu = length * LU
        height_lu = height * BRICK_HEIGHT
        
        # LEGO slopes have studs positioned 1 LU from the back edge
        # The flat section extends for about 1 LU, then slopes
        flat_section = 1.0 * LU  # Flat section at the top
        
        # Create the outer shell vertices
        # Bottom vertices (counter-clockwise from origin)
        vertices.extend([
            (0, 0, 0),                    # 0: Bottom-front-left
            (length_lu, 0, 0),            # 1: Bottom-back-left
            (length_lu, width_lu, 0),      # 2: Bottom-back-right
            (0, width_lu, 0),             # 3: Bottom-front-right
        ])
        
        # Top vertices - flat section at back, then slope to front
        vertices.extend([
            (0, 0, 0),                                # 4: Top-front-left (at bottom level)
            (length_lu - flat_section, 0, height_lu), # 5: Top-slope-start-left
            (length_lu, 0, height_lu),                # 6: Top-back-left
            (length_lu, width_lu, height_lu),         # 7: Top-back-right
            (length_lu - flat_section, width_lu, height_lu), # 8: Top-slope-start-right
            (0, width_lu, 0),                         # 9: Top-front-right (at bottom level)
        ])
        
        # Create inner vertices for hollow interior
        inner_vertices = []
        
        # Inner bottom vertices
        inner_vertices.extend([
            (WALL_THICKNESS, WALL_THICKNESS, WALL_THICKNESS),           # 10: Inner bottom-front-left
            (length_lu - WALL_THICKNESS, WALL_THICKNESS, WALL_THICKNESS), # 11: Inner bottom-back-left
            (length_lu - WALL_THICKNESS, width_lu - WALL_THICKNESS, WALL_THICKNESS), # 12: Inner bottom-back-right
            (WALL_THICKNESS, width_lu - WALL_THICKNESS, WALL_THICKNESS), # 13: Inner bottom-front-right
        ])
        
        # Inner top vertices - flat section at back, then slope to front
        inner_vertices.extend([
            (WALL_THICKNESS, WALL_THICKNESS, WALL_THICKNESS),                    # 14: Inner top-front-left (at wall thickness level)
            (length_lu - flat_section - WALL_THICKNESS, WALL_THICKNESS, height_lu - WALL_THICKNESS), # 15: Inner top-slope-start-left
            (length_lu - WALL_THICKNESS, WALL_THICKNESS, height_lu - WALL_THICKNESS),                # 16: Inner top-back-left
            (length_lu - WALL_THICKNESS, width_lu - WALL_THICKNESS, height_lu - WALL_THICKNESS),     # 17: Inner top-back-right
            (length_lu - flat_section - WALL_THICKNESS, width_lu - WALL_THICKNESS, height_lu - WALL_THICKNESS), # 18: Inner top-slope-start-right
            (WALL_THICKNESS, width_lu - WALL_THICKNESS, WALL_THICKNESS),         # 19: Inner top-front-right (at wall thickness level)
        ])
        
        # Add inner vertices to the main vertex list
        vertices.extend(inner_vertices)
        
        # Define faces for the complete shell
        faces = [
            # Outer faces
            # NO BOTTOM FACE - Keep it open so tubes are visible
            # Back (full height)
            (1, 6, 7, 2),
            # Top flat section
            (6, 5, 8, 7),
            # Sloped section
            (5, 4, 9, 8),
            # Front (short edge)
            (0, 3, 9, 4),
            # Left side
            (0, 4, 5, 6, 1),
            # Right side
            (3, 2, 7, 8, 9),
            
            # Inner faces
            # Inner back wall
            (11, 12, 17, 16),
            # Inner top flat section
            (16, 17, 18, 15),
            # Inner sloped section
            (15, 18, 19, 14),
            # Inner front edge
            (10, 14, 19, 13),
            # Inner left side
            (10, 11, 16, 15, 14),
            # Inner right side
            (13, 19, 18, 17, 12),
            
            # Connecting walls between outer and inner
            # Back wall thickness
            (1, 11, 16, 6),
            (11, 12, 17, 16),
            (12, 2, 7, 17),
            
            # Top flat thickness
            (6, 16, 15, 5),
            (16, 17, 18, 15),
            (17, 7, 8, 18),
            
            # Slope thickness
            (5, 15, 14, 4),
            (15, 18, 19, 14),
            (18, 8, 9, 19),
            
            # Front thickness
            (0, 10, 14, 4),
            (10, 13, 19, 14),
            (13, 3, 9, 19),
            
            # Side wall thickness
            (0, 1, 11, 10),
            (3, 13, 12, 2),
            
            # Bottom edge connecting outer bottom to inner (creates bottom rim)
            (0, 3, 13, 10),
            (1, 0, 10, 11),
            (2, 1, 11, 12),
            (3, 2, 12, 13),
        ]
        
        # Create mesh
        mesh = bpy.data.meshes.new(name="slope_body")
        mesh.from_pydata(vertices, [], faces)
        mesh.update()
        
        # Create object
        body = bpy.data.objects.new("slope_body", mesh)
        bpy.context.collection.objects.link(body)
        
        # Make the object active and select it
        bpy.context.view_layer.objects.active = body
        body.select_set(True)
        
        return body
    
    def create_stud(self, position):
        """Create a single stud"""
        bpy.ops.mesh.primitive_cylinder_add(
            radius=STUD_DIAMETER/2,
            depth=STUD_HEIGHT,
            vertices=16,
            location=(position[0], position[1], position[2] + STUD_HEIGHT/2)
        )
        return bpy.context.active_object
    
    def add_studs(self, width, length, height):
        """Add studs on the flat top section"""
        studs = []
        stud_positions = []
        
        height_lu = height * BRICK_HEIGHT
        
        # LEGO studs are positioned 0.5 LU from edges
        # On slopes, they're only on the flat section
        
        # For standard slopes, studs are typically only at the back
        # Position them 0.5 LU from the back edge
        for y in range(width):
            x_pos = (length - 0.5) * LU  # 0.5 LU from back edge
            y_pos = (y + 0.5) * LU
            z_pos = height_lu
            
            stud = self.create_stud((x_pos, y_pos, z_pos))
            stud.name = f"Stud_0_{y}"
            
            studs.append(stud)
            stud_positions.append({
                "id": f"Stud_0_{y}",
                "position": [x_pos, y_pos, z_pos]
            })
        
        return studs, stud_positions
    
    def create_tube(self, position, name, height):
        """Create a single tube for bottom connection"""
        # Outer cylinder - positioned to extend downward from bottom
        bpy.ops.mesh.primitive_cylinder_add(
            radius=TUBE_OUTER_DIAMETER/2,
            depth=height - WALL_THICKNESS,
            vertices=16,
            location=(position[0], position[1], (height - WALL_THICKNESS)/2)
        )
        outer = bpy.context.active_object
        
        # Inner cylinder (hollow) - positioned to extend through entire height
        bpy.ops.mesh.primitive_cylinder_add(
            radius=TUBE_INNER_DIAMETER/2,
            depth=height,
            vertices=16,
            location=(position[0], position[1], height/2)
        )
        inner = bpy.context.active_object
        
        # Boolean difference
        modifier = outer.modifiers.new(name="Boolean", type='BOOLEAN')
        modifier.operation = 'DIFFERENCE'
        modifier.object = inner
        
        bpy.context.view_layer.objects.active = outer
        bpy.ops.object.modifier_apply(modifier="Boolean")
        
        # Delete inner cylinder
        bpy.data.objects.remove(inner, do_unlink=True)
        
        outer.name = name
        return outer
    
    def add_tubes(self, width, length, height):
        """Add tubes inside the hollow interior - matched to stud positions"""
        tubes = []
        tube_positions = []
        
        height_lu = height * BRICK_HEIGHT
        
        # Tubes should be positioned directly under studs
        # Since studs are only at the back, tubes are also only at the back
        for y in range(width):
            x_pos = (length - 0.5) * LU  # 0.5 LU from back edge, same as studs
            y_pos = (y + 0.5) * LU
            z_pos = 0  # Position at base
            
            tube = self.create_tube((x_pos, y_pos, z_pos), f"Tube_0_{y}", height_lu)
            tubes.append(tube)
            tube_positions.append({
                "id": f"Tube_0_{y}",
                "position": [x_pos, y_pos, 0]  # Record at base level
            })
        
        return tubes, tube_positions
    
    def create_slope(self, name, width, length, height):
        """Create a complete slope element"""
        # Clear scene
        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.object.delete()
        
        # Create the main body
        body = self.create_slope_body(width, length, height)
        
        # Add studs
        studs, stud_positions = self.add_studs(width, length, height)
        
        # Add tubes
        tubes, tube_positions = self.add_tubes(width, length, height)
        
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
        final_object.name = name
        
        # Set origin to bottom-front-left corner
        bpy.context.scene.cursor.location = (0, 0, 0)
        bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
        
        # Create metadata
        metadata = {
            "element_id": name,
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
                "max": [length * LU, width * LU, height * BRICK_HEIGHT]
            },
            "category": "basic_slope",
            "color_slots": ["primary"]
        }
        
        return final_object, metadata
    
    def save_element(self, element, metadata, name):
        """Save the element as a .blend file and its metadata"""
        # Save the .blend file
        blend_filepath = os.path.join(self.output_dir, f"{name}.blend")
        
        # Create a new empty file
        bpy.ops.wm.save_as_mainfile(filepath=blend_filepath)
        
        # Remove everything except our element
        bpy.ops.object.select_all(action='SELECT')
        element.select_set(False)
        bpy.ops.object.delete()
        
        # Select our element
        element.select_set(True)
        bpy.context.view_layer.objects.active = element
        
        # Save the file again with just our element
        bpy.ops.wm.save_mainfile()
        
        # Save the metadata
        metadata_filepath = os.path.join(self.output_dir, f"{name}_meta.json")
        with open(metadata_filepath, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"Saved: {blend_filepath}")
        print(f"Saved: {metadata_filepath}")
    
    def generate_all_slopes(self):
        """Generate all basic slope variations"""
        for variation in self.slope_variations:
            name = variation["name"]
            width = variation["width"]
            length = variation["length"]
            height = variation["height"]
            
            print(f"\nCreating {name}...")
            
            # Create the slope
            element, metadata = self.create_slope(name, width, length, height)
            
            # Save the element
            self.save_element(element, metadata, name)
        
        print("\nAll basic slopes created successfully!")


# Main execution
if __name__ == "__main__":
    generator = BasicSlopeGenerator()
    generator.generate_all_slopes()
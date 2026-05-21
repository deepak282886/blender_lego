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

class InvertedSlopeGenerator:
    def __init__(self, output_dir=None):
        """Initialize the Inverted Slope Generator"""
        if output_dir is None:
            self.output_dir = os.path.join(os.getcwd(), "LEGO_Assets", "Phase_03_Slopes", "Inverted_Slopes")
        else:
            self.output_dir = output_dir
            
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Define all inverted slope variations
        self.inverted_slope_variations = [
            {"name": "inverted_slope_45_1x2", "width": 1, "length": 2, "height": 1},
            {"name": "inverted_slope_45_1x3", "width": 1, "length": 3, "height": 1},
            {"name": "inverted_slope_45_2x2", "width": 2, "length": 2, "height": 1},
            {"name": "inverted_slope_45_2x3", "width": 2, "length": 3, "height": 1},
            {"name": "inverted_slope_45_2x4", "width": 2, "length": 4, "height": 1},
        ]
    
    def create_inverted_slope_body(self, width, length, height):
        """Create the main inverted slope body geometry with proper hollow interior"""
        vertices = []
        faces = []
        
        # Calculate dimensions
        width_lu = width * LU
        length_lu = length * LU
        height_lu = height * BRICK_HEIGHT
        
        # For inverted slopes, we have a flat section at the front and slope at the back
        flat_section = 1.0 * LU  # Flat section at the front
        
        # Create the outer shell vertices
        # Bottom vertices - inverted slope starts after flat section
        vertices.extend([
            (0, 0, 0),                              # 0: Bottom-front-left
            (flat_section, 0, 0),                   # 1: Bottom-flat-end-left
            (length_lu, 0, height_lu),              # 2: Bottom-back-left (raised due to inverted slope)
            (length_lu, width_lu, height_lu),        # 3: Bottom-back-right (raised)
            (flat_section, width_lu, 0),            # 4: Bottom-flat-end-right
            (0, width_lu, 0),                       # 5: Bottom-front-right
        ])
        
        # Top vertices - completely flat
        vertices.extend([
            (0, 0, height_lu),                      # 6: Top-front-left
            (length_lu, 0, height_lu),              # 7: Top-back-left
            (length_lu, width_lu, height_lu),        # 8: Top-back-right
            (0, width_lu, height_lu),               # 9: Top-front-right
        ])
        
        # Create inner vertices for hollow interior
        inner_vertices = []
        
        # Inner bottom vertices - with inverted slope
        inner_vertices.extend([
            (WALL_THICKNESS, WALL_THICKNESS, WALL_THICKNESS),                                    # 10: Inner bottom-front-left
            (flat_section, WALL_THICKNESS, WALL_THICKNESS),                                      # 11: Inner bottom-flat-end-left
            (length_lu - WALL_THICKNESS, WALL_THICKNESS, height_lu - WALL_THICKNESS),            # 12: Inner bottom-back-left (raised)
            (length_lu - WALL_THICKNESS, width_lu - WALL_THICKNESS, height_lu - WALL_THICKNESS), # 13: Inner bottom-back-right (raised)
            (flat_section, width_lu - WALL_THICKNESS, WALL_THICKNESS),                           # 14: Inner bottom-flat-end-right
            (WALL_THICKNESS, width_lu - WALL_THICKNESS, WALL_THICKNESS),                         # 15: Inner bottom-front-right
        ])
        
        # Inner top vertices - flat
        inner_vertices.extend([
            (WALL_THICKNESS, WALL_THICKNESS, height_lu - WALL_THICKNESS),                        # 16: Inner top-front-left
            (length_lu - WALL_THICKNESS, WALL_THICKNESS, height_lu - WALL_THICKNESS),            # 17: Inner top-back-left
            (length_lu - WALL_THICKNESS, width_lu - WALL_THICKNESS, height_lu - WALL_THICKNESS), # 18: Inner top-back-right
            (WALL_THICKNESS, width_lu - WALL_THICKNESS, height_lu - WALL_THICKNESS),             # 19: Inner top-front-right
        ])
        
        # Add inner vertices to the main vertex list
        vertices.extend(inner_vertices)
        
        # Define faces for the complete shell
        faces = [
            # Outer faces
            # Top (complete flat surface)
            (6, 9, 8, 7),
            
            # Back (connects to raised part of bottom)
            (2, 7, 8, 3),
            
            # Front (full height wall)
            (0, 5, 9, 6),
            
            # Left side (with inverted slope transition)
            (0, 6, 7, 2, 1),
            
            # Right side (with inverted slope transition)
            (5, 4, 3, 8, 9),
            
            # REMOVED Bottom flat section - to make tube visible
            # (0, 1, 4, 5),
            
            # Bottom inverted slope section
            (1, 2, 3, 4),
            
            # Inner faces
            # Inner top
            (16, 17, 18, 19),
            
            # Inner back
            (12, 13, 18, 17),
            
            # Inner front
            (10, 15, 19, 16),
            
            # Inner left side
            (10, 16, 17, 12, 11),
            
            # Inner right side
            (15, 14, 13, 18, 19),
            
            # REMOVED Inner bottom flat - to make tube visible
            # (10, 11, 14, 15),
            
            # Inner bottom slope
            (11, 12, 13, 14),
            
            # Connecting walls between outer and inner
            # Top thickness
            (6, 16, 17, 7),
            (7, 17, 18, 8),
            (8, 18, 19, 9),
            (9, 19, 16, 6),
            
            # Front thickness
            (0, 10, 16, 6),
            (5, 9, 19, 15),
            
            # Back thickness
            (2, 12, 17, 7),
            (3, 8, 18, 13),
            
            # Side thickness
            (0, 1, 11, 10),
            (5, 15, 14, 4),
            
            # Slope transition thickness
            (1, 2, 12, 11),
            (4, 14, 13, 3),
            
            # REMOVED Bottom edge - to make tube visible
            # (0, 5, 15, 10),
            # (1, 4, 14, 11),
        ]
        
        # Create mesh
        mesh = bpy.data.meshes.new(name="inverted_slope_body")
        mesh.from_pydata(vertices, [], faces)
        mesh.update()
        
        # Create object
        body = bpy.data.objects.new("inverted_slope_body", mesh)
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
    
    def add_studs_and_tubes(self, width, length, height):
        """Add studs and tubes on the top surface - side by side in each row"""
        top_elements = []
        stud_positions = []
        tube_positions = []
        
        height_lu = height * BRICK_HEIGHT
        
        # For each row
        for y in range(width):
            # For each position in the row
            for x in range(length):
                x_pos = (x + 0.5) * LU
                y_pos = (y + 0.5) * LU
                z_pos = height_lu
                
                # For odd x positions (1, 3, 5, etc.), place tubes
                # For even x positions (0, 2, 4, etc.), place studs
                # This creates a side-by-side pattern in each row
                is_stud_position = x % 2 == 0
                
                if is_stud_position:
                    # Create stud
                    bpy.ops.mesh.primitive_cylinder_add(
                        radius=STUD_DIAMETER/2,
                        depth=STUD_HEIGHT,
                        vertices=16,
                        location=(x_pos, y_pos, z_pos + STUD_HEIGHT/2)
                    )
                    stud = bpy.context.active_object
                    stud.name = f"Stud_{x}_{y}"
                    
                    # Add LEGO logo on top (simplified)
                    bpy.ops.mesh.primitive_cylinder_add(
                        radius=STUD_DIAMETER/6,
                        depth=0.05,
                        vertices=16,
                        location=(x_pos, y_pos, z_pos + STUD_HEIGHT)
                    )
                    logo = bpy.context.active_object
                    logo.name = f"Logo_{x}_{y}"
                    
                    # Join logo with stud
                    bpy.ops.object.select_all(action='DESELECT')
                    stud.select_set(True)
                    logo.select_set(True)
                    bpy.context.view_layer.objects.active = stud
                    bpy.ops.object.join()
                    
                    top_elements.append(stud)
                    stud_positions.append({
                        "id": f"Stud_{x}_{y}",
                        "position": [x_pos, y_pos, z_pos]
                    })
                    
                    # For studs, add tubes underneath, but only in the front (no slope)
                    if x == 0:  # Front row
                        # Create tube under stud
                        bpy.ops.mesh.primitive_cylinder_add(
                            radius=TUBE_OUTER_DIAMETER/2,
                            depth=height_lu - WALL_THICKNESS,
                            vertices=16,
                            location=(x_pos, y_pos, (height_lu - WALL_THICKNESS)/2)
                        )
                        tube_outer = bpy.context.active_object
                        
                        # Inner cylinder (hollow)
                        bpy.ops.mesh.primitive_cylinder_add(
                            radius=TUBE_INNER_DIAMETER/2,
                            depth=height_lu,
                            vertices=16,
                            location=(x_pos, y_pos, height_lu/2)
                        )
                        tube_inner = bpy.context.active_object
                        
                        # Boolean difference
                        modifier = tube_outer.modifiers.new(name="Boolean", type='BOOLEAN')
                        modifier.operation = 'DIFFERENCE'
                        modifier.object = tube_inner
                        
                        bpy.context.view_layer.objects.active = tube_outer
                        bpy.ops.object.modifier_apply(modifier="Boolean")
                        
                        # Delete inner cylinder
                        bpy.data.objects.remove(tube_inner, do_unlink=True)
                        
                        tube_outer.name = f"BottomTube_{x}_{y}"
                        top_elements.append(tube_outer)
                else:
                    # Create hollow tube
                    bpy.ops.mesh.primitive_cylinder_add(
                        radius=TUBE_OUTER_DIAMETER/2,
                        depth=STUD_HEIGHT,
                        vertices=16,
                        location=(x_pos, y_pos, z_pos + STUD_HEIGHT/2)
                    )
                    tube_outer = bpy.context.active_object
                    tube_outer.name = f"Tube_{x}_{y}"
                    
                    # Create inner hole for tube
                    bpy.ops.mesh.primitive_cylinder_add(
                        radius=TUBE_INNER_DIAMETER/2,
                        depth=STUD_HEIGHT + 0.1,
                        vertices=16,
                        location=(x_pos, y_pos, z_pos + STUD_HEIGHT/2)
                    )
                    tube_inner = bpy.context.active_object
                    tube_inner.name = f"TubeInner_{x}_{y}"
                    
                    # Boolean difference
                    modifier = tube_outer.modifiers.new(name="Boolean", type='BOOLEAN')
                    modifier.operation = 'DIFFERENCE'
                    modifier.object = tube_inner
                    
                    bpy.context.view_layer.objects.active = tube_outer
                    bpy.ops.object.modifier_apply(modifier="Boolean")
                    
                    # Delete inner cylinder
                    bpy.data.objects.remove(tube_inner, do_unlink=True)
                    
                    top_elements.append(tube_outer)
                    tube_positions.append({
                        "id": f"Tube_{x}_{y}",
                        "position": [x_pos, y_pos, z_pos]
                    })
        
        return top_elements, stud_positions, tube_positions, None
    
    def create_tube(self, position, name, height):
        """Create a single tube for bottom connection"""
        # Outer cylinder
        bpy.ops.mesh.primitive_cylinder_add(
            radius=TUBE_OUTER_DIAMETER/2,
            depth=height - WALL_THICKNESS,
            vertices=16,
            location=(position[0], position[1], (height - WALL_THICKNESS)/2)
        )
        outer = bpy.context.active_object
        
        # Inner cylinder (hollow)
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
        """Add tubes inside the hollow interior - under studs only"""
        tubes = []
        tube_positions = []
        
        height_lu = height * BRICK_HEIGHT
        
        # Add tubes under both studs
        for y in range(width):
            # Create bottom holes for tube visibility
            # Front tube
            x_pos_front = 0.5 * LU  # 0.5 LU from front edge
            y_pos = (y + 0.5) * LU
            
            # Create bottom hole for front tube visibility
            bpy.ops.mesh.primitive_cylinder_add(
                radius=TUBE_OUTER_DIAMETER/2 + 0.05,  # Slightly larger than tube for clearance
                depth=WALL_THICKNESS * 2,
                vertices=16,
                location=(x_pos_front, y_pos, WALL_THICKNESS)
            )
            bottom_hole_front = bpy.context.active_object
            bottom_hole_front.name = f"BottomHole_Front_{y}"
            
            # Create tube under front stud
            tube_front = self.create_tube((x_pos_front, y_pos, 0), f"Tube_Front_{y}", height_lu)
            tubes.append(tube_front)
            tube_positions.append({
                "id": f"Tube_Front_{y}",
                "position": [x_pos_front, y_pos, 0]
            })
            
            # Return the tubes and bottom hole
            return tubes, tube_positions, bottom_hole_front
        
        return tubes, tube_positions, None
    
    def create_inverted_slope(self, name, width, length, height):
        """Create a complete inverted slope element"""
        # Clear scene
        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.object.delete()
        
        # Create the main body
        body = self.create_inverted_slope_body(width, length, height)
        
        # Add studs and tubes on top, and tubes underneath
        top_elements, stud_positions, tube_positions, bottom_hole = self.add_studs_and_tubes(width, length, height)
        
        # Create hole in the bottom for tube visibility
        if bottom_hole:
            # Boolean difference to create hole in bottom
            modifier = body.modifiers.new(name="BottomHole", type='BOOLEAN')
            modifier.operation = 'DIFFERENCE'
            modifier.object = bottom_hole
            
            bpy.context.view_layer.objects.active = body
            bpy.ops.object.modifier_apply(modifier="BottomHole")
            
            # Delete the bottom hole object
            bpy.data.objects.remove(bottom_hole, do_unlink=True)
        
        # Join all parts
        bpy.ops.object.select_all(action='DESELECT')
        body.select_set(True)
        for element in top_elements:
            element.select_set(True)
        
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
                "height": height * BRICK_HEIGHT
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
            "category": "inverted_slope",
            "subcategory": "45_degree",
            "color_slots": ["primary"],
            "physics": {
                "mass": round(width * length * height * 2.3, 2),
                "center_of_mass": [length/2, width/2, (height * BRICK_HEIGHT)/2]
            }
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
    
    def generate_all_inverted_slopes(self):
        """Generate all inverted slope variations"""
        for variation in self.inverted_slope_variations:
            name = variation["name"]
            width = variation["width"]
            length = variation["length"]
            height = variation["height"]
            
            print(f"\nCreating {name}...")
            
            # Create the inverted slope
            element, metadata = self.create_inverted_slope(name, width, length, height)
            
            # Save the element
            self.save_element(element, metadata, name)
        
        print("\nAll inverted slopes created successfully!")


# Main execution
if __name__ == "__main__":
    generator = InvertedSlopeGenerator()
    generator.generate_all_inverted_slopes()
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

class WedgeGenerator:
    def __init__(self, output_dir=None):
        """Initialize the Wedge Generator"""
        if output_dir is None:
            self.output_dir = os.path.join(os.getcwd(), "LEGO_Assets", "Phase_03_Slopes", "Wedges")
        else:
            self.output_dir = output_dir
            
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Define all wedge variations
        self.wedge_variations = [
            {"name": "wedge_2x2_left", "width": 2, "length": 2, "height": 1},
            {"name": "wedge_2x2_right", "width": 2, "length": 2, "height": 1},
            {"name": "wedge_3x3_left", "width": 3, "length": 3, "height": 1},
            {"name": "wedge_3x3_right", "width": 3, "length": 3, "height": 1},
            {"name": "wedge_4x4", "width": 4, "length": 4, "height": 1},
        ]
    
    def create_wedge_body(self, width, length, height, wedge_type="left"):
        """Create the main wedge body geometry with proper hollow interior"""
        # Calculate dimensions
        width_lu = width * LU
        length_lu = length * LU
        height_lu = height * BRICK_HEIGHT
        
        # Create a base cube for the wedge
        bpy.ops.mesh.primitive_cube_add(
            size=1.0,
            location=(length_lu/2, width_lu/2, height_lu/2),
            scale=(length_lu, width_lu, height_lu)
        )
        wedge = bpy.context.active_object
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        
        # Set up the cutting plane based on wedge type
        if wedge_type == "left":
            # For left wedge, create a custom mesh to get correct cut
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
            cutter = bpy.context.active_object
            
            # Switch to edit mode to manipulate the mesh directly
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.mesh.delete(type='ONLY_FACE')  # Delete all faces
            
            # Create a diagonal cutting plane (triangular face)
            bm = bmesh.from_edit_mesh(cutter.data)
            
            # Create vertices for the cutting plane
            v1 = bm.verts.new((0, 0, -height_lu))
            v2 = bm.verts.new((length_lu*2, 0, -height_lu))
            v3 = bm.verts.new((length_lu*2, width_lu*2, -height_lu))
            v4 = bm.verts.new((0, width_lu*2, -height_lu))
            
            v5 = bm.verts.new((length_lu*2, width_lu*2, height_lu*2))  # Top of diagonal
            
            # Create faces for the cutting plane
            bm.faces.new([v1, v2, v3, v4])  # Bottom face
            bm.faces.new([v2, v3, v5])  # Diagonal face 1
            bm.faces.new([v3, v4, v5])  # Diagonal face 2
            bm.faces.new([v4, v1, v5])  # Diagonal face 3
            bm.faces.new([v1, v2, v5])  # Diagonal face 4
            
            # Update the mesh
            bmesh.update_edit_mesh(cutter.data)
            bpy.ops.object.mode_set(mode='OBJECT')
            
        elif wedge_type == "right":
            # For right wedge, create a custom mesh to get correct cut
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
            cutter = bpy.context.active_object
            
            # Switch to edit mode to manipulate the mesh directly
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.mesh.delete(type='ONLY_FACE')  # Delete all faces
            
            # Create a diagonal cutting plane (triangular face)
            bm = bmesh.from_edit_mesh(cutter.data)
            
            # Create vertices for the cutting plane
            v1 = bm.verts.new((0, 0, -height_lu))
            v2 = bm.verts.new((length_lu*2, 0, -height_lu))
            v3 = bm.verts.new((length_lu*2, width_lu*2, -height_lu))
            v4 = bm.verts.new((0, width_lu*2, -height_lu))
            
            v5 = bm.verts.new((0, 0, height_lu*2))  # Top of diagonal
            
            # Create faces for the cutting plane
            bm.faces.new([v1, v2, v3, v4])  # Bottom face
            bm.faces.new([v2, v3, v5])  # Diagonal face 1
            bm.faces.new([v3, v4, v5])  # Diagonal face 2
            bm.faces.new([v4, v1, v5])  # Diagonal face 3
            bm.faces.new([v1, v2, v5])  # Diagonal face 4
            
            # Update the mesh
            bmesh.update_edit_mesh(cutter.data)
            bpy.ops.object.mode_set(mode='OBJECT')
            
        else:  # "center" for 4x4 wedge
            # For center wedge, create a custom pyramid-like shape
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
            cutter = bpy.context.active_object
            
            # Switch to edit mode to manipulate the mesh directly
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.mesh.delete(type='ONLY_FACE')  # Delete all faces
            
            # Create a diagonal cutting plane (triangular face)
            bm = bmesh.from_edit_mesh(cutter.data)
            
            # Create vertices for the cutting plane
            v1 = bm.verts.new((0, 0, -height_lu))
            v2 = bm.verts.new((length_lu*2, 0, -height_lu))
            v3 = bm.verts.new((length_lu*2, width_lu*2, -height_lu))
            v4 = bm.verts.new((0, width_lu*2, -height_lu))
            
            v5 = bm.verts.new((length_lu, 0, height_lu*2))  # Top of diagonal
            
            # Create faces for the cutting plane
            bm.faces.new([v1, v2, v3, v4])  # Bottom face
            bm.faces.new([v1, v2, v5])  # Front diagonal
            bm.faces.new([v2, v3, v5])  # Right diagonal
            bm.faces.new([v3, v4, v5])  # Back diagonal
            bm.faces.new([v4, v1, v5])  # Left diagonal
            
            # Update the mesh
            bmesh.update_edit_mesh(cutter.data)
            bpy.ops.object.mode_set(mode='OBJECT')
        
        # Position the cutter for the right wedge shape
        if wedge_type == "left":
            cutter.location = (length_lu, 0, height_lu/2)
        elif wedge_type == "right":
            cutter.location = (0, 0, height_lu/2)
        else:  # "center"
            cutter.location = (0, 0, height_lu/2)
        
        # Apply Boolean operation to cut the wedge
        bpy.context.view_layer.objects.active = wedge
        boolean_mod = wedge.modifiers.new(name="Diagonal_Cut", type='BOOLEAN')
        boolean_mod.operation = 'DIFFERENCE'
        boolean_mod.object = cutter
        bpy.ops.object.modifier_apply(modifier="Diagonal_Cut")
        
        # Remove the cutter
        bpy.data.objects.remove(cutter, do_unlink=True)
        
        # Create the hollow interior
        # Create a slightly smaller version of the wedge
        bpy.ops.mesh.primitive_cube_add(
            size=1.0,
            location=(length_lu/2, width_lu/2, height_lu/2),
            scale=(length_lu - 2*WALL_THICKNESS, width_lu - 2*WALL_THICKNESS, height_lu - 2*WALL_THICKNESS)
        )
        inner_cube = bpy.context.active_object
        
        # Apply same diagonal cut to inner cube
        if wedge_type == "left":
            # Create cutting plane for inner cube
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
            inner_cutter = bpy.context.active_object
            
            # Set up inner cutter just like the outer one
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.mesh.delete(type='ONLY_FACE')
            
            bm = bmesh.from_edit_mesh(inner_cutter.data)
            v1 = bm.verts.new((0, 0, -height_lu))
            v2 = bm.verts.new((length_lu*2, 0, -height_lu))
            v3 = bm.verts.new((length_lu*2, width_lu*2, -height_lu))
            v4 = bm.verts.new((0, width_lu*2, -height_lu))
            
            v5 = bm.verts.new((length_lu*2, width_lu*2, height_lu*2))
            
            bm.faces.new([v1, v2, v3, v4])
            bm.faces.new([v2, v3, v5])
            bm.faces.new([v3, v4, v5])
            bm.faces.new([v4, v1, v5])
            bm.faces.new([v1, v2, v5])
            
            bmesh.update_edit_mesh(inner_cutter.data)
            bpy.ops.object.mode_set(mode='OBJECT')
            
            # Position inner cutter
            inner_cutter.location = (length_lu, 0, height_lu/2)
            
            # Cut inner cube
            bpy.context.view_layer.objects.active = inner_cube
            inner_boolean = inner_cube.modifiers.new(name="InnerDiagonal", type='BOOLEAN')
            inner_boolean.operation = 'DIFFERENCE'
            inner_boolean.object = inner_cutter
            bpy.ops.object.modifier_apply(modifier="InnerDiagonal")
            
            # Remove inner cutter
            bpy.data.objects.remove(inner_cutter, do_unlink=True)
        
        elif wedge_type == "right":
            # Repeat similar process for right wedge
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
            inner_cutter = bpy.context.active_object
            
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.mesh.delete(type='ONLY_FACE')
            
            bm = bmesh.from_edit_mesh(inner_cutter.data)
            v1 = bm.verts.new((0, 0, -height_lu))
            v2 = bm.verts.new((length_lu*2, 0, -height_lu))
            v3 = bm.verts.new((length_lu*2, width_lu*2, -height_lu))
            v4 = bm.verts.new((0, width_lu*2, -height_lu))
            
            v5 = bm.verts.new((0, 0, height_lu*2))
            
            bm.faces.new([v1, v2, v3, v4])
            bm.faces.new([v2, v3, v5])
            bm.faces.new([v3, v4, v5])
            bm.faces.new([v4, v1, v5])
            bm.faces.new([v1, v2, v5])
            
            bmesh.update_edit_mesh(inner_cutter.data)
            bpy.ops.object.mode_set(mode='OBJECT')
            
            inner_cutter.location = (0, 0, height_lu/2)
            
            bpy.context.view_layer.objects.active = inner_cube
            inner_boolean = inner_cube.modifiers.new(name="InnerDiagonal", type='BOOLEAN')
            inner_boolean.operation = 'DIFFERENCE'
            inner_boolean.object = inner_cutter
            bpy.ops.object.modifier_apply(modifier="InnerDiagonal")
            
            bpy.data.objects.remove(inner_cutter, do_unlink=True)
        
        else:  # center wedge
            # Create cutting plane for inner cube - center wedge
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
            inner_cutter = bpy.context.active_object
            
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.mesh.delete(type='ONLY_FACE')
            
            bm = bmesh.from_edit_mesh(inner_cutter.data)
            v1 = bm.verts.new((0, 0, -height_lu))
            v2 = bm.verts.new((length_lu*2, 0, -height_lu))
            v3 = bm.verts.new((length_lu*2, width_lu*2, -height_lu))
            v4 = bm.verts.new((0, width_lu*2, -height_lu))
            
            v5 = bm.verts.new((length_lu, 0, height_lu*2))
            
            bm.faces.new([v1, v2, v3, v4])
            bm.faces.new([v1, v2, v5])
            bm.faces.new([v2, v3, v5])
            bm.faces.new([v3, v4, v5])
            bm.faces.new([v4, v1, v5])
            
            bmesh.update_edit_mesh(inner_cutter.data)
            bpy.ops.object.mode_set(mode='OBJECT')
            
            inner_cutter.location = (0, 0, height_lu/2)
            
            bpy.context.view_layer.objects.active = inner_cube
            inner_boolean = inner_cube.modifiers.new(name="InnerDiagonal", type='BOOLEAN')
            inner_boolean.operation = 'DIFFERENCE'
            inner_boolean.object = inner_cutter
            bpy.ops.object.modifier_apply(modifier="InnerDiagonal")
            
            bpy.data.objects.remove(inner_cutter, do_unlink=True)
        
        # Boolean operation to hollow out the wedge
        bpy.context.view_layer.objects.active = wedge
        hollow_modifier = wedge.modifiers.new(name="Hollow", type='BOOLEAN')
        hollow_modifier.operation = 'DIFFERENCE'
        hollow_modifier.object = inner_cube
        bpy.ops.object.modifier_apply(modifier="Hollow")
        
        # Delete the inner object
        bpy.data.objects.remove(inner_cube, do_unlink=True)
        
        # Create hole in the bottom for the tubes
        bpy.ops.mesh.primitive_cube_add(
            location=(length_lu/2, width_lu/2, WALL_THICKNESS/2),
            scale=(length_lu - 2*WALL_THICKNESS, width_lu - 2*WALL_THICKNESS, WALL_THICKNESS)
        )
        bottom_hole = bpy.context.active_object
        
        # Boolean operation to create the hole
        bpy.context.view_layer.objects.active = wedge
        bottom_modifier = wedge.modifiers.new(name="BottomHole", type='BOOLEAN')
        bottom_modifier.operation = 'DIFFERENCE'
        bottom_modifier.object = bottom_hole
        bpy.ops.object.modifier_apply(modifier="BottomHole")
        
        # Delete the bottom hole object
        bpy.data.objects.remove(bottom_hole, do_unlink=True)
        
        # Set origin to bottom-front-left corner
        bpy.context.scene.cursor.location = (0, 0, 0)
        bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
        
        return wedge
        
        # Create mesh
        mesh = bpy.data.meshes.new(name="wedge_body")
        mesh.from_pydata(vertices, [], faces)
        mesh.update()
        
        # Create object
        body = bpy.data.objects.new("wedge_body", mesh)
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
        stud = bpy.context.active_object
        
        # Add LEGO logo on top (simplified)
        bpy.ops.mesh.primitive_cylinder_add(
            radius=STUD_DIAMETER/6,
            depth=0.05,
            vertices=16,
            location=(position[0], position[1], position[2] + STUD_HEIGHT)
        )
        logo = bpy.context.active_object
        
        # Join logo with stud
        bpy.ops.object.select_all(action='DESELECT')
        stud.select_set(True)
        logo.select_set(True)
        bpy.context.view_layer.objects.active = stud
        bpy.ops.object.join()
        
        return stud
    
    def add_studs(self, width, length, height, wedge_type="left"):
        """Add studs on the top surface based on wedge type"""
        studs = []
        stud_positions = []
        
        height_lu = height * BRICK_HEIGHT
        
        # For a 2x2 wedge (left or right), we should have 3 studs:
        # 2 in the back row and 1 in the front row
        if width == 2 and length == 2:
            if wedge_type == "left":
                # Left wedge: 2 studs in back row, 1 in front-left
                stud_positions_coords = [
                    (0.5, 0.5, height_lu),  # Front-left
                    (0.5, 1.5, height_lu),  # Back-left
                    (1.5, 1.5, height_lu)   # Back-right
                ]
            elif wedge_type == "right":
                # Right wedge: 2 studs in back row, 1 in front-right
                stud_positions_coords = [
                    (1.5, 0.5, height_lu),  # Front-right
                    (0.5, 1.5, height_lu),  # Back-left
                    (1.5, 1.5, height_lu)   # Back-right
                ]
        # For a 3x3 wedge (left or right), we should have 6 studs
        elif width == 3 and length == 3:
            if wedge_type == "left":
                # Left wedge: 3 studs in back row, 2 in middle, 1 in front
                stud_positions_coords = [
                    (0.5, 0.5, height_lu),  # Front-left
                    (0.5, 1.5, height_lu),  # Middle-left
                    (1.5, 1.5, height_lu),  # Middle-center
                    (0.5, 2.5, height_lu),  # Back-left
                    (1.5, 2.5, height_lu),  # Back-center
                    (2.5, 2.5, height_lu)   # Back-right
                ]
            elif wedge_type == "right":
                # Right wedge: 3 studs in back row, 2 in middle, 1 in front
                stud_positions_coords = [
                    (2.5, 0.5, height_lu),  # Front-right
                    (1.5, 1.5, height_lu),  # Middle-center
                    (2.5, 1.5, height_lu),  # Middle-right
                    (0.5, 2.5, height_lu),  # Back-left
                    (1.5, 2.5, height_lu),  # Back-center
                    (2.5, 2.5, height_lu)   # Back-right
                ]
        # For a 4x4 wedge (centered), we should have a triangular pattern
        elif width == 4 and length == 4 and wedge_type == "center":
            # 4x4 center wedge: 4 in back row, 3 in row 3, 2 in row 2, 1 in front
            stud_positions_coords = [
                (1.5, 0.5, height_lu),  # Front-center
                (1.5, 1.5, height_lu),  # Row 2, left
                (2.5, 1.5, height_lu),  # Row 2, right
                (0.5, 2.5, height_lu),  # Row 3, left
                (1.5, 2.5, height_lu),  # Row 3, center
                (2.5, 2.5, height_lu),  # Row 3, right
                (0.5, 3.5, height_lu),  # Back row, left
                (1.5, 3.5, height_lu),  # Back row, center-left
                (2.5, 3.5, height_lu),  # Back row, center-right
                (3.5, 3.5, height_lu)   # Back row, right
            ]
        else:
            # For other sizes, use a grid and remove studs based on wedge type
            stud_positions_coords = []
            
            for y in range(width):
                for x in range(length):
                    x_pos = (x + 0.5) * LU
                    y_pos = (y + 0.5) * LU
                    z_pos = height_lu
                    
                    # Determine if this stud position should be included
                    include = False
                    
                    if wedge_type == "left":
                        # Left wedge: include studs where x + y < length
                        if x + y < length:
                            include = True
                    elif wedge_type == "right":
                        # Right wedge: include studs where y < length - x
                        if y < length - x:
                            include = True
                    else:  # "center"
                        # Center wedge: include studs based on distance from center line
                        center_x = (length - 1) / 2
                        if x <= center_x + y and x >= center_x - y:
                            include = True
                    
                    if include:
                        stud_positions_coords.append((x_pos, y_pos, z_pos))
        
        # Create studs at the specified positions
        for i, pos in enumerate(stud_positions_coords):
            stud = self.create_stud(pos)
            stud.name = f"Stud_{i}"
            
            studs.append(stud)
            stud_positions.append({
                "id": f"Stud_{i}",
                "position": list(pos)
            })
        
        return studs, stud_positions
    
    def create_tube(self, position, name, height):
        """Create a single tube for bottom connection with proper length"""
        # Outer cylinder
        tube_height = height - WALL_THICKNESS * 1.2  # Slightly shorter to avoid protruding
        
        bpy.ops.mesh.primitive_cylinder_add(
            radius=TUBE_OUTER_DIAMETER/2,
            depth=tube_height,
            vertices=16,
            location=(position[0], position[1], tube_height/2)  # Position from bottom
        )
        outer = bpy.context.active_object
        
        # Inner cylinder (hollow)
        bpy.ops.mesh.primitive_cylinder_add(
            radius=TUBE_INNER_DIAMETER/2,
            depth=tube_height + 0.1,  # Slightly longer to ensure clean boolean
            vertices=16,
            location=(position[0], position[1], tube_height/2)
        )
        inner = bpy.context.active_object
        
        # Boolean difference
        bpy.context.view_layer.objects.active = outer
        boolean_modifier = outer.modifiers.new(name="Boolean", type='BOOLEAN')
        boolean_modifier.operation = 'DIFFERENCE'
        boolean_modifier.object = inner
        bpy.ops.object.modifier_apply(modifier="Boolean")
        
        # Delete inner cylinder
        bpy.data.objects.remove(inner, do_unlink=True)
        
        outer.name = name
        return outer
    
    def add_tubes(self, width, length, height, wedge_type="left"):
        """Add tubes inside the hollow interior - aligned with studs"""
        tubes = []
        tube_positions = []
        
        height_lu = height * BRICK_HEIGHT
        
        # For a 2x2 wedge (left or right), we need 3 tubes aligned with the studs
        if width == 2 and length == 2:
            if wedge_type == "left":
                # Left wedge: 3 tubes aligned with studs
                tube_positions_coords = [
                    (0.5, 0.5, 0),  # Front-left
                    (0.5, 1.5, 0),  # Back-left
                    (1.5, 1.5, 0)   # Back-right
                ]
            elif wedge_type == "right":
                # Right wedge: 3 tubes aligned with studs
                tube_positions_coords = [
                    (1.5, 0.5, 0),  # Front-right
                    (0.5, 1.5, 0),  # Back-left
                    (1.5, 1.5, 0)   # Back-right
                ]
        # For a 3x3 wedge (left or right), we need 6 tubes
        elif width == 3 and length == 3:
            if wedge_type == "left":
                # Left wedge: 6 tubes aligned with studs
                tube_positions_coords = [
                    (0.5, 0.5, 0),  # Front-left
                    (0.5, 1.5, 0),  # Middle-left
                    (1.5, 1.5, 0),  # Middle-center
                    (0.5, 2.5, 0),  # Back-left
                    (1.5, 2.5, 0),  # Back-center
                    (2.5, 2.5, 0)   # Back-right
                ]
            elif wedge_type == "right":
                # Right wedge: 6 tubes aligned with studs
                tube_positions_coords = [
                    (2.5, 0.5, 0),  # Front-right
                    (1.5, 1.5, 0),  # Middle-center
                    (2.5, 1.5, 0),  # Middle-right
                    (0.5, 2.5, 0),  # Back-left
                    (1.5, 2.5, 0),  # Back-center
                    (2.5, 2.5, 0)   # Back-right
                ]
        # For a 4x4 wedge (centered), we need tubes in triangular pattern
        elif width == 4 and length == 4 and wedge_type == "center":
            # 4x4 center wedge: tubes aligned with studs
            tube_positions_coords = [
                (1.5, 0.5, 0),  # Front-center
                (1.5, 1.5, 0),  # Row 2, left
                (2.5, 1.5, 0),  # Row 2, right
                (0.5, 2.5, 0),  # Row 3, left
                (1.5, 2.5, 0),  # Row 3, center
                (2.5, 2.5, 0),  # Row 3, right
                (0.5, 3.5, 0),  # Back row, left
                (1.5, 3.5, 0),  # Back row, center-left
                (2.5, 3.5, 0),  # Back row, center-right
                (3.5, 3.5, 0)   # Back row, right
            ]
        else:
            # For other sizes, use the same approach as for studs
            tube_positions_coords = []
            
            for y in range(width):
                for x in range(length):
                    x_pos = (x + 0.5) * LU
                    y_pos = (y + 0.5) * LU
                    z_pos = 0
                    
                    # Determine if this tube position should be included (same logic as studs)
                    include = False
                    
                    if wedge_type == "left":
                        # Left wedge: include tubes where x + y < length
                        if x + y < length:
                            include = True
                    elif wedge_type == "right":
                        # Right wedge: include tubes where y < length - x
                        if y < length - x:
                            include = True
                    else:  # "center"
                        # Center wedge: include tubes based on distance from center line
                        center_x = (length - 1) / 2
                        if x <= center_x + y and x >= center_x - y:
                            include = True
                    
                    if include:
                        tube_positions_coords.append((x_pos, y_pos, z_pos))
        
        # Create tubes at the specified positions
        for i, pos in enumerate(tube_positions_coords):
            tube = self.create_tube(pos, f"Tube_{i}", height_lu)
            tubes.append(tube)
            tube_positions.append({
                "id": f"Tube_{i}",
                "position": list(pos)
            })
        
        return tubes, tube_positions
    
    def create_wedge(self, name, width, length, height):
        """Create a complete wedge element"""
        # Determine wedge type from name
        if "left" in name:
            wedge_type = "left"
        elif "right" in name:
            wedge_type = "right"
        else:
            wedge_type = "center"  # For 4x4 wedge
        
        # Clear scene
        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.object.delete()
        
        # Create the main body
        body = self.create_wedge_body(width, length, height, wedge_type)
        
        # Add studs
        studs, stud_positions = self.add_studs(width, length, height, wedge_type)
        
        # Add tubes
        tubes, tube_positions = self.add_tubes(width, length, height, wedge_type)
        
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
            "category": "wedge",
            "subcategory": wedge_type,
            "color_slots": ["primary"],
            "physics": {
                "mass": round(width * length * height * 1.8, 2),  # Adjusted for wedge shape
                "center_of_mass": [length/2, width/2, (height * BRICK_HEIGHT)/2.5]  # Adjusted for wedge shape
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
    
    def generate_all_wedges(self):
        """Generate all wedge variations"""
        for variation in self.wedge_variations:
            name = variation["name"]
            width = variation["width"]
            length = variation["length"]
            height = variation["height"]
            
            print(f"\nCreating {name}...")
            
            # Create the wedge
            element, metadata = self.create_wedge(name, width, length, height)
            
            # Save the element
            self.save_element(element, metadata, name)
        
        print("\nAll wedges created successfully!")


# Main execution
if __name__ == "__main__":
    generator = WedgeGenerator()
    generator.generate_all_wedges()
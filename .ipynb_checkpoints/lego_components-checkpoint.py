import bpy
from lego_constants import *

def create_stud(position, name):
    """Create a single LEGO stud"""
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

def create_tube(position, name):
    """Create underside tube"""
    # Outer cylinder
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32,
        radius=TUBE_OUTER_DIAMETER/2,
        depth=BRICK_HEIGHT - WALL_THICKNESS,
        location=(position[0], position[1], (BRICK_HEIGHT - WALL_THICKNESS)/2)
    )
    outer = bpy.context.active_object
    
    # Inner cylinder (hollow)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32,
        radius=TUBE_INNER_DIAMETER/2,
        depth=BRICK_HEIGHT,
        location=(position[0], position[1], (BRICK_HEIGHT)/2)
    )
    inner = bpy.context.active_object
    
    # Boolean modifier to create hollow tube
    bool_mod = outer.modifiers.new(name="hollow", type='BOOLEAN')
    bool_mod.operation = 'DIFFERENCE'
    bool_mod.object = inner
    
    # Apply the modifier
    bpy.context.view_layer.objects.active = outer
    bpy.ops.object.modifier_apply(modifier=bool_mod.name)
    
    # Delete inner cylinder
    bpy.ops.object.select_all(action='DESELECT')
    inner.select_set(True)
    bpy.ops.object.delete()
    
    outer.name = name
    return outer
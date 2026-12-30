# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 ed3n
"""Every sidebar panel draws, with only existing properties, operators and icons."""

import unittest

import bpy

from cs_weapon import utils
from cs_weapon.library import registry
from cs_weapon.ui import panels
from panel_probe import draw


class PanelTest(unittest.TestCase):
    def setUp(self):
        for obj in list(bpy.data.objects):
            bpy.data.objects.remove(obj)
        registry.refresh(bpy.context)
        self.state = bpy.context.window_manager.cs_weapon
        self.state.search = ""

    def test_all_panels(self):
        for grid in (True, False):
            self.state.grid = grid
            draw(panels.CSWEAPON_PT_library)
        self.assertEqual(draw(panels.CSWEAPON_PT_active), [])
        for i in range(len(self.state.items)):
            self.state.index = i
            with self.subTest(self.state.items[i].name):
                self.assertIn(("operator", "cs_weapon.spawn"), draw(panels.CSWEAPON_PT_placement))
                self.assertEqual(bpy.ops.cs_weapon.spawn(), {"FINISHED"})
                shown = draw(panels.CSWEAPON_PT_active)
                self.assertEqual(shown[-1], ("operator", "cs_weapon.delete"))
                for effect in ("RAIN", "FROST", "NONE"):
                    bpy.context.active_object.cs_weapon.special_shader = effect
                    draw(panels.CSWEAPON_PT_active)

    def test_show_in_library(self):
        self.state.index = len(self.state.items) - 1
        wanted = self.state.items[self.state.index].skin_id
        bpy.ops.cs_weapon.spawn()
        self.state.index = 0
        self.assertEqual(bpy.ops.cs_weapon.select_in_library(), {"FINISHED"})
        self.assertEqual(self.state.items[self.state.index].skin_id, wanted)

    def test_delete_keeps_other_objects(self):
        self.assertEqual(bpy.ops.cs_weapon.spawn(), {"FINISHED"})
        weapon = bpy.context.active_object
        weapon.location = (1, 2, 3)
        weapon.cs_weapon.nametag = "x"
        other = bpy.data.objects.new("Charm", None)
        bpy.context.collection.objects.link(other)
        other.parent = weapon
        bpy.context.view_layer.update()
        place = other.matrix_world.copy()
        self.assertEqual(bpy.ops.cs_weapon.delete(), {"FINISHED"})
        bpy.context.view_layer.update()
        self.assertEqual(list(bpy.context.scene.objects), [other])
        self.assertEqual(other.matrix_world, place)
        self.assertIsNone(utils.active_weapon(bpy.context))


if __name__ == "__main__":
    unittest.main()

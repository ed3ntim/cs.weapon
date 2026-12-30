# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 ed3n
"""3D Viewport sidebar panels (tab "cs.weapon"): Library, Placement, Active
Weapon with its sticker slots and the sticker picker."""

import bpy

from .. import utils
from ..kit import ui
from ..library import catalog as C
from ..library import registry, sticker_registry, wear

TAB = "cs.weapon"


class _Panel:
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = TAB


def _draw_grid(layout, state):
    """Skins of the filtered list as icon buttons, one page at a time."""
    from .. import properties as P
    catalog = registry.get_catalog()
    pages = max(1, -(-len(state.items) // P.GRID_PAGE))
    page = min(state.grid_page, pages - 1)
    first = page * P.GRID_PAGE
    grid = layout.grid_flow(row_major=True, columns=P.GRID_COLUMNS, even_columns=True, even_rows=True,
                            align=True)
    for i in range(first, min(first + P.GRID_PAGE, len(state.items))):
        item = state.items[i]
        icon_id = registry.preview_icon(catalog.get_skin(item.skin_id))
        cell = grid.column(align=True)
        box = cell.box()
        if icon_id:
            box.template_icon(icon_value=icon_id, scale=4.0)
        else:
            box.label(text="", icon="ERROR" if item.has_missing else "MOD_ARRAY")
        name = item.name.split(" | ", 1)[-1]
        op = cell.operator("cs_weapon.pick_skin", text=name, depress=(i == state.index))
        op.index = i
    row = layout.row(align=True)
    sub = row.row(align=True)
    sub.enabled = page > 0
    sub.operator("cs_weapon.grid_page", text="", icon="TRIA_LEFT").step = -1
    row.label(text=f"Page {page + 1} / {pages}")
    sub = row.row(align=True)
    sub.enabled = page < pages - 1
    sub.operator("cs_weapon.grid_page", text="", icon="TRIA_RIGHT").step = 1


def _draw_pattern(layout, props, randomize=False):
    col = layout.column(align=True)
    row = col.row(align=True)
    row.prop(props, "seed")
    if randomize:
        row.operator("cs_weapon.random_seed", text="", icon="FILE_REFRESH")
    row = col.split(factor=0.85, align=True)
    row.prop(props, "wear")
    row.label(text=wear.tier(props.wear)[0])


class CSWEAPON_PT_library(_Panel, bpy.types.Panel):
    bl_label = "Library"
    bl_idname = "CSWEAPON_PT_library"

    def draw(self, context):
        layout = self.layout
        state = context.window_manager.cs_weapon
        catalog = registry.get_catalog()
        row = layout.row(align=True)
        row.prop(state, "inspect_link", text="", icon="LINKED", placeholder="Inspect link")
        sub = row.row(align=True)
        sub.enabled = bool(state.inspect_link.strip())
        sub.operator("cs_weapon.import_inspect", text="Spawn", icon="IMPORT").link = state.inspect_link
        row = layout.row(align=True)
        row.prop(state, "search", text="", icon="VIEWZOOM")
        row.prop(state, "grid", text="", icon="IMGDISPLAY" if not state.grid else "LONGDISPLAY")
        row.operator("cs_weapon.refresh_library", text="", icon="FILE_REFRESH")
        if not catalog.skins:
            ui.empty(layout, "skins", utils.ADDON_ID)
            return
        row = layout.row(align=True)
        row.prop(state, "filter_type", text="")
        row.prop(state, "filter_weapon", text="")
        layout.prop(state, "filter_style", text="")
        if state.grid:
            _draw_grid(layout, state)
        else:
            layout.template_list("CSWEAPON_UL_library", "", state, "items", state, "index", rows=6)
        ui.count(layout, len(state.items), registry.match_count(), "skins")

        skin = registry.selected_skin(context)
        if skin is not None:
            kit = skin.paint_kit
            missing = skin.missing_files()
            ui.info(layout, "cs_weapon_preview", skin.name, (
                ("Default finish" if skin.is_vanilla else kit.style_name, "MOD_ARRAY"),
                ("" if skin.is_vanilla else f"Float {kit.wear_min:.2f} - {kit.wear_max:.2f}", "INFO"),
                (f"{len(missing)} file(s) missing" if missing else "", "ERROR"),
            ), registry.preview_icon(skin))


class CSWEAPON_PT_placement(_Panel, bpy.types.Panel):
    bl_label = "Placement"
    bl_idname = "CSWEAPON_PT_placement"

    @classmethod
    def poll(cls, context):
        return registry.selected_skin(context) is not None

    def draw(self, context):
        layout = self.layout
        state = context.window_manager.cs_weapon
        skin = registry.selected_skin(context)
        if not skin.is_vanilla:
            _draw_pattern(layout, state)
        if skin.weapon.is_glove:
            layout.row(align=True).prop(state, "hand", expand=True)
        if skin.weapon.rig:
            layout.prop(state, "rigged")
        ui.primary(layout, "cs_weapon.spawn", "Spawn at Cursor", "PIVOT_CURSOR")
        layout.operator("cs_weapon.apply_skin", icon="BRUSH_DATA")


class CSWEAPON_PT_active(_Panel, bpy.types.Panel):
    bl_label = "Active Weapon"
    bl_idname = "CSWEAPON_PT_active"

    @classmethod
    def poll(cls, context):
        return utils.active_weapon(context) is not None

    def draw(self, context):
        layout = self.layout
        obj = utils.active_weapon(context)
        skin = registry.get_catalog().get_skin(obj.get(utils.PROP_SKIN, ""))
        ui.head(layout, skin.name if skin else obj.name, "cs_weapon.select_in_library")
        if skin is None:
            layout.label(text="Not in the current library", icon="INFO")
        if skin is None or not skin.is_vanilla:
            _draw_pattern(layout, obj.cs_weapon, randomize=True)
        # no StatTrak, name tag, stickers, charm or bake on gloves
        if skin is None or not skin.weapon.is_glove:
            body = ui.section(layout, "cs_weapon_modules", "StatTrak & Name Tag")
            if body is not None:
                draw_modules(body, obj, skin)
            body = ui.section(layout, "cs_weapon_stickers", "Stickers", closed=True)
            if body is not None:
                draw_stickers(body, context)
            draw_charm(layout, obj)
            body = ui.section(layout, "cs_weapon_material", "Material")
            if body is not None:
                if obj.get("cs_weapon_live_material"):
                    body.operator("cs_weapon.restore_live", icon="LOOP_BACK")
                else:
                    body.operator("cs_weapon.bake", icon="RENDER_STILL")
        body = ui.section(layout, "cs_weapon_special_shader", "Special Shader", closed=True)
        if body is not None:
            draw_special_shader(body, context)
        ui.delete(layout, "cs_weapon.delete", "Delete Weapon")


def draw_modules(layout, obj, skin):
    from ..ops import modules
    props = obj.cs_weapon
    row = layout.row(align=True)
    row.prop(props, "stattrak")
    sub = row.row(align=True)
    sub.enabled = props.stattrak
    sub.prop(props, "stattrak_count", text="")
    if props.stattrak and not (skin and skin.weapon.is_knife):
        layout.prop(props, "stattrak_mode")
    layout.prop(props, "nametag", text="", icon="FONT_DATA", placeholder="Name Tag")
    if not modules.available():
        layout.label(text="Needs an exported library", icon="INFO")


def draw_charm(layout, obj):
    from ..ops import charm_link
    if charm_link.keychain_matrix(obj) is None:
        return
    body = ui.section(layout, "cs_weapon_charm", "Charm", closed=True)
    if body is None:
        return
    row = body.row()
    row.enabled = charm_link.charm_addon_available()
    row.operator("cs_weapon.add_charm", icon="LINKED")
    if not row.enabled:
        body.label(text="Charms need the cs.charm add-on", icon="INFO")


def draw_stickers(layout, context):
    from ..ops import sticker_ops
    obj = utils.active_weapon(context)
    presets = sticker_ops.slot_presets(obj)
    if not presets:
        layout.label(text="This weapon has no sticker slots", icon="INFO")
        return
    layout.prop(obj.cs_weapon, "sticker_mode", expand=True)
    state = context.window_manager.cs_weapon
    picked = sticker_registry.selected_sticker(context) if sticker_registry.is_loaded() else None
    layers = {s for s in presets if s < C.STICKER_SLOTS}  # higher markup slots are only anchors
    for slot in sorted(layers | {s.slot for s in obj.cs_weapon.stickers}):
        item = sticker_ops.entry_for(obj, slot)
        box = layout.box()
        row = box.row(align=True)
        where = ""
        if item is not None and sticker_ops.anchor_of(item) != slot:
            where = f" (at slot {sticker_ops.anchor_of(item) + 1})"
        text = f"{slot + 1}: {item.name if item else 'empty'}{where}"
        icon_id = sticker_registry.preview_icon(sticker_ops.sticker_of(item)) if item else 0
        if icon_id:
            row.label(text=text, icon_value=icon_id)
        else:
            row.label(text=text, icon="IMAGE_DATA" if item else "DOT")
        sub = row.row(align=True)
        sub.enabled = picked is not None
        sub.operator("cs_weapon.put_sticker", text="", icon="IMPORT").slot = slot
        if item is not None:
            for icon, step in (("TRIA_UP", -1), ("TRIA_DOWN", 1)):
                sub = row.row(align=True)
                sub.enabled = 0 <= slot + step < C.STICKER_SLOTS
                op = sub.operator("cs_weapon.move_sticker", text="", icon=icon)
                op.slot, op.step = slot, step
            row.operator("cs_weapon.show_sticker", text="", icon="VIEWZOOM").slot = slot
            row.operator("cs_weapon.remove_sticker", text="", icon="X").slot = slot
            col = box.column(align=True)
            col.prop(item, "wear")
            col.prop(item, "rotation")
            row = col.row(align=True)
            row.prop(item, "offset_x", text="X")
            row.prop(item, "offset_y", text="Y")
            col.prop(item, "size")

    box = layout.box()
    box.label(text="Picker", icon="IMAGE_DATA")
    if not sticker_registry.is_loaded():
        box.label(text=sticker_registry.status_text())
        box.operator("cs_weapon.refresh_stickers", text="Load Sticker Library", icon="FILE_REFRESH")
        return
    box.prop(state, "sticker_search", text="", icon="VIEWZOOM")
    box.prop(state, "sticker_collection", text="")
    box.template_list("CSWEAPON_UL_stickers", "", state, "sticker_items", state, "sticker_index", rows=6)
    row = box.row()
    total, shown = sticker_registry.match_count(), len(state.sticker_items)
    text = f"{total} stickers" + (f" (first {shown})" if shown < total else "")
    row.label(text=text)
    row.operator("cs_weapon.refresh_stickers", text="", icon="FILE_REFRESH")
    if picked is not None:
        icon_id = sticker_registry.preview_icon(picked)
        if icon_id:
            box.template_icon(icon_value=icon_id, scale=4.0)
        box.label(text=f"Picked: {picked.full_name}")


def draw_special_shader(layout, context):
    from ..nodes import special_shader
    props = utils.active_weapon(context).cs_weapon
    layout.prop(props, "special_shader", text="")
    if props.special_shader != special_shader.NONE and not special_shader.available(props.special_shader):
        layout.label(text=f"Library has no {props.special_shader.lower()} texture:", icon="INFO")
        layout.label(text="Update Library in the preferences")
        return
    if props.special_shader == special_shader.FROST:
        col = layout.column(align=True)
        col.prop(props, "frost_amount", slider=True)
        col.prop(props, "frost_melt", slider=True)
    if props.special_shader == special_shader.RAIN:
        col = layout.column(align=True)
        col.prop(props, "rain_wetness", slider=True)
        col.prop(props, "rain_speed")
        row = col.row(align=True)
        row.prop(props, "rain_time", text="Time" if not props.rain_animate else "Offset")
        row.prop(props, "rain_animate", text="", icon="PLAY")


classes = (CSWEAPON_PT_library, CSWEAPON_PT_placement, CSWEAPON_PT_active)

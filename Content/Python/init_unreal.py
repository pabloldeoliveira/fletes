from pathlib import Path
import runpy

import unreal


def load_flete_bosque_on_startup():
    editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    registry = unreal.AssetRegistryHelpers.get_asset_registry()

    def load_when_ready(_delta_time):
        if registry.is_loading_assets():
            return

        unreal.unregister_slate_post_tick_callback(callback)
        world = editor.get_editor_world()
        if world and world.get_path_name() == "/Game/FleteBosque/Lvl_FleteBosque.Lvl_FleteBosque":
            script = Path(unreal.Paths.project_dir()) / "Scripts" / "Flete_Bosque_UE5_V58.py"
            runpy.run_path(str(script))

    callback = unreal.register_slate_post_tick_callback(load_when_ready)


if not unreal.SystemLibrary.is_unattended():
    load_flete_bosque_on_startup()

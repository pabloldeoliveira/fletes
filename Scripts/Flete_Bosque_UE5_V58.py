# -*- coding: utf-8 -*-
"""Unreal Engine 5 Vehicle · Execute with py in the editor Output Log.
Generates /Game/FleteBosque/Lvl_FleteBosque and enables its single-player PIE logic.
Run again after reopening Unreal. Keep this file outside Content.
"""
import builtins
import math
import random
import traceback

import unreal

ROOT = "/Game/FleteBosque"
MAP = ROOT + "/Lvl_FleteBosque"
READY = "FB_Ready"
DETAILS = "FB_DetallesV3"
MAP_POLISH = "FB_TechosYOjosV4"
ROOF = "FB_TechoV4"
HANDS_UPDATE = "FB_ManosTurroV47"
HAND = "FB_ManoV6"
BEER_MODEL = "FB_BotellaV7"
EFFECTS_UPDATE = "FB_EfectosV8"
EFFECT_PART = "FB_PiezaEfectoV8"
EXHAUST_TIP = "FB_SalidaEscapeV8"
BEER_DROP = "FB_GotaBirraV8"
BEER_SPLASH = "FB_CharcoBirraV8"
EXHAUST_SMOKE = "FB_HumoEscapeV8"
SWEAT_DROP = "FB_GotaSudorV8"
BEER_GRIP_HEIGHT = 31
BEER_HELD_SCALE = .78
DRINK_DURATION = 1.15
BEER_SPOTS = ((780, 1800), (5700, 1560), (11850, 3110),
              (17820, 4370), (25400, 1180), (32500, -2710))
BEER_PARTS = {
    "Base": (4, (35, 35, 8), "BirraAmbarOscuro", "Cylinder"),
    "Cuerpo": (26, (33, 33, 44), "BirraAmbar", "Cylinder"),
    "Hombro": (43, (33, 33, 30), "BirraAmbar", "Sphere"),
    "Cuello": (59, (14, 14, 26), "BirraAmbar", "Cylinder"),
    "Tapa": (72.5, (17, 17, 5), "BirraDorado", "Cylinder"),
    "Etiqueta": (30, (34.4, 34.4, 19), "BirraCrema", "Cylinder"),
    "Banda verde": (27, (35, 35, 6), "BirraVerde", "Cylinder"),
}
HOUSES = (
    ("Casa de la cuadrilla", 1000, 2270, "Verde"),
    ("Casa para cargar", 18200, 4840, "Naranja"),
    ("Casa de entrega", 43000, -2220, "Verde"),
)
FACES = (
    ("Turro", 160, 1530, 94, True, "Goma"),
    ("Melenudo", 52, 1900, 89, False, "Madera"),
    ("Rulo", 460, 1860, 89, False, "Oxido"),
)
BLINK = "FB_Parpadeo_"
rng = random.Random(788)
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assets = unreal.EditorAssetLibrary
game = unreal.GameplayStatics
V = unreal.Vector
R = unreal.Rotator
START = (550, 1250)
STATION_X, STATION_Y = 9700, 7240
STATION_PUMPS = (-720, 0, 720)
STATION_WATER = "FB_AguaBidetV41"
TOILET_STREAM = "FB_ChorroInodoroV52"
BATH_SKIN = "FB_PielBanoV53"
BATHROOM_FIXTURES = tuple((STATION_X+cx+side*165, STATION_Y+670, action)
                          for cx in (90, 880) for side, action in
                          ((-1, "usar el inodoro"), (1, "sentarse en el bidet")))
OLD_LANDSCAPE_UPDATE = "FB_LargadaYPaisajeV18"
OLD_LANDSCAPE_PART = "FB_PiezaLargadaYPaisajeV18"
LANDSCAPE_UPDATE = "FB_PaisajeV19"
LANDSCAPE_PART = "FB_PiezaPaisajeV19"
PARKING = (18000, 3800)
DROP = (42700, -3300)
RAIL_X, RAIL_Y = 39700, -3300
RAIL_PART = "FB_PiezaPasoNivelV57"
RAIL_ARM = "FB_BrazoPasoNivelV57"
RAIL_TRAIN = "FB_TrenV57"
RAIL_LIGHT = "FB_LuzPasoNivelV57_"
RAIL_SMOKE = "FB_HumoTrenV58"
RAIL_INTERVAL = 30
ROUTE = [(0, 700), (4300, 700), (8400, 2000), (12200, 3800),
         (18000, 3800), (21600, 3800), (25500, 1900),
         (29300, -1300), (32700, -3300), (35200, -3300)]
BYPASS = ((3050, 700), (3550, 770), (4050, 1150), (4370, 1890), (4700, 3450), (5900, 4840),
          (8300, 5400), (11000, 5630), (13500, 6260), (15100, 6120),
          (16150, 5460), (16850, 4620), (17200, 3800))
TUNNEL_BYPASS_LINK = ((5100, 954), (4720, 1060), (4480, 1340), BYPASS[3])
BYPASS_READY = "FB_DesvioListoV39"
BYPASS_PART = "FB_PiezaDesvioV34"
TRAFFIC_CAR = "FB_AutoTraficoV34"
OLD_WORKSHOP_UPDATE = "FB_TallerPeterV10"
WORKSHOP_UPDATE = "FB_TallerPeterV18"
WORKSHOP_PART = "FB_PiezaTallerPeterV10"
PETER_DIALOGUE = "FB_DialogoPeterV10"
WORKSHOP_X, WORKSHOP_Y = 14800, 4650
PETER_X, PETER_Y = 14210, 4280
PETER_LINE = ("EPETACULAR A A A A A A,\n"
              "PINTANDO POR ACÁ,\n"
              "TE PINTO ESA CAMIONETA A A A A A?")
TRUCK_COLORS = (
    ("Rojo", "RojoF100", "RojoF100Opaco"),
    ("Azul", "PinturaAzul", "PinturaAzulOpaca"),
    ("Verde", "PinturaVerde", "PinturaVerdeOpaca"),
    ("Crema", "PinturaCrema", "PinturaCremaOpaca"),
    ("Negro", "PinturaNegra", "PinturaNegraOpaca"),
)
PAINT_CAN_PREFIX = "FB_TarroPinturaV18_"
PAINT_REACH = 155
MUD_START, MUD_END = 19300, 21300
MUD_Y = 3800
MUD_RIDGES = (19740, 20300, 20900)
OLD_MUD_UPDATE = "FB_BarroV11"
MUD_UPDATE = "FB_BarroV33"
MUD_RIPPLE = "FB_OndaBarroV33"
MUD_SPLASH = "FB_SalpicaduraBarroV33"
STREAM_FLOW = "FB_CorrienteArroyoV33"
MUD_PART = "FB_PiezaBarroV11"
OLD_ROUTE_UPDATE = "FB_PuenteRampaV12"
ROUTE_UPDATE = "FB_PuenteRampaV33"
RAMP_END = 2700
RAMP_HEIGHT = 455
RAMP_WIDTH = 1060
ROUTE_PART = "FB_PiezaPuenteRampaV12"
DESTINATION_BANNER = "FB_FelicitacionesV12"
TRUCK_BODY = "FB_CarroceriaF100V14"
DRIVER_TAG = "FB_ConductorV14"
ROPE_LEFT = "FB_SogaFijaV14"
ROPE_RIGHT = "FB_SogaEngancheV14"
ROPE_HOOK = "FB_SogaGanchoV14"
ROPE_LINK = "FB_SogaTramoV14"
WHEEL_TAG = "FB_RuedaF100V13"
FRONT_WHEEL_TAG = "FB_RuedaDelanteraF100V13"
WHEEL_RADIUS = 39
TUNNEL_APPROACH, TUNNEL_DEPARTURE = ROUTE[2:4]
TUNNEL_YAW = math.atan2(TUNNEL_DEPARTURE[1]-TUNNEL_APPROACH[1],
                        TUNNEL_DEPARTURE[0]-TUNNEL_APPROACH[0])
TUNNEL_WEST, TUNNEL_EAST, TUNNEL_SOUTH = -2900, 1050, -1450


def tunnel_point(along, across, height=0):
    c, s = math.cos(TUNNEL_YAW), math.sin(TUNNEL_YAW)
    station = 2900 + along
    return (TUNNEL_APPROACH[0]+station*c-across*s,
            TUNNEL_APPROACH[1]+station*s+across*c, height)


# Puntos de la curva exterior entre el portal y la subida existente.
HIGHWAY = (tunnel_point(0, TUNNEL_SOUTH)[:2], tunnel_point(0, -1950)[:2],
           tunnel_point(250, -2400)[:2], tunnel_point(760, -2670)[:2],
           tunnel_point(1450, -2770)[:2], (15500, 2350),
           (19790, -1362.5), (20700, -2150), (28200, -2150),
           (28742.5, -2578.75), (30757.5, -4171.25), (31300, -4600),
           (31900, -2855))
CHECK_X, CHECK_Y = 24500, -2150
HIGHWAY_HEIGHT = 340
DISTRICT_READY = "FB_BarrioV21"
DISTRICT_PART = "FB_EdificioV21"
TUNNEL_READY = "FB_TunelV28"
TUNNEL_PART = "FB_PiezaTunelV28"
OLD_TUNNEL_TAGS = ("FB_TunelV23", "FB_PiezaTunelV23", "FB_TunelV24", "FB_PiezaTunelV24",
                   "FB_TunelV25", "FB_PiezaTunelV25", "FB_TunelV26", "FB_PiezaTunelV26")
OLD_CHECK_UPDATES = ("FB_ControlV16", "FB_ControlV23", "FB_ControlV24", "FB_ControlV25", "FB_ControlV26", "FB_ControlV27", "FB_ControlV29", "FB_ControlV32", "FB_ControlV36")
CHECK_UPDATE = "FB_ControlV56"
CHECK_GATE = "FB_BarreraMovilV36"
OLD_CHECK_PART = "FB_PiezaControlV15"
CHECK_PART = "FB_PiezaControlV16"
CHECK_OFFICER = "FB_PoliciaV15"
CHECK_TEXT = "FB_TextoControlV15"
CIG_UPDATE = "FB_CigarrilloV17"
CIG_PART = "FB_CigPiezaV17"
CIG_KEYS = ("Papel", "Filtro", "Brasa", "Encendedor", "Tapa", "Llama")
CIG_SMOKE = "FB_HumoBlancoV17"
CIG_LIGHT_TIME = 1.65
CIG_PUFFS = (5, 10, 15, 20)
CARGO_Z = 69
BOARD_RADIUS = 310
BEER_RADIUS = 145
MOUSE_SENSITIVITY = .18
WALK_SPEED = 545.0
RUN_SPEED = 850.0
CROUCH_SPEED = 245.0
CARRY_SPEEDS = {"Heladera": 275.0, "Caja": 385.0, "Valija": 435.0}
PUNCH_PEAK = .13
PUNCH_DURATION = .39
PUNCH_REACH = 145
MESH = {
    shape: unreal.load_asset(f"/Engine/BasicShapes/{shape}.{shape}")
    for shape in ("Cube", "Cylinder", "Sphere", "Cone")
}
attach_rules = (unreal.AttachmentRule.KEEP_WORLD,) * 3

# RGB lineal, paleta mate para luz de tarde.
PALETTE = {
    "BarrioLadrillo": (.39, .155, .096), "BarrioArena": (.57, .45, .31),
    "BarrioGris": (.31, .38, .42), "BarrioBlanco": (.68, .67, .58),
    "BarrioSalvia": (.23, .34, .28), "BarrioVidrio": (.055, .12, .17),
    "PinturaAzul": (.029, .123, .44), "PinturaAzulOpaca": (.018, .065, .24),
    "PinturaVerde": (.063, .32, .12), "PinturaVerdeOpaca": (.035, .17, .065),
    "PinturaCrema": (.72, .62, .39), "PinturaCremaOpaca": (.43, .36, .23),
    "PinturaNegra": (.035, .039, .045), "PinturaNegraOpaca": (.015, .018, .021),
    "BarroHumedoV33": (.075, .038, .018), "ReflejoBarroV33": (.21, .125, .061),
    "ArroyoProfundoV33": (.024, .126, .135), "EspumaArroyoV33": (.29, .55, .54),
    "Barro": (.108, .052, .024), "BarroHundido": (.063, .030, .016),
    "AguaTurbia": (.129, .087, .045),
    "AguaArroyo": (.038, .24, .31), "CorrienteArroyo": (.073, .36, .43),
    "VidrioClaroF100": (.59, .77, .81), "SogaF100": (.53, .27, .07),
    "CromoF100": (.59, .64, .69), "VidrioF100": (.055, .102, .13),
    "BrilloVidrioF100": (.105, .17, .21), "FaroF100": (.83, .79, .63),
    "FrenoF100": (.43, .014, .008), "BandaF100": (.031, .034, .036),
    "PlataTrafico": (.47, .51, .55), "ChampanTrafico": (.45, .38, .26),
    "TurquesaTrafico": (.014, .37, .41), "NegroTrafico": (.015, .02, .023),
    "GorraFinalsV51": (.024, .021, .023),
    "ClubCamisetaV47": (.025, .13, .40), "GorraRojaV47": (.52, .019, .028),
    "ClubAzulV43": (.025, .13, .40), "ClubMarfilV43": (.60, .54, .39),
    "TelaTurroV42": (.13, .036, .19), "CanesuTurroV42": (.23, .079, .30),
    "RibeteTurroV42": (.32, .16, .43), "PielTurroV42": (.43, .246, .141),
    "CamperaTurroV40": (.23, .065, .31), "PantalonCuadrillaV40": (.038, .067, .086),
    "CueroCuadrillaV40": (.095, .06, .037),
    "RemeraMelenudoV54": (.072, .22, .12), "PantalonMelenudoV54": (.055, .062, .055),
    "MusculosaRuloV54": (.16, .22, .26), "JeanRuloV54": (.055, .085, .118),
    "PielMelenudoV54": (.37, .201, .104), "PielRuloV54": (.49, .28, .15),
    "PeloMelenudoV54": (.068, .037, .021), "RulosRuloV54": (.31, .092, .032),
    "CocheCelesteV58": (.071, .39, .62), "CocheCremaV58": (.75, .69, .51),
    "CocheTechoV58": (.60, .59, .50), "FaroTrenV58": (4.8, 2.9, .88),
    "LocomotoraAzulV57": (.02, .22, .49), "VagonOxidoV57": (.26, .10, .035),
    "SemaforoRojoV57": (5.0, .015, .01),
    "BarreraRojaV56": (.70, .018, .024), "BarreraBlancaV56": (.87, .87, .83),
    "AguaInodoroV52": (.55, .39, .09), 
    "AguaBidetV41": (.30, .76, .86),
    "LocalCrema": (.65, .57, .42), "LocalRojo": (.49, .026, .055),
    "LocalVidrio": (.023, .09, .12),
    "LocalNeonRosa": (5.2, .045, 1.45), "LocalNeonCian": (.045, 3.1, 4.8),
    "AmarilloSenalTunel": (.88, .60, .035), "NegroSenalTunel": (.016, .014, .01),
    "TunelHormigon": (.24, .235, .205),
    "Asfalto": (.067, .072, .08), "AzulSirena": (.035, .25, .90),
    "RojoSirena": (.86, .022, .018),
    "HumoBlanco": (.91, .91, .91), "BrasaCig": (1, .08, .008),
    "LlamaCig": (1, .32, .015),
    "Pasto": (.077, .116, .034), "Camino": (.245, .132, .066),
    "Huella": (.175, .088, .041), "Pino": (.054, .118, .055),
    "Copa": (.105, .184, .061), "Brote": (.158, .226, .068),
    "Corteza": (.133, .064, .032), "Grava": (.145, .159, .145),
    "Crema": (.66, .47, .24), "Verde": (.086, .236, .176),
    "Madera": (.231, .121, .059), "Techo": (.146, .047, .029),
    "Noche": (.024, .042, .044), "Acero": (.29, .32, .32),
    "RojoF100": (.35, .009, .009), "RojoF100Opaco": (.205, .012, .011),
    "Oxido": (.215, .064, .023), "Goma": (.018, .022, .020),
    "Luz": (.91, .73, .37), "Marfil": (.67, .67, .56),
    "Piel": (.48, .264, .157), "Azul": (.063, .117, .215),
    "Naranja": (.62, .221, .034), "Violeta": (.216, .056, .26),
    "BirraAmbar": (.29, .086, .021), "BirraAmbarOscuro": (.18, .045, .008),
    "BirraCrema": (.96, .81, .48), "BirraVerde": (.023, .23, .10),
    "BirraDorado": (.86, .55, .105),
    "BirraLiquida": (.83, .33, .039), "BirraMojada": (.20, .067, .012),
    "HumoNegro": (.009, .008, .007), "Sudor": (.26, .72, .93),
}
mats = {}


def tag(actor, *names):
    actor.set_editor_property("tags", list(names))
    return actor


def spawn(cls, label, p, rotation=None, folder="Bosque"):
    actor = actors.spawn_actor_from_class(cls, V(*p), rotation or R())
    if not actor:
        raise RuntimeError(f"No se pudo crear {label}.")
    actor.set_actor_label(label)
    actor.set_folder_path("FleteBosque/" + folder)
    return actor


def material(name):
    if name in mats:
        return mats[name]
    directory = ROOT + "/Materiales"
    path = directory + "/M_" + name
    mat = unreal.find_object(None, path + ".M_" + name)
    if mat is None and assets.does_asset_exist(path):
        mat = assets.load_asset(path)
    if mat is None:
        factory = unreal.MaterialFactoryNew()
        mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "M_" + name, directory, unreal.Material, factory
        )
        lib = unreal.MaterialEditingLibrary
        color = lib.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -300, 0)
        color.set_editor_property("constant", unreal.LinearColor(*PALETTE[name], 1))
        if name in ("HumoNegro", "HumoBlanco"):
            mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
            mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
            lib.connect_material_property(color, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
            opacity = lib.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -300, 150)
            opacity.set_editor_property("parameter_name", "Opacidad")
            opacity.set_editor_property("default_value", .6)
            lib.connect_material_property(opacity, "", unreal.MaterialProperty.MP_OPACITY)
        elif name in ("LocalNeonRosa", "LocalNeonCian", "SemaforoRojoV57", "FaroTrenV58"):
            mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
            lib.connect_material_property(color, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        elif name in ("ClubCamisetaV47", "GorraFinalsV51"):
            stamp = lib.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -480, 0)
            print_name = TURRO_PRINT_NAME if name == "ClubCamisetaV47" else HAT_PRINT_NAME
            stamp.set_editor_property("texture", assets.load_asset(ROOT+"/ModelosTurroV44/"+print_name))
            lib.connect_material_property(stamp, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
            rough = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, 150)
            rough.set_editor_property("r", .94)
            lib.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
        elif name == "VidrioClaroF100":
            mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
            mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
            lib.connect_material_property(color, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
            opacity = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, 150)
            opacity.set_editor_property("r", .13)
            lib.connect_material_property(opacity, "", unreal.MaterialProperty.MP_OPACITY)
        else:
            lib.connect_material_property(color, "", unreal.MaterialProperty.MP_BASE_COLOR)
            rough = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, 150)
            wet = ("BirraLiquida", "Sudor", "BarroHumedoV33", "ReflejoBarroV33", "ArroyoProfundoV33")
            matte = ("TelaTurroV42", "CanesuTurroV42", "RibeteTurroV42", "PielTurroV42",
                     "ClubAzulV43", "ClubMarfilV43", "GorraRojaV47",
                     "RemeraMelenudoV54", "MusculosaRuloV54", "PielMelenudoV54", "PielRuloV54")
            rough.set_editor_property("r", .24 if name in wet else (.94 if name in matte else .78))
            lib.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
        if name == "CromoF100":
            rough.set_editor_property("r", .28)
            metal = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, 285)
            metal.set_editor_property("r", .72)
            lib.connect_material_property(metal, "", unreal.MaterialProperty.MP_METALLIC)
        lib.recompile_material(mat)
        assets.save_loaded_asset(mat)
    mats[name] = mat
    return mat


def piece(name, p, size, mat, shape="Cube", *, yaw=0, pitch=0, roll=0,
          solid=False, moving=False, folder="Bosque"):
    actor = spawn(unreal.StaticMeshActor, name, p, R(yaw=yaw, pitch=pitch, roll=roll), folder)
    component = actor.get_editor_property("static_mesh_component")
    component.set_static_mesh(MESH[shape])
    component.set_material(0, material(mat))
    component.set_collision_profile_name("BlockAll" if solid else "NoCollision")
    if moving:
        component.set_mobility(unreal.ComponentMobility.MOVABLE)
    actor.set_actor_scale3d(V(*(value / 100.0 for value in size)))
    return actor


def sign(title, p, scale=45, yaw=0):
    actor = spawn(unreal.TextRenderActor, title, p, R(yaw=yaw), "Carteles")
    text = actor.get_component_by_class(unreal.TextRenderComponent)
    text.set_text(title)
    text.set_world_size(scale)
    text.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
    text.set_text_render_color(unreal.Color(255, 238, 182, 255))
    return actor


def road_segment(a, b):
    x, y = a
    dx, dy = b[0] - x, b[1] - y
    yaw = math.degrees(math.atan2(dy, dx))
    length = math.hypot(dx, dy) + 180
    cx, cy = x + dx / 2, y + dy / 2
    piece("Tierra", (cx, cy, -2), (length, 1150, 8), "Camino",
          yaw=yaw, folder="Camino")
    for offset in (-255, 255):
        angle = math.radians(yaw)
        piece("Huella", (cx - offset * math.sin(angle), cy + offset * math.cos(angle), 2),
              (length - 20, 110, 2), "Huella", yaw=yaw, folder="Camino")


def near_road(x, y, clearance):
    for a, b in zip(ROUTE, ROUTE[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = min(1.0, max(0.0, ((x-a[0])*dx + (y-a[1])*dy) / (dx*dx+dy*dy)))
        if math.hypot(x-a[0]-t*dx, y-a[1]-t*dy) < clearance:
            return True
    return False


def house(title, x, y, trim):
    folder = "Casas"
    piece(title, (x, y, 160), (930, 670, 320), "Madera", solid=True, folder=folder)
    piece("Chimenea", (x+280, y+100, 448), (86, 82, 220), "Grava", folder=folder)
    for xx in (-285, 285):
        piece("Marco", (x+xx, y-339, 187), (154, 12, 128), trim, folder=folder)
        piece("Ventana iluminada", (x+xx, y-348, 187), (112, 7, 82), "Luz", folder=folder)
        piece("Cruce ventana", (x+xx, y-353, 187), (8, 6, 85), "Madera", folder=folder)
    piece("Puerta", (x, y-342, 112), (121, 15, 222), trim, folder=folder)
    piece("Porche", (x, y-435, 13), (520, 200, 26), "Madera", solid=True, folder=folder)
    for delta in (-232, 232):
        piece("Poste porche", (x+delta, y-506, 150), (24, 24, 300), "Madera", folder=folder)
    piece("Alero", (x, y-434, 304), (550, 230, 24), "Techo", folder=folder)


def house_roof(body):
    position = body.get_actor_location()
    x, y = position.x, position.y
    scale = body.get_actor_scale3d()
    half_length, half_width = 50*scale.x, 50*scale.y
    wall_top = position.z + 50*scale.z
    run, rise = half_width + 50, 124
    ridge_z = wall_top + rise
    slope = math.degrees(math.atan2(rise, run))
    panel = math.hypot(run, rise)
    length = 2*(half_length + 65)

    def roof_piece(label, p, size, color, roll=0):
        tag(piece(label, p, size, color, roll=roll, folder="Casas/Techos"), ROOF)

    for side in (-1, 1):
        # Un roll positivo baja el borde +Y: ambos faldones bajan hacia afuera.
        roof_piece("Cubierta inclinada", (x, y+side*run/2, wall_top+rise/2),
                   (length, panel+2, 22), "Techo", roll=side*slope)
        roof_piece("Frente del alero", (x, y+side*run, wall_top-4),
                   (length, 15, 26), "RojoF100Opaco", roll=side*slope)
        # Tablas horizontales que cierran el triángulo bajo la cubierta.
        course_height = rise / 8
        for row in range(8):
            height = (row+.5)*course_height
            width = 2*min(half_width, run*(1-height/rise))
            roof_piece("Tabla de frontón", (x+side*(half_length-4), y, wall_top+height),
                       (17, width, course_height+.5), "Madera")
    roof_piece("Cumbrera", (x, y, ridge_z+5), (length+8, 46, 23), "RojoF100Opaco")


def pad(title, x, y, color):
    piece(title, (x, y, -5), (1600, 1130, 16), "Grava", folder="Camino")
    for side in (-1, 1):
        piece("Marca estacionamiento", (x, y+side*235, 4), (670, 16, 3), color, folder="Camino")


TURRO_MESH_DATA = {
    "TurroBotinV44": (
        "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"
        "Spa+1iiU7V52p0C88MadV9K3A4vWyGDuPdfSa+2KTH/oGRUqEljMK6L7OU7CsOtQcUjd0tr+N4t9Bj+p5Oo0aUttIz5frV3V"
        "dTB3sP54sIlplcJRhTozMNAVz8TtZhxSPmEtcPXSCVueM14nbEQyG07YcR6QdLDmTz7lYMsds9HBRvhBmYPdzGOaJdaCy9HJ"
        "x/zXNF84K7e7+WIiJ888j7hZ5vM8z/EvOuMRP8/7jGcC9xwXjzOzy/tF0cFbpV+vZiQM4taoIIi4DgPBxwxs8UQsCkNLT8PV"
        "JniLDoGbGKYKLtpZALj5azoV3niZY4MiEEAGCB/dBXijh6Rp6axJEIuDm6mOsMHb7XPH3vP/yihMy9CBK9yIN0MTQW51eRXC"
        "FgUGwYsMmuSFo7vJCG7YjqDYYMymdWL57525JK/YLOXiFI28pnpJjVN5/w91AdW5ZznuCmi2zVFatOgK5+q/FHX5N180/2tP"
        "xP6nJpxXdyT9tYUzU0Yu+XRsl4bY3Vi5BMePNY57eZI4A3KqSRX53cVV1LZ00ps3b1q35w/3cQW0p5ofOm74A2UmM+v6/uWX"
        "DbIPhpQ/uMGjtWvLKpeErG92/a41htabJZtSo3vnKCdyjOxwUHIJfy0RvGL4w/H76qfjLdD6Daa3jG+HxZ2Kv6nb4YDqGQpO"
        "f6fvErfZqjy8Od/j2d1t6OM6ij6tAvkPYuWCghzeyP108CeLNJdlVS5y8x5437DKb6Ft7Omms5TWyjSZEBf5G7XZOV0a1OGE"
        "nBalS+nndtnm8AWh3b9+CTAQFesLsNkDiVici/YxwPVUJP97yZlaHRANiagYLL0T8mTDV/6S+qbzlRa78a26IRbRd42OU+cV"
        "RuPxYbf3DH4q8VF/mhbOX3u9PeLhNZuK009Scjt3nfq8Rc7X1jBxJzW7Ofykekigt+iz7vJVr+06Dwv/1ULBbF3fXbEnrDG4"
        "0bJsX8CNb6o1To57Qu6X1i9djCvIbGwY6I2Nij/U0fkNl6D4JtG2dsajvIua4dFfgtLXNKUElUm/bsl+oiIzuFJ+QL28/cql"
        "oKq6BpX+x0+3vhvIzP5+/p4n97dTelTlR6nUBtODSqI1BXX9thQS5Whj9rmeGrXCUKdw6brvNYP+/D19WNuGYz1Vjcc6bpsM"
        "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"
        "heopUYsF/wfkDwd4"
    ),
    "TurroCabezaV44": (
        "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"
        "ZSxl07n97aWHXmpGwqrXqhDTqpDV6udPDzOwENstm/6ccu9l56ui8m92uH/9C2ujbw2MJtaTBuUJfW6JZyvuK4WV8zdlQ8IP"
        "F3hfkVBZd/CnW8tyXcn1sWVXnGrMhhXrLCq2LMW10SoPjARANM8Ii6wYH/fBWL/8YaXlDj7+helyUf0vhL+/1BzQuzgS0kRx"
        "kP5+QrrtrHRbsDRNoic3PVrWO2Itsvw3gOUvaonHUpzpZ1dIkA89PmJ4GOfQFOnuQebSCe+FlhzGoe6+VSnu1U+w+PgU13h1"
        "p2rwkDJs/CG7I9K3Lru6ippNfSMqInJp8Xo9o0KOb/IyMac2XJKy0tuxnfOV/OJlp5ZdWiT6zM5fc8R3Y5Hu41xqV1WDRjxN"
        "V+uzZDxNS6tBMZ5Wlf6ZO552JL1hU7xvoE73hYps64MDO9rq1GX9bpK7omW3lGXgV3NEu9R6z39ubEvt4GqYG59pLO9j0Ybb"
        "vaiuJCNT4ljq485rhg2C8Zn4dT5mbfv+1sz6hxyQ/Hznp7KOHc/5bb0zrbojK2oTNujcIqeumWuBqe14/VwMkAnd1wFZR+cf"
        "cuoDDmFAXv18LiDv8IgG5PU1t/q23p3jDcj3n8sAsqtHBCBr18CtOTUA2fW5ICDbetwA5I37b5E11nBaYyxSH/Bbu9R2fH8G"
        "gcqfHmdBJef+GHKqG48kIEs9owBygcdFQOaNvA3IfM6AHP4MA8gtHucAmSsSbs2rCMi2zzwBucIjCJAFpeHW/MaA/OkZGpD7"
        "Pc5U1MYJScdsrk1QkP6bnNo2jwZGpZ23xRbPceCQSnzmAeuPBm24SkGvsoxqcuCBx51emw8pArLFRz1A5k8B5L7T7oB85NAa"
        "QLb7qA/IwhthcqAZIOslhlTU4jiwAPsPnjaAPf+Ztq33I6HEa/2kTPnE06ByZdwdUDn/ARjV6bwdYFQLEo8D8rK1sYDM9QaQ"
        "jfKsAHld4klAXrsWbs19HpAL8vQBmTfxKCAvfQtaR8zrddnMcxytDEbC8/YmIAjwgjHcFAGK3rio0cUiNYIvCRDQIkAmSaES"
        "UCw7tDE+s5Z0BmgkgvMRAF0qdxnA3XmfUW2oPw9Urb0OBJXkKgNDd8rbAPpz4QE9nT+mCoo213eAOm4UYGuUv1oxim81acNp"
        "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"
        "/x8w4kzs"
    ),
    "TurroJeanV44": (
        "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"
        "Zjpm2ByQrNz+Vyvx+fAztuJ9q/QlKkrMxLFqfdKZggeeMg8KmuV2HokLEvo3MV+/YqBUxawxrPFauavk0BPOtMPrnr4wNxsu"
        "MWwwK1+B2L8/6alIscK2CTtMp/CIM+Inp3Mmf0Ma3wqxep6Ol5z2+aSMVy9j4zQmNrW4+r63q8ePb/lU/M+Vu1+zj+CvjJ7D"
        "vy9QD3kfwU4wEBx6YBliubU6+8UrRRa9z+Oc1wOzjrF+aX2j7buy5kPynfbYR/E3OmLT2iMeE22g5fz+eAFcI1bDIT7jqMh+"
        "6F89/+XXWm54LH+G+cjyovHYY4nnuanL3pcNPHLpiy0RuN91dUIvl+VTk8uY0h4fN90mp/gM4R6HXReyRnewhe7fXv3wfBPH"
        "cdmwZ/KDCeY1usKnRtxYLl2ZiBwIk8pxuN7A21RbZra1vzeCEPp68RcTp1bTrdUReKMfd6L7z56yKBxLkB7RS9dsYht75pYS"
        "4VnFP3oIkmvL3RU/di23TORLQurb0aI71eNc43n3NIbNAncolMYN7DmZ2+d8pyh2H5AkFhPwSnkouPP1aRtp17AjeS/Mc5ix"
        "IeKB1/k+fMpRed+Y15bEsbfOhmRVN9rPtsxeNyk2MCrIo1c6XkxNLm9tVtfmobjgN7XnDxMHeRRf6Ay3PxRVLWu5TjoYbndz"
        "8pTLnSL85MfBG9XCd2uERbA/I/3TRNt3rfHoGN2AlS0TiJN92th3W483lCjBL9yic7ZyNCagJyy2fycU+bI7RvxDnpxmF4T8"
        "GVl6Sn5NzgPDbs5dwdpl5r3frtwdVJPltc09GBwd2+J7JPkfF53RW8jFOjeWde1CauyMbwpmtikt1rzKd0kk8cp4cMPdZ4HN"
        "xFtsF/c+VVrLoz5qyLMuz+MYJ77cokNvddelUcfKox9brRq56+Ku4q0/4J9dbEJEC/SUR0k7Y9buyCsuev4tuNwnz3JD2TK5"
        "z7pJjreMPOy/m46ETw72DYr80BiX6E8lSkukHG+4PzYhI1HnPFG1875ibpvrl4ZUvKyCVS+3cHThpGChcOhfoWsHPx7UF9uX"
        "efz708anTddNnrVWGpOiq/f1JjS9j/uk9LTR3vc5b8CdZCf/7lcdL1m8M0L1m8S65E8OMefZC3Z0+L8y1X2Z1JQXkfei0EvP"
        "bn/b5qHjJmLKkmG5rYrpo0eCoysC5D473NwmnTNYvKXUEnOiWPt1lkYTW51W0joe9dYH+k/v6vmPFktJYppSIbcszReNzGnp"
        "l9kf4yyEho+di/sxuTv+u52EYnh5bJ5Hff+Eht2VsE/Gvqpjkm6DS5cco6b9arAj46Jmzel7tNJFcOpMfYs8z+cifqTXmN/E"
        "0wg6vGGXrMnxdWdDsQ4i0jVGy81VrqZfj3zNfxNbM67dmoh9iy8jTlRl79dR6vJtVuyOO9e9nzuqsGCkPzspq7e84JLa0/Xi"
        "qObggiG1iVCN90UNPJY1Q8WNd9TC9gX8G4NlZzFoji18r2zbcClH33OsRFnecyyiJ+DtUL2yiGqYVK7Ako7Blnph1QnDIRnP"
        "sYc9+94OZRyQf/OQVIi4jsk5X/uo8ym6OTMnJ+YUb1WGb621V7NlQRS6zg9f8yjh3MPeQz4bPeu2lUQUdaqqg4Ika0xtW83l"
        "3nzl5Rn5B5L/QdzCJBsZNPs91geVpxajUQ/+Vqvy8yiQJ9aS6orQWY9jajGuYlmkDoC4p+ZRp2JGryZij1hWBTd6zOUTqeh8"
        "1G103bba2kcJE+hmv90fiqIKxAya5QtVDJqjCvAw8HrPOr/kiCKzv1JVq/zCjzQ+7hRaDEAd3j7qvMu1IotUbtCcGSehisl5"
        "CAq1y0BB+y/QsbxniJfTMtWnut/hRrEGzccLTlz21SYJqmKSg/8q6szQBALzAqS2kLdFamIYfCdBzSqlFmkIZMMCkfIyfLXH"
        "K4qSoy6iQ9BOVUWdBFjq+2qY5GQg7MksX+03GCBwA0B6BEDGQQUWjNg2wLaPVIT2vxvDy7YH2VXdYxaQgcnxB8O87aFvLekD"
        "qPIQSxKtRzV3FCiAQcnK6nVFqAId9SPfPe5sAcOLsXg7NOLj/XaoqWcHrCQ7kH/ssm9tAqxIMBiSEV1P17hqCzx68MCnnVmk"
        "4wAlLxNgfypCD+4EY80LCPqZvtqh74vMCsPhMdQDuk6yATErwBCs5F6RVSEA42h7hoQNaYG68iWg7gao012ecf8N6oau38Xs"
        "xaml6VemncLqatM9kEle9ZIXukVaDB5GVtamO9ulXyWzUYGEf73fyE9+Nei/62hZug454HZu5Nlm/j+cWnvqUk6o11NeMnWD"
        "UFZ3qlbwk4+nBWYcT5Mb/DqbTtKe7bUZ8KNDh8GhNY/O/7ubEgeN37PKyTEd3LHFRefPbkrs2jKzcEvnT28hwV/1Ov/r4y4z"
        "7j6w6dLZ2Br0j6R5lgxd3VJynSPCm/Imsga1ahH5NVVPhBvQ3Ih5D5XKS36JiogijwcH+V0HFPVxV8au8o3uBgenERaDgd/2"
        "wGLwGVQXgp8CZDZygHu0sfnlRb+e9K+dtdnUvZBf7addUnq0MiusG15Aj/7NWOCcs74ZO+0ayb2z9O3LD+73/UYjxAfXhM2m"
        "mjjT/7draPcJr/qB6rDvbVzNxFPrOP8PrDuvlw=="
    ),
    "TurroMangaV44": (
        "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"
        "kW6WS+a3Nh3fqWG2T+PdqmzBG/M9quR2bReUivfVPOex3C3vJr3TorYz59WRhmdmIhle7UWPxfzOVsy7P9j28BSp4aGTYrnI"
        "t+t+purPM3a+/1adtak0tvsjzrShSR+7+xtxayR/wUXK/mcJJ5d/XmE2890Mxqn5OeEJa9dc9tRuOBNzuLLHNEPq5GuRzZU1"
        "JhjXtr113c8LvuqF1SUYm/jMIw7U+qQuDfvDrMXreuBrg6/7Niu4rii1PxRzOHNba75va7Jya7Jrq3mrxd1033sl7u9P1XpL"
        "+dGHVv1e9jzngdeb74VdXe+1TG8Pn+poHV7XvFm0NjMberrbIlUr3Zys/citUenW48bEd1AR9qFK5dFPd1L8m7d9Y2wRK60t"
        "bTzVYvwq5vWrdIX3ocNfzGS8SHniblsh32fV+Z/43qh6Nanf/XtbfHmjfra8UZuQUZuMUZuyUY1YwbrVrSf2Gxzt0/1gL+Tp"
        "9W/D1+6p9TLmeqW9eynF5lmRrxPedNsoF2t377r4+abjtW3uYQfu8PXsT2kLIJYv39p2U7klteBtqpVMX2FdTvWgQ3RVdeQ/"
        "82LiY1NlhYbvnT4VsacxOf/ssgqx+/qtQr1H/B4ExZd3JEWrmaf7nvNSUtpwuexZYH1RUfSdD52dtxtfP72XGzRt98UK8a7K"
        "jfWSDZf/Od1WUxajNbelxzO/cNvVVV0mz83N1Xedohq5mmfYDz2c5WfBWDI9r5foJVXr5dPdOzu1L7NTfUXM5hNvXnx/PLgh"
        "ov73Qrte58HtKQ0yh7oTM5Vb3ykb5XAOgIl30vC5dXLLGyo3D7m0Mfb0yMz9pFGt57h16+cFjY9VO0p8tvVbKCmZ/yvSW3FQ"
        "5rL38OC8rognp7qIuRuNj9g3/71f+WjpjTNSWhbJ6sRyL+rs78M53T3fNFLrbm47Xf9o2O/3OppgZYL0FwMp57cnxMqALrgr"
        "DqqW984vH1QpjwbfquWbFwwqvzXr0SzRRCeBF5gEM9xIhKgg5AAHDYpEnAQ+mDlJViOTROmwkM9jLJ+9dnx81bH5844kJh5P"
        "/Ohs53nyzvFHsuePHXgkvO6Mu/sitXnmAu35ldSUYaPe18NbG/08VKT37hJOFtHfaLyrxCBZFCstOk9HcKG1jsDfasnCMk3a"
        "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"
    ),
    "TurroGorraFinalsV51": (
        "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"
    ),
    "TurroCamisetaV47": (
        "eNrNfAlYTO0bN0Lak6VFNXlRiBZJq0YqSbtUCBk11TDN1CztNQjzWkORtMpLtpKl0qIoWpQW7bt5R9I67Xsz33Nmhupl4s93"
        "Xd93roxz7uf+/Z77vp/7Wc4zZ44xwtsRgUPI7Ni+V2Y7CoPAecvIzJGY80Vyzpzr3HO+HSKgfCcS4YjEGXgRkBg8Cos5AMRz"
        "wb8F4J/wt2IbJA4qNOrgmjPHa5oGL9D4WgaR35hWJmiAccB5uxFA2R5vN6QRVOGJuVOVL9bDIRHMUpQr0oqAcHUrmYbm/kYL"
        "qmyZVjB/HxKBM2oHXkxMky4wxWIILkZ8EO/cKTGXPsLbSBScyE0Tzt+JJeKMloIz+DTpQlMUhkhAGq0H57bT5VZIByzGkUlN"
        "mCbnM0Wh0Sg8q7Bwml/MI5utuRFyhekoFme1FlxsRyMxIKAya/EExBE0ktlCRubrZDbKbFZQUdgE/ldVUN6koHoWODgPMhz8"
        "47FyQGKQRhgnrNUycGmIxh5BoKHLOXOnShaBEms8EqePICCk5rFqF4C8hYI/o3TLvB+E2RFylWvKgUWmSAIC0nbkpO07rWDB"
        "HhQBjbSCgCHT9a2IR44iHQjMgkfTChbqEgkuICKQPHeafJEx0tsTi3PEM0s+Ti/ZjfRAQXUzS0anV6KHdXVFYliVzDj8pqU6"
        "vwUO64bEEVBIvJqSExcLqgFlkIUV1LT6WAcixGKNQ1tBMGMrAg6FcbaCQgLJIA6moqITFoQfp+B0xCuRTaPNohGEVHAOv8P0"
        "LyicD0SrWUxQa5njUM6g56KZF8BFNywR48gCQx/a81l1m7AQEtMQfrpubmiUA7Nv2YBsA3Gebsc3CiuRafm4A6JnQsLYzOYs"
        "ZjEOzGYI0Gt/zCvKOc9b2eTbWOQrOJrNzDMO/BABs7dsX8BiM2WxLZvOBnIXCY0s9oame5gx/Cr4j6FKyorgT1lDTUlGSUmT"
        "+aegpKR0YcGMtl08nXoHCo2cxf3/tG3WAlbbrmEx8UCNhsATrBAeSEcOjSuxcIZfK6ZD/rB1vdjUFixqcU7Uv9e8eWx2XRa7"
        "JGfDf6l9V3Gz6MxYdMtn0P1hA2PZ3DosbmmOaU5AeSChFudg7JxfPzK5WaMWlKcLIUojx93C4Hzts/UdyauLsrPyE9ffl5/o"
        "7WfrQeHjnzFLQv5AnmxUUgZ/Mspsf8Cf0uZFfzjjPOWfslSQNcdYIQkE4C3eZRGHifkOP4cR9sUilvY6VnQXQmOfm64XCs8c"
        "BlFgtIaiaYQhIJ2RrGnACJrt+tmwjSwY7xQM5YzhDGX6zcOCbpjqZjtwYFEwe6XQxzE2UomFFJiB/Gm9d76vVw8LprDZ64WQ"
        "1O/rnUL+tN6/eFlo5anJ52v+/izSDHAg2XBVFlzke/hPLXjIplBnUQhBjYVBEawcEGjkDoQDlH9QuztiiSDtmKdmRNcjbAZ9"
        "VtL0wEd5Z8wIotMN+d/ZzMHgCxm7k8UGpaeu6xEUmI71sGhAwRpvwdluw+3McYYlnsbxo5MovhnDGtRS+kgnBBFN0APDJA7B"
        "YWiAlpigUzgSHUD3swDdxg2shcBoUsamWzM120O92xTriLSCZgokhug6RcNceYrwsyAqUxYwBwQ3BAYsnXEEpi/GTNH8r2Vz"
        "2MsD5rGbTbBpKjBTBFg3jvjE6i+voG54g/+7xtYj4glY1x04EILdYOj9efOob+M8Nn4SmDrn+bqEwjfzT1tj6oFJjMDMvGqg"
        "DKWmFLQw/KpscsfaeNm3+YO5MJ46eyTAYaA6JMCanWWn4mIFbg8ckOaslSvkCXZqEcv8iBaY0RhLoMxgNqwuBuUKmsPh2Cyz"
        "53eevxNg+cjDXOVisQQzkAcmP59NFglOnfPuRjohcUiMAxI/Qydk9dQ5H0hZFOhRYOzGawhyWNRbCH4XcCjQUWwx5CovKzLM"
        "2wrBb7cjX6eKK4I/bLGZbS08dXsynQ3qCIZIrCuSgPOu/TFPNRsKtZMwux299yBd3dBQBkIR33HEyxSJd3knzKHBjwqxRgh2"
        "X54aA2YbGm6GQUcb/PuTDDadPosOOt2+HesFbiaZhDZIaORS0WfmEeviZ4ONoPCPGRFev8toLMyKo+LUWG+BQ7lCuwI24J7q"
        "CAqNIngz+/0RLBY9beSBIh3IBq+fNkuBNRhexsoF4Yj1xHPCvRSeMS9CA8ZupAMS9JKfIX/xIK9mpQLvf7KIuXAGXQgtufiH"
        "KeSz+hdSCOqDrqs5pFDU4hljKTToWBIBGIeBuhGYJnFuWCbZDwZz6GN4MauFjaem7t1YAnOVZ+7khEcSfrehzUVYxLum2uor"
        "sQXKA/vbvHHf80LzMujvf2Yvnc1rNG3wZfH+kbmaS1jtozB177YHh8Dg0cxIsIbqHyUf9BG85Lu2mYb9g27dOTvx7/du2aXf"
        "dbSZFu/l5OvhnyH3cULe/BlyPydkxexIhBdHawWX/QTJ0dqdP0NytPb4su8Gv289FQduqjj18Dds3Japu+yvOLDickDuwOJM"
        "UK4ogjkG7c2pboHlLA6tqVH7GwcB5eSEQeLxe3++6AJp9AtE+36FKPoXiPb/ClHj8hl3PszpGNxymCAxP0ev3qYiOmONz8ec"
        "zpDfLPnNbnRO9LuxyAKLJ/wpbY4oy1X578f62QcicbHvvPwK/INRCDsL6+8PQXfFZtzt88+0lWOPbpwVxrE7LxWfDcaxLxvP"
        "Aptl2Dk5K4yjkamzwjgaSWPD1k61jxHGBYlDsdY2HIYbOYnvhin2PDp7jvlJsLLBcGq7hY37gxQr40z6axnWA//+hHvFd3GZ"
        "spRj222dDcWx6fCzoTi23H3OqFmyq3k2FEcLl0nOguJoIUGS1TCWLNTSqbstlMO0+fB3272UTW82ter6Rv+no6i8FIubvSEu"
        "PJ2b7fnvZhZWasZUDfUd0Mz6CFe33QiMM/KXZthns3P80uQ6PDvHL82rWtLfcyC8/jdfSLNz/JIvObNz/JIvvLAZ39EJT8XD"
        "ioBDYpwJLr/kjuVPaX7Joxs/pfklp5p/QMMKzP/klKzMz2h+ySnXn9L8klNP2TRqU0scsB6D9qMcdTHO6F9Lu+GfkPySQ9or"
        "Zyf5JXdwK1k7gmunSEyw2GO6hK97BT/cE3zARq2fiqW1G2sEmhVXyzZ5JQsHUVi5YD057Y3A/pqxDQt9M2iGdGZ+R2WBxDlA"
        "X4O7IMBCgejmhsUROLEgZ7Ism9rP1iWAIfUI9BwExhHpNftXCNfZLKumvuPZgUMifTguN/K+B5iY62/HenECrFo1Y0qBbtxM"
        "HNAy0yerH8mYJJCfurNMKd6rvvumAOL5NlN9J/gl1vds1h1TMzNE8nWO+u/1d5w/mqEEVs/YboIWVNO27f5z+QPGw2y8wdS3"
        "qFMAGfbyEoFxQM5W9FtbdDMO62l72tys/Tq87C7WRj70Jdair1u/JvUL90sz64OeathDxOGweghXFB5JQNhsVpsz96seM2ug"
        "vd6lazhs1M2oX3XN1Hag0FeOr3vffpDn8uyNQZCYi2wgDgck3jGG/agJA+C85rqGurrYIMXySmJFheXnqVxXFxpdMxFTq+Su"
        "GRUsu9vyY+iicx76dSH+O20GYmGaJ5/h8hcpR/zd+OTyIZf12y+p1tZW4ZJDh+6Go4j8RiayZ8/qXiQmdESMU4YbiDraQq2e"
        "CfjIjrFmxrjOcK92yfPnEYpeaww/XIsaqyxZH9R0qCnS3jbKz1JlTWvuhpGoBi/nkgJvEbULl7ntLpnkeysd1DGT3tgGu9af"
        "vydizXC4jcDRiV7Z93Lr0j9Ej7wN8tlMf/Uw+MJwu+eQjXGUt+uaA/+2ZOafDZ3I5pLLqrjda7Z1d1au1qBxVnZjgAGMkqAT"
        "G/fZc2Dp5Om8PM2F/wQNrG3HUluacZ/lnLd+ehQdMXnVCoZrN5K+lACDX1suNxaMz8jXyPw0wKUxqWeWdaU8+tOAire2uteT"
        "mD4nuLsBdUGqNGnsDI4x6uvbktZy4n6WTKtTG3HwfkuuZOWoCD3p6IVeyrnK9sKPOWva8StgivLl3ogJzZcY7wpxRswwaSil"
        "WKUw+K1tVmWrjUkHfoOQUMOXJc03XCvhfakizWsaID8cvvnhlhLQZvui/vGX296S/vrmlISo2KweR0Re4gBi/EjGgZSI0YJ9"
        "Qhodcs5ZnyrIET5XDU1dnd8yYuEaeecjqMZm8Mvl8E8DKzQmjczgweECoRVqKD6fNynSlYNlRbUPtRsydlYfLLx9y2kwOvXp"
        "sZjLTYjU0Y/nxmoyJk4mdFznxodXDutSFg+mtzTd9yRE3XCMT+i/bhhHg13NaLJ9WZuR32E0FJFfxQjVKflsUBxoXO9pBLcs"
        "iRfptt9XH9dwVu083IaRPjo51u1+1rODR6u4TZNWhbVRsGKkT+7Qkq3kTtBxHz9VzGdb8hw7SNprq/oPvQQ4VWFdwf0fr6xI"
        "uEuiGnmhEQEycaT8NjXcWHBEgKz5HVPeNvPeG+iLLdoRviOio0LvcnReRuGfMeKjByf2WieDpJLsLBs+HYayiPbdUiK1qtaX"
        "ck1h8FkL/dz6wZdno4s+20vTGjGVo1RYppyvYot2aubY86pnvnTzR3Ld9RWKmUb7U665naVdHYv0KlBseK84uAj4UT52mmw2"
        "+eFxrtbkOZ3srYawMqsXD53PPZ0sPqt6+wO5ktx7U7H6xH88CB8UMi0YU5xKrtQK+5395+lfGye0Z+hckVqsv8+ppKQwxaDc"
        "dng9ueWEp/4wPFmocDJNN758COGtTbo/llljGAWP6qqgza03VKYPKpL5UFJAJfgKmQhzGk/UboSnuMBHtZO196b2X3BTa4oO"
        "IJm8CG9+OKE3Sauibn1mVI1PoX/8+GisuUvtgXb0KDw6LznqU3V4O8m2hHDQlhEeH+nwL4NxvloH13gjOmLw8jO6yKWAgvtC"
        "GoOr4+ifJBX7xKh22RSyiCDjcjn204Bc6onoguCLXe3De3y2dmrenDgU/T5wXJY4maJ94JlWfV5oV/Vgc9+npHRCY9BChY6s"
        "FqeRpwmtFN8OAulIqlrSAX9pOWoa3U66aathtTfN4tgWRh+xMau/DcuLOu1+ML3YdgVN7dC4/phRckn58NWWz/cDm3k8qcH0"
        "WjSD+knozFAbPS9eTmP/7f7seHiNmKkRnTGQnmjSatz5hSpEv9ug7rPw2rXa4esa/3RkxUf31tknBOoG4Kr0iscKahU1BlfG"
        "RX2qyDrl8IMeT3B1SA4yytsEJ8Adl4fIB0kfa1vvKBrCHS9amfK6WiXMvJ9YXSE2Kb3F1dpn60sD6mQ8NurKeOCZl5pCG4J8"
        "o8q9ly2wG9h6ODWLkqxTEqEd1nW7T7v3U5F7QXCDn22rvbLOMKmmwSo7JxmenmSuljm0I8tNjVT6ArP3hZ1538clafa4jmGY"
        "WH7TKrOsAqotUTp1bDWjM7x04lJU2/BjHLbskkoao2AcmdEQKv1Arj/4mTSuyrw4oMD/i57Z1oJ4hsGPuoxCH2mu/nj7Th8l"
        "9gwCpgIRCyza25n5JBMB6cVcLaG2cbHKR+ZDU4XU1dO7bSznLHySrvU6u1tQ2MLC0rKzu/uVAv+rOWj02+5uhc5tyq8CljZe"
        "C4t8xsfV4JsJV5KRidHcE/jAYsF6vTX3Fi2L0Q4JfGqxcJfeurU8a2LUlwbGWszn1Vu5dtECGfinwIzL3Dg9hZFC0TzS49ej"
        "5KFxeobsxF0iKW75RCyRYeY6YtRB79LsCayaJL3uiazyP5PWc7HKP8Hnsl6HzjH//LvE6Ky5fneIzfdX+t0iNj9b7HeX2PxS"
        "2S+WSLvN41iW5lmxVOdD2nAVv05pmmet5CZU47jrXBqqUQvLQ3NplNr/2m6/Z3hVz5mqxocCGXeJami+xy6NB+tfG+/37Bjq"
        "OVnVmMWlHUeEL5GiiMePa7TNF3/e7Sw3P+pDWnSchdf2jhOl4tLlafa6PX8PEcbdvHZ2YGBzhVwau9Jf+e/3HE9wC6pq1BHp"
        "/pBWb/haCggwbuFVjZlaDbHEFNpcNVRj123Kwvh0f/MXZh2YZr6EsrT64TMPn3cPKbudBnpCB+4CPb5QwOdA+QvowV9sA3qw"
        "4vK0eqHjeKDHRdkQnz4po67XgYGLmUHiE1ZArEdZDcRK6rpALHkJiIOOOwDxKspaIF6rvh2IJQTLfYRP6Wp2tQ05UISBWF0d"
        "GA+XFixNqzc/Pgm0lyBgQLy6xhiIxYcg8YlGILZCiALx5p23iSnRglrABedXgsCzsMTIqsaA5WhILGAHxK2vlgNxamIYEEv/"
        "AyJQQl4KBOo7gU/2c8KBT6LZO4DAIPEE0FB+FAfE84xABcYrrwCB+GpQoyKZCATyhzeCGnftBU5m8dqU+4hdOOFVV95lm7Me"
        "wFUTrwLtjY9iAJy7ENS75LA4iNRfG+4QU8xPrgHwDoQygC/cqw/gi5cDQ7AnFwBxgbBhByZ6Xj+AWCGkgYbTDeMORsrwP8SU"
        "Zt5nQJryegPg71IKBvzcRYC/macciMsPSwBlhRu7AN2Ku8BI2okCQOeLEAFinRsgiFkwWSCGHe8FYm6EJBCvFDPucJBpCgY5"
        "kqN0s6qRvugCyAA47yrAF/R6EaiGqhQBxPP5QfjgPHpAbP5aGIjLlW4AMT8/pM3HBcQlr+cAcX9pNBDPGwDaWYuePM9coKBr"
        "D8SFpWQg5n0Darc/3QRqr46B2or4xagDQ+KKBXDsdiGgZ1cK2oq+hQDBuSyBnudKEES6NAHELEvoIGga2Lb5AKi3KG7QaydZ"
        "CQQbpucMgHLCwGvG0u1AQyVmCdBQ+QL8ZUhqghqzjg8BJsVbUkAs7wKShiFRB4lPVAEx9tYyINZyAYYwpPcDsfN2POATKr0A"
        "6l21GdRbclIW6EXHQG3l7ALairFAArQV6fRCIK61AP7qcLeD/kEKTAOC5pVQXLgrbhFTGDxJwDGS7kbA12wBGosuVBEzSPCa"
        "r/s8rj49ZUX6Q7u06PDU4PoX5BVetKak4Y5In6CmyOEWKW/FptM0mtZ4VGY4jao10qDzsKSVweCW8kv4m76JNQbiwLJ5gYGj"
        "MxKPimE/C4+cBw2LApUUeZmFc3IRaNaBX3kudu25WLPU2HtWSw0slxKhyzR58Kmz9tM5ljBuLSTEGVhWrKvrp4zyBWBfzgXH"
        "ifm9XHARk0XwXpVbp3r5skTM5mf1al3R7+UmiZjyk3rVnrzpFWL0wXozVp7Qv7pT9vSeDzvlAk2e5suSD/Tlxx1PWbr7jda5"
        "dbdCNjVZmS24tsfSVCCpwtKc6+LmsiLu/S53LnpofvnnPMbny52gIL/Y6LkLxY/cWLxD3CGCRzbsyE1xp9Eiyf4NifkihX6I"
        "09ZVe50DTZNrnMiPO5/m6XBL4t4oy0XgcjVED+Deqqr5Ua9rdXt/vCKX2V/E93j+wjqh16eEd4lR9IWNlpa9ETaW7F19eadI"
        "wT+Xd0m0OV42Wl776bKx9OjSnuvbz3kZKq8J2Z3r++5+zNX1D+7fuq7Zjoq5IntzdBtf/PMyM+5IQpmp0MuB3ivmAyqvZPT4"
        "VbLXOlxQeb3aykQlZ0N0mEPUguX7joQpPkp8J9GBTixYXt/Zc+3gUE3rcb1L6p9PWRWrt540Tnjx+Qy2AZe3VUi7741nlDfl"
        "2iuZSR7ZUxbZi+RO7oz9W/bM3n//lvv/LIial2RO8qwMUco+K3N1bezZldfV/x2FucbnzAvRnbrTEzFBeCNxBmgk9IiYGRbn"
        "ikAztxa0VH7wBBQS2jCcVjCf+RwXpP43Wwptmi83Rbi5gbt36GcXgO/rD1yYWxHbvWesC7LYMOirUrFvz2j9FyjA3F0BK4g9"
        "WH0UDtwXe29lwe7yAONYRuMd77JvRMN4mDeiN3zdbN6K55onGShsslbY2H7PMPC0DfLcvHl/NT9Y9ndMUqnm6aOtr5au+4tr"
        "4981u32eL37iGhFS6LbMzODk2X8aVukbXXfjmbcw5NR54b23tq2UpdikLmvTKekOQN+IgD/1Jo13B6TTdGjdUUvmC2yVM5aI"
        "aX93LS0kj1q9XiduK9rHdWuA3T7Vzp4EU27jhN64xuNwrzqG3XnbWH+ldqFOubpyyyeReYi40RKzx2eyxgK8pbz2Dh/QmYSF"
        "2/JLD8orUbs3ByzoPFzNbWcha4VRP7nbH89Q7isnjYVoa9vl4grrnQ554zVKvD4v2Bc7SS2in2m+XCcA1+hqpV2GNdpwaSUe"
        "QAlqeUwURfJ6hNi5nWx5KJdcljWOt//wuHqSbPlAzUNqfRmylCqokvlSK+iqZ7dFwEayFPGJX/YXRiktHYuRK3HB36CHLct7"
        "TQ1Ps3m9nFrs1vB6Va39CTnLowKFSULdhm34EblLpD1vvfP2rXn7aVQtvHdvlEtxgCQ8IDPq0MnkyeWxB5UYmZ77ksUmNd7d"
        "o/ktMX+Z+UngUTp1wNPHa2zsr5p2z42p3WVCjNRrAc6KeL/XijbBhZTK0XUTmCGDqoewCxrz4BpO4lSJC/AULo8MbHhY8z3K"
        "gs48auKSvCTpw3zx5KV1GlszrljzSJ8zlbd4UB9+w7vF7+X5oYK5B2yT/NPK7ILQ7fuHXG3ee+jSiOsaFaCQ2B1qQ76o4pk4"
        "Er8kBBU58fjOE1Hp+ldDlloJnomewWHOO95ajpD5DtX8/cH9jsbEaep++D3b/fCPV8pLijwk7T9MhnLnHwu/dptfu9hD9bo5"
        "7SCfls5gqdlIQWr4e5/NMH2Fp0OXz3c/C81WdNG8KMn49+xCa+Xm7OTxaIPxxHKXhNs3Yt59hHm4vvczt0kav+AxoZir8Xz0"
        "IYF+Um4LKScvvVsXXkCTU+4uS5S/cLuEEv057HyYZ6xrkP/Ho7vkctWej16rGTm1RYfyz1PNAcXlRXbGjDTDuFiC9gfJwddG"
        "hfF0vXiSWxzpAqzrZHoRfVXjSODJyI99PXOKrdD39p72uFVp7XX01coaM9sbohMrbj6mri3vjxf3PT6BFmgNvyD51n/187Sr"
        "+23vCT1KyM5ZIS4ko9233bd9Y4V7IOzf6x+QmphrD+/BvVFJZQ5NkeGWQV7ZsF79sEutH+5W2FV0/TVc2NNSWGH0pY2X/qTS"
        "Gvyn/TSNNzwoLuGT276QDwcuiKEJLe4jcaNPUnc4H8OlHuoL0kvNOiVNJt20P2TAeDFR/faL/TJ7bG6b+4iWAm/QwKnoF8NG"
        "7WsixmuXV5z3TWiXHDxRmZqoGbq/9eOtylQvAs0w0doARg94mqU8qJDRLzj5jvu9t1ynt2hHv2BDpGcsrtdmYFXoVsI85Mgb"
        "tYYgP0HGZtKLZXmL+dEmUrLyEli9l4naFZLJ+zGj7fbKJTmP68MnIuqfLM1apS3IcLzUIh9nfUsnX/wVft2FcP/jPhT3Glxs"
        "yxFhYpCs19V3ChHk/Jv5E9eiNzhmFq481lcblIfSCigJRosS6dyt0YTCdc6Tnx60h3TbDt1M40ISEkb4QrKpPeelYOplEYxn"
        "rcr2OYO3TeDXH+7rFwv6p6KvSOpYqY54ymmfRe8Who+2E+diXQ5KGoYdEsWS5tjecSIJ66X1ZAh5CH7UfuPbmny7qbWzpPcs"
        "V6rQvfLayk/BcmIHvcf1dqUEddFlbi7Hwa4Z40wPIaOpmSvRmfKRtB7RUdlmg8rT1C9qtZpVDYF0m/xJO6/RYp9wWuxgo2oi"
        "1UZRBdN751kuqZ6c9LHbCHN/VVBGxs62d/mfDUKuWfPY1eH31eE1fFaTffi4M9+MzH+2u4F0u98481TWF0br4FouZF9O6xoJ"
        "8iXfMQqNoDp29kxFliL3gpTM0x5lLRH8IX0X8Qc8yxTxi+tGJQdRTZ6W2Jr2E4wPcFQt2efSAH2O9PIqOPcqc9t7nmnnOl+u"
        "rRiODckt24lXPGfWRZmU82ZklGGbNizhDnoGyxOF53gVtnMX6VhouKi0L3YOecGIIXkyzu7ovi1oHS5tf+vQp+WKt7Li1Mbs"
        "XhpEJXwU3X/QwAb+pEootdI8pOycz7KNOyxs/31LudPZTB1I0e5OPTP8z+qUofKQbnix/Eftfzv3d2MLOvPuP07U67/oIlo/"
        "Ttr8jO6vODTABdco/yKHGV3SbdwXObjgkyJR53XzE2g80aSHd9zLutc6fC/946BtX6nCkDq6xYtWXeQV3XV4qBoZKFraTE0M"
        "vnM961AtLFks/PWk0tWUviZRXxCLBKqeXR75zvmglO6PZw8Oe/XwR8m/5vscsObu9T7JAY2JQNT1+oxLhEPPSOHVvReXiA2P"
        "ND15+xGRR60Io579vC5Irr/bVzQ5I5Xuq/9UfZ9RQEWDr0Htkgjsv/GK7acPNr+ph9UUdwsZBRMb1CrOaXfjT/hFjdsdoZHX"
        "5zTgRXzhJutvukcSq/32dIiTdw2QjCj9Bx67NXoXq9Fdu/+K5nvfm36CqtaYO+EoNxbkNZ6LG4MdMFaoM3OS1K//nKoTtJkc"
        "+dmDJOxDOswYol/2oin2eNIUz4bG9djSwrTf+lHIo7EDrXz1WzGZH3Lt20Zuw0RJbS1SdQY2tn2PC70yc9OHlMxetwT1Wyq6"
        "Tty5BB9z7w2tp6nnB5SUKI8PPc8mDgyro1Ur+8ptm9PbnJvTWwpg7n6vw9OL1NUcRZ804W5pdB6+3eJ/PihO6UJccsDfm9Rf"
        "XumQ32pGytPibxnJDtB77z08YB5669B+BWCpekACcmWn2/gaOmaka4uk6L+5Hh5Zu/K6QrztLw/5571UzI9oIVMUPSQPXv2A"
        "9NuQc6G+bye+Ii5VGj6OPXzo0m2TkmFF3w6XwDbD5yOnWi/XeQ8GnPdB0FLefb7/wfvmh4aXtHvORZ4r7mfVX66nbTlKi/ir"
        "BvF+o6xQ7pa6c3Q/QS1ph9Q4mJt72RfDBXfSy4J8sw1OqyZWfk4ZiVzVtKWbr6agMUcMlnfn8xe59+NZ2YN8Yy/faZ8L7rjR"
        "+q7PAj9ieMlTpRkvMh4lbbapGV8R5p8hdF8Q7hS2NN6paVxy8s2lYeVmV5HJxoVUQrNrRZ94BiwvVJpupjxyIkgDdm3T8Cn9"
        "5iXqUTafo2IeJcyLlx9yIN6JShubPNUQALfciHGWvjdsdSFL4kpBf2PrF/h7Bibz4c7JgwsmX9DWP7A8qjZx9VhmoEZAl6fK"
        "I9GJxlUNPm1eT2Hj/hukSnZwMwQUfJfe1BYvP9URo13sk3f+bsWrS0IZLsWjn7v2rQ8qb+4dleto025ScjEqYMy9YyxnTmYv"
        "PQe55szhZ6/cZm4OQT+b8pr7tmw4ZRFBkuzuumf/eom09aZd971RV2TXr0u7unyX0cpK67O7l0p8sODdyCOwTmCVgfHzvMHo"
        "gYDI/l61kaj+iBJ8lH0mPMMuqS4Ni8lkqBMW9b8zL3x5X4K09cL9XE8h3z1UOXJZ5Yg15eZRv7zEuxLNCgcOXaTBtlhT1cif"
        "Y3rx2a63UidoDaSTuSV8ngsvwqS6eSUYmzKWbqYfeqHlMvFQCXyc7DlSOpKO2F06QqE0A0xOly415RSPLpX7FFdgruciefDB"
        "2zz/or3UGPfFaJEowLCyU3xzwFEXXolmeX4e05boT90rNuuoFfHdrF9ZJCRV6MpwUtWR1T54sT7AQlVH84AtOLFUzZR9lJDr"
        "Cs+UaF56xob6/tZKl/evi2mnzuC0soQ3Y1r5AnO7/A6UvohUFJBI6f8c465lvxyIo3Spwdn54KqEF4hv61KXbG8FV3CxzZmb"
        "JkSAQpUudTKnDlKHgasVJ3PDs1V0qXrZK3SpHoeEn28Mr9+PbyVjEOjUrjhbarK9zUUhXpgNODlwUZH3sQ31Yc69o35+L2Il"
        "YBIB8bkrsnMALkoMUN0+mdulreHSUJy38GJ9qmfpyOceImQejwRNXIFXAiYuLSQRvewSPzArMaa3mDIKbGBAJi85mWtH1tGl"
        "HssJASKgn9JvCEjpmwGXyslc0VPlgblaZ57o4tNPv8w509eWGviwF0lpPdowBLehns/BVL7oehyfa3h6CzjJs6Z6BNwDDPsq"
        "X0QKPQQhMlTV0SDE53ZN2Ks2aQ08ABI/VUzr+YfuWinzL9aP3ijdjWntD8wln1YAdWaqgjojgSN+pFKv6FI1F79dYsKbM1dv"
        "gGJsDhQwsM06qxogd/1PJiP7BSoP1JvzcRW6krCqmPFBYEDWw1xXhi64SK70Ck9MlICJOoHgNe+9WE8fBhY7g5DCDl30FFj1"
        "wL0eZnlxmFcenAzfA/YZqDaJpHEDk56AKKiBGI6Wlu7FtAYCazK0gVklCy8OCzyef1Fo0eTJ3NAz1ZBcwSXDf0QHFA4vADlz"
        "tPTFe9f41PLt6T2uqV2twD16gVJcw5AWYKWfjelNpryL6T2NsC4dKUp0LR3JddtR+qKrGeTJpLMuNScnTJe6Kvu1LjWZtNrF"
        "z2BklUuG4Yg84CZBtlwGRmVJbW4S0xECocCDUATIuPh51ygChXrI6paY3gDKG0gLyqtgyDpj0Pw0HoloCQ8BCZgYOt712bVR"
        "WCbVDjPj+0d+o2nvRph+V2ptw7wjfa/L4Y60k10g+O2OFPqpkAEeemUCwhG7avtv3Zru3/5bt6al+iyYM7gbnWdt41jM3tzZ"
        "z9zcca3UMGvZJjYHcWn7zuK5H3klz/m6zc8/tHPbtm1zFl3c4XJKejxzdXBOyNr7n0UFN/g3ehz2TH35tK/8ybNexpfuniNe"
        "pJHDI24jLiNeI4QR9Eh1D43ST4HniOYUUgopDykdlHBKPSWdMk4hU/IocZRWSiilmpJCGaYEIWxIxHFvmm+E9BGfv9tW3iXf"
        "+LOTGmmzHUJ10s+3uviWDsV06dYHJnO7/u8CU6FxUrVXgmLnRMdfv2xBk52JkPLWNwPC5Xo/Ognv6KCHfvl9F4nnZly3VJ0c"
        "b4D9adSqVFnXI5rKmNmMn/2km5ogutUxSvpIFv5xHLlIi/6kl2d+27sKxk5Wlq2YD/oG6C8zZlRB5tctqh9OB19HzjFw71ye"
        "vqSzW3BpZ7fNnsT0etVX3ZgNielL0tNX9NN66E7d3UWRrUW1tdjmYY3m0pV6Z4qi3l9/f/P91fcR70Pe33h/2TTaNNQ03DTY"
        "NNL02ug+bbsNdpvtVtup2621U7KTCYeHK4arhcuFa4XLh6uE38455vjQuQYsiNU7sVXv1DvxVcXqnc+qC9Q7GfHh7jUqj0Ld"
        "a/Dx0e41zzCX3Wv6sTfca7RcQ9xrfDER7jXp2KvuNf7om+41Uhfz1TP0k/dt+aufqkBGGl9vpPVodhaHPsjR3HCQnLTvrmBH"
        "Elqqyi1V81FHH3Fvx7L2RLp8FaL57LX2RFrBO2KNp/M1zc7x50elpG/G25CJ1Tfx7Rl2ycf2tTZ2JBb7ViAihx/laNKsycSm"
        "dMGODHOpKu9mzUf9AcS9rZNAgRsoCAEF2B4yUTrS3Uvfw22L5oorKNLOXJTOhhVhroeko/B7pKoCzms+mrxO3Dse3544ZFeN"
        "6Eq5n1OHtSMnNScIHsvyBwpkoHAJKEQCBa1qRKTn/RXoBNXWCnpI56enQ3FViC7zhzl10YfISfDbgsdITlJV9EcAUgsgeABp"
        "BQolkII9MCRfXVszXWZF/g5nTfsb7nvHz28y679Se6OztO9ehENH4hC5EtEl9DinDmYJ2J4CNmAh/QtgUwZskEIeUAgCCtEW"
        "QOGJYIff7sbD+HiNuCE1pNr1pKxUADEGkCoAcQWQegDxrEB00R7l1DVbk5Oy0oECFKrtuZQTnU3o7Vsut/nZ5yIiaSXqjya5"
        "xONGb6APeLh7o4t7AdoYmB8KzFcE5tsD/7JiARoJ6B8A+kqgcAwoVAOFx5AC8C/zFiYxtSrCalz0aWthXdZechLpvuAxBg5A"
        "rgHIQwCpBpDHIMzN93LqsvaRiVER7l7bh2y2aIRfbpvwAJY0F6g/6k8XB1BF6mZYqGmR9IagEg2IxgLQUADNKkBjCBwLArGA"
        "gVjAQbBIIFgMKFhtQEEFKDiDHCipFNgC0uYoQ2/If984DEDgAEJKyKlj7CYnMZIAxA5AhgEEBtJmnThZzpnkZPW0IKyYhJSs"
        "GqVdyNFkBLvvbSWpAFV7kDjK4zK+WdrrWsmghiDgCQx4AgcJQ9oP+B4BJW/AB2VUKFB4DBTsgUIWpGBHJtITWNHxfalaZW08"
        "ubnciLwubNwjr7vyYBrc83N3Q6gWTrE7e9zXmdbWmBHk2dMQVdk/ymBwjW0hJs6Yd8V3TfsZIHPeZU632kYcfgJ712janD19"
        "nvZnI0S/vVVHhPlCiv/uL4dNY+aF9ByZ45XRd09E8e/iUBPVaOrntvO//dB25pqB8au1cD52mrCevlJgvUDJEYk2iTnzj+i3"
        "N2d8/+gVU+nbc1ekXT96LQS4KDTm8EBW967/ew/dHdf/sEBObs5xm23bjf/sobt9274/+dv4Tx+RZL7xw/h//TnHd0/XtRpP"
        "a2dTUD9qKofnmUyV8TDL9iCOsd60JcYumsd8DZMLwhF4rjdXiy0VYr4khIhmxoOX+Vt+NPvnnJzTJX/aA3x8elgMBnqbARaD"
        "D2GnEfQrt7l6VlCN5ubfMukbKP2Hal+f9fumP/MwnTpdAPmG7zeZ/uYnkKA/fPPTjGMs4yFPaX6F0xOP8UDJYdmAH6hA7y77"
        "f3WM7L9wtGmwNqCzjZ9KDFrH938AAw+Ipg=="
    ),
}
TURRO_PRINT_NAME = "EstampadoTurroV47"
TURRO_PRINT_DATA = (
        "eNrrDPBz5+WS4mJgYOD19HAJYmBgYgBhDhBVLeW8loGBw9jTxTGkYs7bu4Z5wo4SDRcldnq6Ons7S3Kq+DnMllPMazjCacGs"
        "7tCkXMCoYckoxLpo0UOWkC0iJh0psrezq9Vr3k/tTPEX/Bufln497m79v3c8DfOsvfUZGlI5GBymMDC4cI5SI4taOz2OIXb/"
        "vjqLb9Fz4mPkfus++LaJmaFDiKFBg5Gho4jtgMa+/f8s/7vK7dll/d9V4RAfg4IXQ8SZjfkXC7kFctQYGAKZDmg8i99XzsBg"
        "Xchx5oLc3kqjr6v19e3nFql++L8RYRQylaBQnPfkuwDDG6BRlz7arT343OFArw3HsQs2b1mPb7Y7eP3TwZc/D7dJ72RhEVBl"
        "6EndvzlG/cAGdsYEi91+xZflv23+9fHt40vZC9593Lw9vH7HU3OXOOu/9vvrDct9BRQYeB7eYpuTe+bAFft/y+xzTqoqtBmY"
        "bl2+bM9L/s+cDItv7GNcZi/TwmAwIVcq4dfhhRwMyTfvMFyW5zuhaNA8y0rsX/tF/urNzAkBt33KLss/E2A4trVy3+x/BpMZ"
        "DLas1Mz/dbiG6cCLdeeqgDqcGHaw/pv3A2hcF0OB9Z+Zv4GsCbcdGBe9YWBYxAIKqCFOhX2Xs4ut4mXQOcAHF8+qrSvc+UWK"
        "IaJBdjT3jFKj1CCnruRf/5jwPIp7dwGwFcHg6ernss4poQkA0eLYXw=="
    )


HAT_PRINT_NAME = "EstampadoGorraV51"
HAT_PRINT_DATA = (
        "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"
    )


def import_turro_meshes():
    import base64
    import tempfile
    import zlib
    from pathlib import Path

    destination = ROOT + "/ModelosTurroV44"
    assets.make_directory(destination)
    with tempfile.TemporaryDirectory(prefix="FleteTurro_") as temporary:
        for texture_name, texture_data in ((TURRO_PRINT_NAME, TURRO_PRINT_DATA),
                                           (HAT_PRINT_NAME, HAT_PRINT_DATA)):
            print_path = f"{destination}/{texture_name}"
            if not assets.does_asset_exist(print_path):
                source = Path(temporary) / (texture_name+".png")
                source.write_bytes(zlib.decompress(base64.b64decode(texture_data)))
                task = unreal.AssetImportTask()
                for key, value in (("filename", str(source)), ("destination_path", destination),
                                   ("automated", True), ("save", True)):
                    task.set_editor_property(key, value)
                unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
            if not isinstance(assets.load_asset(print_path), unreal.Texture2D):
                raise RuntimeError(f"No se pudo importar {texture_name}.")
        for name, encoded in TURRO_MESH_DATA.items():
            path = f"{destination}/{name}"
            mesh = assets.load_asset(path) if assets.does_asset_exist(path) else None
            if mesh is None:
                source = Path(temporary) / (name + ".fbx")
                source.write_bytes(zlib.decompress(base64.b64decode(encoded)))
                options = unreal.FbxImportUI()
                for key, value in (
                    ("automated_import_should_detect_type", False),
                    ("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH),
                    ("import_mesh", True), ("import_as_skeletal", False),
                    ("import_materials", False), ("import_textures", False),
                ):
                    options.set_editor_property(key, value)
                settings = options.get_editor_property("static_mesh_import_data")
                settings.set_editor_property("auto_generate_collision", False)
                task = unreal.AssetImportTask()
                for key, value in (("filename", str(source)), ("destination_path", destination),
                                   ("automated", True), ("save", True), ("options", options)):
                    task.set_editor_property(key, value)
                unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
                mesh = assets.load_asset(path)
            if not isinstance(mesh, unreal.StaticMesh):
                raise RuntimeError(f"No se pudo importar la malla FBX {name}.")
            MESH[name] = mesh


def figure(name, x, y, z, shirt, feature, playable=False):
    def part(label, p, size, mat, shape="Sphere", *, roll=0, pitch=0,
             on_arm=False, gait=None, attachment=None):
        meshes = {"Torso": "TurroCamisetaV47", "Cabeza": "TurroCabezaV44",
                  "Pantalon": "TurroJeanV44", "Manga corta": "TurroMangaV44",
                  "Gorra The Finals": "TurroGorraFinalsV51",
                  "Borcego": "TurroBotinV44"}
        if playable:
            shape = meshes.get(label, shape)
        actor = piece(label, (x+p[0], y+p[1], z+p[2]), size, mat, shape,
                      roll=roll, pitch=pitch, moving=playable, folder="Cuadrilla")
        tags = ["FB_CuadrillaModeloV40"]
        if playable:
            tags.append("FB_Ropa")
            if gait:
                tags.append("FB_Paso_" + gait)
            if attachment:
                tags.append(attachment)
            if on_arm:
                tags.append(HAND)
        return tag(actor, *tags)

    wide = feature == "fuerte"
    hips = 52 if wide else 42
    shoulder = 41 if wide else (34 if playable else 31)
    jersey = "ClubAzulV43" if playable else shirt
    pants = "PantalonCuadrillaV40" if playable else ("Azul" if wide else "Noche")

    part("Torso", (-2, 0, -12 if playable else -7),
         (38, 62, 54) if playable else (42, 73 if wide else 56, 64),
         "ClubCamisetaV47" if playable else jersey)
    if playable:
        part("Dobladillo de la camiseta", (-2, 0, -32), (31, 43, 8), jersey)
    part("Cintura", (-2, 0, -42 if playable else -34),
         (27, 39, 16) if playable else (35, hips, 25), pants)
    part("Cuello", (0, 0, 22), (26, 29, 25), "Piel")
    head_width = 47 if wide else (43 if playable else 42)
    face_mat = "PielTurroV42" if playable else "Piel"
    part("Cabeza", (1, 0, 40), (48, head_width, 51), face_mat, attachment="FB_CabezaTurroV45")
    if not playable:
        part("Mandíbula", (6, 0, 28), (37, head_width-7, 25), face_mat)
    for side in (-1, 1):
        leg_y = side*(17 if wide else 15)
        part("Pantalon", (-2, leg_y, -58 if playable else -54), (27, 25 if wide else 23, 48 if playable else 43), pants, gait="Pantalon")
        part("Borcego", (10, 19*side, -79), (45, 30, 22), "Goma", gait="Borcego")
        part("Borcego - suela", (11, 19*side, -87), (44, 30, 6), "Noche", gait="Borcego")
        if not playable:
            part("Borcego - puntera", (22, 19*side, -77), (21, 28, 13), "CueroCuadrillaV40")
        arm_y = side*shoulder
        if playable:
            arm_y = side*25
            # El actor de animación rota desde el hombro y lleva manga y mano.
            part("Brazo - articulación", (1, arm_y, 11), (7, 7, 7), jersey, gait="Brazo")
            part("Manga corta", (1, arm_y+side*2, 1), (19, 18, 23),
                 jersey, roll=side*8, on_arm=True)
            part("Ribete de manga", (2, arm_y+side*4, -9), (16, 16, 5),
                 "ClubMarfilV43", on_arm=True)
            part("Codo", (2, arm_y+side*4, -15), (15, 16, 24),
                 "PielTurroV42", on_arm=True)
            part("Antebrazo", (4, arm_y+side*4, -25), (14, 15, 29),
                 "PielTurroV42", pitch=9, on_arm=True)
        else:
            part("Brazo", (4, arm_y, 4), (26 if wide else 21, 26 if wide else 21, 62),
                 "Piel" if wide else jersey, roll=side*5)
            part("Mano", (7, arm_y, -28), (16, 17, 20), "Piel")
            part("Pulgar", (12, arm_y-side*5, -26), (8, 7, 10), "Piel")

    if playable:
        part("Cuello de la camiseta", (1, 0, 22), (28, 33, 8), "ClubMarfilV43")
        part("Gorra The Finals", (-3, 0, 56), (100, 100, 100),
             "GorraFinalsV51", attachment="FB_GorraTurroV47")
    elif feature == "pelo":
        for i in range(5):
            part("Mechón de pelo largo", (-15-i%2*5, (i-2)*9, 28-i%2*6),
                 (19, 15, 64-i%2*7), "Madera", roll=(i-2)*7)
        part("Jopo", (-3, 0, 59), (43, 46, 22), "Madera", pitch=-15)
        part("Parche de banda", (18, 0, 0), (6, 21, 15), "Marfil", "Cube", pitch=-5)
        part("Rayo del parche", (22, 0, 0), (3, 4, 12), "Naranja", "Cube", roll=25)
    else:
        for i in range(9):
            angle = i*math.tau/9
            part("Rulo", (-4+12*math.cos(angle), 17*math.sin(angle), 60+i%3*3),
                 (19, 20, 18), "Oxido")
        for side in (-1, 1):
            part("Tirante de musculosa", (3, side*21, 16), (35, 13, 20), shirt)

    if not playable:
        tag(sign(name, (x-12, y, z+110), 32, 90), "FB_CuadrillaModeloV40")


def companion_figure(name, x, y, z, strong):
    style = "Rulo" if strong else "Melenudo"
    color = "MusculosaRuloV54" if strong else "RemeraMelenudoV54"
    fabric = "JeanRuloV54" if strong else "PantalonMelenudoV54"
    skin = "PielRuloV54" if strong else "PielMelenudoV54"

    def part(label, offset, size, mat, shape="Sphere", *, roll=0, pitch=0):
        dx, dy, dz = offset
        actor = piece(style+" - "+label, (x+dx, y+dy, z+dz), size, mat, shape,
                      roll=roll, pitch=pitch, folder="Cuadrilla")
        return tag(actor, "FB_CuadrillaModeloV40", "FB_Modelo_" + style)

    part("Torso", (-3, 0, -10), (43, 71, 61) if strong else (35, 54, 62),
         color, "TurroCamisetaV47", pitch=0 if strong else 5)
    part("Dobladillo", (-2, 0, -36), (32, 48 if strong else 42, 10), color)
    part("Cintura", (-2, 0, -43), (32, 42 if strong else 38, 17), fabric)
    part("Cuello", (0, 0, 21), (28, 32, 23) if strong else (23, 23, 25), skin)
    part("Cabeza", (1, 0, 40), (48, 46, 50) if strong else (47, 41, 53),
         skin, "TurroCabezaV44")
    for side in (-1, 1):
        arm_y = side*(33 if strong else 26)
        leg_y = side*(17 if strong else 14)
        foot_x = 13 if strong else 10+side*4
        part("Pantalón", (-2, leg_y, -58), (28, 26, 46) if strong else (25, 22, 49),
             fabric, "TurroJeanV44")
        part("Botín", (foot_x, leg_y, -78), (46, 32, 23), "CueroCuadrillaV40", "TurroBotinV44")
        part("Suela", (foot_x, leg_y, -86), (44, 31, 6), "Noche")
        if strong:
            part("Tirante", (0, side*24, 13), (35, 15, 18), color)
            part("Hombro", (0, arm_y, 6), (29, 27, 26), skin, roll=side*7)
            part("Bíceps", (1, arm_y+side*4, -6), (27, 26, 29), skin)
        else:
            part("Manga", (0, arm_y, 3), (21, 20, 26), color,
                 "TurroMangaV44", roll=side*6)
            part("Ribete", (2, arm_y+side*2, -7), (17, 18, 5), "Noche")
        part("Antebrazo", (5, arm_y+side*(5 if strong else 2), -23),
             (21, 20, 30) if strong else (15, 16, 34), skin, pitch=9)
        part("Mano", (7, arm_y+side*3, -38), (18, 17, 18) if strong else (15, 15, 18), skin)
        part("Pulgar", (12, arm_y-side*3, -35), (7, 7, 9), skin)
        if strong:
            part("Muñequera", (5, arm_y+side*3, -32), (20, 19, 8), "Noche")
    if strong:
        for i in range(11):
            angle = i*math.tau/11
            part("Rulo corto", (-4+14*math.cos(angle), 16*math.sin(angle), 61+i%3*3),
                 (15, 17, 16), "RulosRuloV54")
        part("Rulo central", (-2, 0, 67), (19, 20, 17), "RulosRuloV54")
        for side in (-1, 1):
            part("Costura de musculosa", (17, side*21, -8), (4, 3, 34), "Azul")
    else:
        part("Base del pelo", (-9, 0, 54), (36, 49, 23), "PeloMelenudoV54")
        for i in range(5):
            part("Mechón largo", (-19-i%2*4, (i-2)*9, 30-i%2*5),
                 (16, 13, 57-i%2*7), "PeloMelenudoV54", roll=(i-2)*8)
        part("Mechón de costado", (-5, -20, 40), (12, 14, 36), "PeloMelenudoV54", roll=-9)
        part("Estampa de banda", (15, 0, 0), (3, 24, 14), "Noche", "Cube")
        part("Rayo de la estampa", (17, 0, 0), (2, 4, 11), "Naranja", "Cube", roll=25)
    tag(sign(name, (x-12, y, z+104), 27, -90), "FB_CuadrillaModeloV40")


def upgrade_crew():
    world = editor.get_editor_world()
    ready = "FB_CuadrillaListaV54"
    if game.get_all_actors_with_tag(world, ready):
        return
    old_parts = ("Borcego", "Pantalon", "Brazo", "Torso", "Cabeza", "Ojo",
                 "Gorra violeta", "Visera", "Pelo largo", "Jopo", "Rulo")
    for actor in actors.get_all_level_actors():
        label = actor.get_actor_label()
        folder = str(actor.get_folder_path())
        if (actor.actor_has_tag("FB_CuadrillaListaV40")
                or actor.actor_has_tag("FB_CuadrillaListaV42")
                or actor.actor_has_tag("FB_CuadrillaListaV43")
                or actor.actor_has_tag("FB_CuadrillaListaV44")
                or actor.actor_has_tag("FB_CuadrillaListaV45")
                or actor.actor_has_tag("FB_CuadrillaListaV46")
                or actor.actor_has_tag("FB_CuadrillaListaV47")
                or actor.actor_has_tag("FB_CuadrillaListaV48")
                or actor.actor_has_tag("FB_CuadrillaListaV49")
                or actor.actor_has_tag("FB_CuadrillaListaV50")
                or actor.actor_has_tag("FB_CuadrillaListaV51")
                or actor.actor_has_tag("FB_CuadrillaModeloV40")
                or (folder == "FleteBosque/Cuadrilla" and label.startswith(old_parts))
                or (folder == "FleteBosque/Carteles" and label in ("EL MELENUDO", "EL RULO"))
                or (folder == "FleteBosque/DetallesV3"
                    and label.startswith(("Turro - ", "Melenudo - ", "Rulo - ")))):
            actors.destroy_actor(actor)
    figure("El Turro", *FACES[0][1:4], "Naranja", "gorra", True)
    companion_figure("EL MELENUDO", *FACES[1][1:4], False)
    companion_figure("EL RULO", *FACES[2][1:4], True)
    faces()
    marker = tag(spawn(unreal.TargetPoint, "Cuadrilla actualizada", (0, 0, 0),
                       folder="Cuadrilla"), ready)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar la cuadrilla.")


def faces():
    for name, x, y, z, playable, hair in FACES:
        def detail(label, delta, size, mat, shape="Sphere", roll=0):
            if mat == "Piel":
                mat = {"Turro": "PielTurroV42", "Melenudo": "PielMelenudoV54",
                       "Rulo": "PielRuloV54"}[name]
            actor = piece(name + " - " + label, (x+delta[0], y+delta[1], z+delta[2]),
                          size, mat, shape, roll=roll, moving=playable or label in ("Blanco del ojo", "Pupila"),
                          folder="DetallesV3")
            tags = ["FB_CuadrillaModeloV40", "FB_Modelo_" + name]
            if playable:
                tags.append("FB_Ropa")
            if label in ("Blanco del ojo", "Pupila"):
                tags.append(BLINK + name)
            tag(actor, *tags)

        for side in (-1, 1):
            detail("Oreja", (0, side*23, 40), (17, 12, 22), "Piel")
            detail("Blanco del ojo", (25, side*9, 44), (5, 9, 9), "Marfil")
            detail("Pupila", (28, side*9, 44), (4, 4, 6), "Goma")
            detail("Ceja", (24, side*10, 51), (6, 12, 4), hair, roll=side*12)
        detail("Nariz", (25, 0, 39), (15, 12, 11), "Piel")
        if name == "Turro":
            detail("Sonrisa", (23, 0, 29), (6, 16, 5), "Goma")
        elif name == "Melenudo":
            detail("Barba", (15, 0, 25), (22, 33, 19), hair)
            detail("Boca", (26, 0, 32), (4, 15, 4), "Goma")
        else:
            detail("Bigote izquierdo", (22, -7, 33), (9, 15, 6), "Madera", roll=19)
            detail("Bigote derecho", (22, 7, 33), (9, 15, 6), "Madera", roll=-19)
            detail("Mentón", (18, 0, 23), (13, 19, 14), "Piel")


def bottle_parts(group, x, y):
    for label, (height, size, color, shape) in BEER_PARTS.items():
        part = piece("BIRRA - " + label, (x, y, height), size, color, shape,
                     moving=True, folder="DetallesV3")
        tag(part, group)


def bottles():
    for index, (x, y) in enumerate(BEER_SPOTS):
        group = f"FB_Birra_{index}"
        bottle_parts(group, x, y)
        label = sign("BIRRA", (x, y, 93), 22, -90)
        label.set_folder_path("FleteBosque/DetallesV3")
        tag(label, group, "FB_Birra", BEER_MODEL)


def bottle_spec(actor):
    label = actor.get_actor_label()
    return next((spec for name, spec in BEER_PARTS.items() if label.startswith("BIRRA - " + name)), None)


def truck(x, y, z):
    # Mantener los ejes, el escape y el piso de carga alineados con la física existente.
    def panel(label, pos, size, mat, shape="Cube", *, carried=True, **angles):
        actor = piece(label, (x+pos[0], y+pos[1], z+pos[2]), size, mat, shape,
                      moving=True, folder="F100", **angles)
        return tag(actor, TRUCK_BODY, "FB_F100") if carried else tag(actor, TRUCK_BODY)

    red, shade, chrome = "RojoF100", "RojoF100Opaco", "CromoF100"
    panel("Chasis", (-15, 0, 52), (445, 126, 32), "Goma")
    panel("Piso de caja largo", (-153, 0, 64), (229, 180, 10), shade)
    for across in range(-72, 73, 18):
        panel("Nervio del piso", (-153, across, 69), (221, 4, 2), red)
    panel("Frente interior de caja", (-59, 0, 102), (10, 179, 69), red)
    panel("Portón trasero", (-270, 0, 99), (12, 186, 74), red)
    panel("Estampado del portón", (-276, 0, 103), (2, 143, 49), shade)
    panel("Borde superior del portón", (-270, 0, 138), (13, 190, 5), red)
    panel("Manija del portón", (-278, 0, 123), (4, 23, 6), chrome)
    panel("Paragolpes trasero cromado", (-285, 0, 52), (24, 198, 14), chrome)
    panel("Patente trasera", (-298, 0, 53), (3, 34, 11), "Marfil")

    panel("Cabina", (1, 0, 99), (126, 181, 77), red)
    panel("Tablero interior", (49, 0, 139), (23, 159, 29), "Goma")
    panel("Asiento corrido", (-34, 0, 128), (25, 155, 44), "Goma")
    panel("Techo recto", (-2, 0, 193), (144, 184, 10), red)
    panel("Centro del techo", (-2, 0, 199), (130, 166, 3), red)
    for label, edge, pitch in (("Parabrisas", 64, -13), ("Luneta", -63, 9)):
        lean = -math.tan(math.radians(pitch))
        for height in (135, 185):
            panel("Marco " + label, (edge+(height-160)*lean, 0, height),
                  (8, 181, 6), red)
        for side in (-1, 1):
            panel("Parante " + label, (edge, side*82, 160),
                  (10, 13, 53), red, pitch=pitch)
        panel(label + " transparente", (edge, 0, 160),
              (.6, 153, 48), "VidrioClaroF100", pitch=pitch)

    panel("Capó largo", (144, 0, 135), (165, 180, 12), red, pitch=-2)
    panel("Estampado del capó", (142, 0, 141), (148, 120, 4), red, pitch=-2)
    panel("Frente de la camioneta", (224, 0, 96), (14, 182, 67), red)
    panel("Marco de parrilla", (233, 0, 102), (8, 171, 45), chrome)
    panel("Fondo de parrilla", (238, 0, 102), (4, 103, 32), "Goma")
    for row in range(4):
        panel("Rejilla horizontal", (241, 0, 91+row*7), (3, 101, 2), chrome)
    panel("Paragolpes delantero cromado", (244, 0, 57), (27, 198, 15), chrome)

    def side_panel(label, side, left, right, axle):
        # Paneles contiguos con un paso de rueda abierto en el borde inferior.
        cuts = [left, axle-46, axle-39, axle-29, axle-15, axle+15,
                axle+29, axle+39, axle+46, right]
        for a, b in zip(cuts, cuts[1:]):
            midpoint = (a+b)/2
            relief = math.sqrt(max(0, 46**2-(midpoint-axle)**2))
            bottom = max(52, 39+relief)
            panel(label, (midpoint, side*91, (137+bottom)/2),
                  (b-a+.08, 10, 137-bottom), red)
        for angle in range(20, 161, 20):
            radians = math.radians(angle)
            panel("Labio fino del guardabarros", (axle+47*math.cos(radians), side*96,
                  39+47*math.sin(radians)), (17, 3, 4), red, pitch=angle+90)

    for side in (-1, 1):
        sy = lambda value: side*value
        side_panel("Lateral recto de caja", side, -269, -62, -146)
        side_panel("Guardabarros delantero", side, 66, 224, 131)
        panel("Borde superior de la caja", (-165, sy(91), 138), (210, 12, 5), red)
        panel("Puerta", (1, sy(92), 100), (116, 4, 71), red)
        panel("Junta trasera de puerta", (-58, sy(94), 101), (1.2, 1.5, 68), shade)
        panel("Marco inferior de ventanilla", (0, sy(91), 136), (119, 5, 4), red)
        panel("Ventanilla clara", (-2, sy(91), 160), (110, .6, 46), "VidrioClaroF100")
        panel("División del ventilete", (42, sy(94), 159), (3, 2, 46), chrome, pitch=-10)
        panel("Goterón de techo", (-2, sy(91), 189), (139, 4, 3), red)
        for a, b, lateral in ((-268, -63, 96.5), (-57, 59, 94.5), (66, 223, 96.5)):
            panel("Banda lateral negra", ((a+b)/2, sy(lateral), 111),
                  (b-a, 3, 6), "BandaF100")
            panel("Filete cromado", ((a+b)/2, sy(lateral+1), 114),
                  (b-a, 2, 1.5), chrome)
        panel("Manija de puerta", (-36, sy(96), 123), (20, 4, 4), chrome)
        panel("Soporte de espejo", (42, sy(103), 146), (5, 22, 4), chrome)
        panel("Espejo rectangular", (45, sy(114), 156), (13, 12, 19), chrome)
        panel("Optica trasera", (-277, sy(84), 98), (5, 11, 40), "FrenoF100")
        panel("Luz de marcha atrás", (-280, sy(84), 85), (2, 8, 7), "FaroF100")
        panel("Bisel redondo del faro", (238, sy(69), 104), (35, 35, 6),
              chrome, "Cylinder", pitch=90)
        panel("Faro redondo", (242, sy(69), 104), (28, 28, 5), "FaroF100", "Cylinder", pitch=90)
        panel("Giro delantero", (237, sy(69), 74), (5, 25, 9), "Naranja")
        for axle in (-146, 131):
            tire = panel("Cubierta", (axle, sy(91), 39), (78, 78, 23),
                         "Goma", "Cylinder", roll=90)
            wheel_tags = [TRUCK_BODY, "FB_F100", WHEEL_TAG]
            if axle > 0:
                wheel_tags.append(FRONT_WHEEL_TAG)
            tag(tire, *wheel_tags)

            def wheel_pieces():
                yield "Flanco de cubierta", 0, 103, 39, 68, 3, "BandaF100"
                yield "Llanta de acero", 0, 105, 39, 49, 5, "Acero"
                yield "Aro de llanta", 0, 108, 39, 41, 3, chrome
                yield "Hueco de llanta", 0, 110, 39, 34, 3, "BandaF100"
                yield "Taza cromada", 0, 113, 39, 17, 6, chrome
                for hole in range(5):
                    angle = math.tau*hole/5
                    yield "Tuerca", 13*math.cos(angle), 112, 39+13*math.sin(angle), 4, 3, chrome

            for label, offset, lateral, height, diameter, depth, mat in wheel_pieces():
                detail = panel(label, (axle+offset, sy(lateral), height),
                               (diameter, diameter, depth), mat, "Cylinder", roll=90, carried=False)
                if not detail.attach_to_actor(tire, "", *attach_rules, False):
                    raise RuntimeError("No se pudo armar la rueda de la F-100.")

    # Conductor sentado, visible únicamente cuando el jugador maneja.
    for label, pos, size, mat in (
        ("Torso", (-2, -36, 145), (32, 39, 40), "Naranja"),
        ("Cara", (7, -36, 175), (30, 32, 32), "Piel"),
        ("Gorra", (4, -36, 189), (34, 36, 15), "Violeta"),
        ("Visera", (22, -36, 186), (19, 29, 4), "Violeta"),
        ("Brazo izquierdo", (25, -53, 148), (31, 11, 12), "Piel"),
        ("Brazo derecho", (25, -18, 148), (31, 11, 12), "Piel"),
        ("Ojo izquierdo", (20, -44, 177), (5, 4, 4), "Goma"),
        ("Ojo derecho", (20, -28, 177), (5, 4, 4), "Goma"),
    ):
        driver = panel("Conductor - " + label, pos, size, mat, "Sphere")
        tag(driver, TRUCK_BODY, "FB_F100", DRIVER_TAG)
        driver.set_actor_hidden_in_game(True)
    panel("Volante", (39, -36, 150), (28, 28, 4), "Goma", "Cylinder", pitch=60)

    for side, anchor in ((-1, ROPE_LEFT), (1, ROPE_RIGHT)):
        eye = panel("Argolla de carga", (-161, side*99, 140),
                    (13, 7, 13), chrome, "Cylinder", roll=90)
        tag(eye, TRUCK_BODY, "FB_F100", anchor)
        panel("Centro de argolla", (-161, side*103, 140),
              (7, 2, 7), "Goma", "Cylinder", roll=90)
    hook = panel("Gancho móvil de soga", (-161, -105, 119), (11, 7, 10),
                 chrome, "Cylinder", roll=90, carried=False)
    tag(hook, TRUCK_BODY, ROPE_HOOK)
    for index in range(4):
        link = panel(f"Soga de carga {index+1}", (-161, -103, 130), (17, 3, 3),
                     "SogaF100", carried=False)
        tag(link, TRUCK_BODY, ROPE_LINK)
        link.set_actor_hidden_in_game(True)


def upgrade_truck():
    world = editor.get_editor_world()
    old = [actor for version in ("FB_F100_V3", "FB_CarroceriaF100V13")
           for actor in game.get_all_actors_with_tag(world, version)]
    if not old:
        return
    for actor in game.get_all_actors_with_tag(world, TRUCK_BODY):
        actors.destroy_actor(actor)
    truck(*START, 0)
    for actor in old:
        actors.destroy_actor(actor)
    if not levels.save_current_level():
        raise RuntimeError("Unreal no pudo guardar la nueva carrocería.")


def add_cargo(id_, title, x, y, height, width, depth, mat):
    group = "FB_Carga_" + id_
    a = piece(title, (x, y, height/2), (depth, width, height), mat,
              moving=True, folder="Carga")
    tag(a, group, "FB_CargaCentro_" + id_)
    if id_ == "Heladera":
        part = piece("Division heladera", (x-depth/2-1, y, height*.68),
                     (3, width, 2), "Noche", moving=True, folder="Carga")
        tag(part, group)
        for fraction in (.57, .78):
            part = piece("Manija", (x-depth/2-3, y+width*.32, height*fraction),
                         (6, 4, 19), "Acero", moving=True, folder="Carga")
            tag(part, group)
    elif id_ == "Caja":
        part = piece("Cinta caja", (x, y, height+.5), (depth, 8, 1), "Crema",
                     moving=True, folder="Carga")
        tag(part, group)


def select_vehicle_mode(world):
    setting = world.get_world_settings()
    if setting:
        current = setting.get_editor_property("default_game_mode")
        if current and "vehicle" in current.get_name().lower():
            return current
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    candidates = []
    for data in registry.get_assets_by_path("/Game", recursive=True):
        name = str(data.asset_name).lower()
        if "vehicle" in name and "gamemode" in name:
            candidates.append(str(data.package_name))
    for path in sorted(candidates, key=lambda p: ("variant" in p.lower(), len(p), p)):
        cls = assets.load_blueprint_class(path)
        if cls:
            return cls
    raise RuntimeError("Abri primero el mapa inicial de un proyecto Games > Vehicle, variante None.")


def light_world():
    spawn(unreal.SkyAtmosphere, "Atmosfera", (0, 0, -100))
    sun = spawn(unreal.DirectionalLight, "Sol de tarde", (0, 0, 1500), R(pitch=-29, yaw=-42))
    light = sun.get_component_by_class(unreal.DirectionalLightComponent)
    light.set_mobility(unreal.ComponentMobility.MOVABLE)
    light.set_atmosphere_sun_light(True)
    light.set_intensity(8.5)
    light.set_light_color(unreal.LinearColor(1, .88, .72, 1), False)
    skylight = spawn(unreal.SkyLight, "Luz del cielo", (0, 0, 700))
    sky = skylight.get_component_by_class(unreal.SkyLightComponent)
    sky.set_mobility(unreal.ComponentMobility.MOVABLE)
    sky.set_real_time_capture(True)
    fog = spawn(unreal.ExponentialHeightFog, "Niebla baja", (0, 0, 10))
    component = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    component.set_editor_property("fog_density", .012)


def build(mode):
    world = editor.get_editor_world()
    setting = world.get_world_settings()
    if setting is None:
        raise RuntimeError("El nivel nuevo no tiene WorldSettings accesible.")
    setting.set_editor_property("default_game_mode", mode)
    light_world()
    piece("Suelo continuo", (17100, 0, -110), (65000, 47000, 220), "Pasto", solid=True)
    for a, b in zip(ROUTE, ROUTE[1:]):
        road_segment(a, b)
    pad("Patio inicial", *START, "Luz")
    pad("Patio de carga", *PARKING, "Naranja")
    pad("Patio de entrega", *DROP, "Verde")
    for house_spec in HOUSES:
        house(*house_spec)
    sign("BASE DEL FLETE", (500, 1900, 270), 54, -90)
    sign("01   CARGA", (17500, 4480, 280), 53, -90)
    sign("02   ENTREGA", (41900, -2770, 280), 53, -90)
    for x, y in ((200, 2170), (17680, 4290), (42100, -2710)):
        piece("Poste de farol", (x, y, 136), (24, 24, 272), "Madera", folder="Casas")
        piece("Difusor", (x, y, 278), (41, 41, 49), "Luz", folder="Casas")
        piece("Sombrero de farol", (x, y, 308), (66, 66, 19), "Goma", "Cone", folder="Casas")
        lamp = spawn(unreal.PointLight, "Farol de patio", (x, y, 278), folder="Casas")
        bulb = lamp.get_component_by_class(unreal.PointLightComponent)
        bulb.set_mobility(unreal.ComponentMobility.MOVABLE)
        bulb.set_intensity(1050)
        bulb.set_light_color(unreal.LinearColor(1, .69, .32, 1), False)

    piece("Zona para dejar cosas", (DROP[0]+510, DROP[1]+320, 4),
          (365, 210, 5), "Verde", folder="Camino")
    for x, y in ROUTE[1:-1]:
        piece("Mojon vial", (x, y-660, 54), (29, 34, 108), "Madera")
        piece("Reflectante", (x, y-660, 101), (35, 39, 16), "Luz")
    for index in range(185):
        x, y = rng.uniform(-5400, 40000), rng.uniform(-14900, 14900)
        if near_road(x, y, 1290) or any(math.hypot(x-a, y-b) < 1950 for a,b in (START,PARKING,DROP)):
            continue
        height = rng.uniform(410, 900)
        thick = rng.uniform(36, 63)
        piece("Pino - tronco", (x, y, height*.3), (thick, thick, height*.6),
              "Corteza", "Cylinder", solid=True, folder="Arboles")
        for index, layer in enumerate((.49, .72, .91)):
            width = height * (.49 - index*.104)
            piece("Pino - copa", (x, y, height*layer), (width, width, height*.48),
                  ("Pino", "Copa", "Brote")[index], "Cone", folder="Arboles")
        if rng.random() < .38:
            piece("Piedra", (x+190, y+130, 23), (148, 100, 75), "Grava", "Sphere")
    for index in range(37):
        x, y = rng.uniform(-8500, 46500), rng.choice((-1, 1))*rng.uniform(15600, 21000)
        radius = rng.uniform(3200, 8200)
        piece("Loma al fondo", (x, y, -300), (radius, radius, rng.uniform(2300, 5800)),
              rng.choice(("Pasto", "Pino", "Copa")), "Sphere")
    tag(spawn(unreal.PlayerStart, "F100 - punto de inicio", (*START, 120), R(), "F100"), "FB_Arranque")
    tag(spawn(unreal.Character, "El Turro - jugador", (160, 1530, 94), R(), "Cuadrilla"), "FB_Turro")
    camera = spawn(unreal.CameraActor, "Camara a pie", (-235, 1530, 310), R(pitch=-17), "Cuadrilla")
    tag(camera, "FB_Camara")
    camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(82)
    figure("El Turro", 160, 1530, 94, "Naranja", "gorra", True)
    companion_figure("EL MELENUDO", *FACES[1][1:4], False)
    companion_figure("EL RULO", *FACES[2][1:4], True)
    add_cargo("Heladera", "Heladera", 18130, 4250, 152, 67, 60, "Marfil")
    add_cargo("Caja", "Caja de mudanza", 18280, 4260, 59, 54, 55, "Madera")
    add_cargo("Valija", "Valija", 18410, 4240, 48, 67, 32, "Violeta")
    tag(spawn(unreal.TargetPoint, "Flete listo", (0, 0, 0), folder="Mision"), READY)
    if not levels.save_current_level():
        raise RuntimeError("Unreal no pudo guardar el mapa generado.")


def upgrade_details():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, DETAILS):
        return
    for actor in actors.get_all_level_actors():
        if str(actor.get_folder_path()) == "FleteBosque/DetallesV3":
            actors.destroy_actor(actor)
    old_truck = list(game.get_all_actors_with_tag(world, "FB_F100"))
    truck(*START, 0)
    faces()
    bottles()
    for actor in old_truck:
        actors.destroy_actor(actor)
    marker = spawn(unreal.TargetPoint, "Detalles actualizados", (0, 0, 0), folder="DetallesV3")
    tag(marker, DETAILS)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar los detalles actualizados.")


def upgrade_houses_and_eyes():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, MAP_POLISH):
        return
    house_labels = {house_spec[0] for house_spec in HOUSES}
    for actor in actors.get_all_level_actors():
        folder = str(actor.get_folder_path())
        label = actor.get_actor_label()
        if actor.actor_has_tag(ROOF) or (folder == "FleteBosque/Casas" and label.startswith("Faldon")):
            actors.destroy_actor(actor)
        elif folder == "FleteBosque/Casas" and label in house_labels:
            house_roof(actor)
        elif (folder == "FleteBosque/Cuadrilla" and label.startswith("Ojo")) or (
            folder == "FleteBosque/DetallesV3" and (" - Blanco del ojo" in label or " - Pupila" in label)
        ):
            position = actor.get_actor_location()
            name = min(FACES, key=lambda face: distance(position, V(face[1], face[2], 0)))[0]
            eye_tag = BLINK + name
            if not actor.actor_has_tag(eye_tag):
                tag(actor, *actor.get_editor_property("tags"), eye_tag)
            actor.get_component_by_class(unreal.StaticMeshComponent).set_mobility(unreal.ComponentMobility.MOVABLE)
    marker = tag(spawn(unreal.TargetPoint, "Techos y ojos actualizados", (0, 0, 0), folder="Mision"), MAP_POLISH)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar los techos y ojos actualizados.")


def upgrade_bottles():
    world = editor.get_editor_world()
    updated = []
    for index in range(len(BEER_SPOTS)):
        group = f"FB_Birra_{index}"
        parts = game.get_all_actors_with_tag(world, group)
        label = next((part for part in parts if part.actor_has_tag("FB_Birra")), None)
        if label is None or label.actor_has_tag(BEER_MODEL):
            continue
        position = label.get_actor_location()
        for part in parts:
            if part != label:
                actors.destroy_actor(part)
        bottle_parts(group, position.x, position.y)
        label.set_actor_location(V(position.x, position.y, 93), False, True)
        label.get_component_by_class(unreal.TextRenderComponent).set_world_size(22)
        updated.append((label, list(label.get_editor_property("tags"))))
    for label, previous_tags in updated:
        tag(label, *previous_tags, BEER_MODEL)
    if updated and not levels.save_current_level():
        for label, previous_tags in updated:
            tag(label, *previous_tags)
        raise RuntimeError("Unreal no pudo guardar las botellas actualizadas.")


def upgrade_hands():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, HANDS_UPDATE):
        return
    for part in game.get_all_actors_with_tag(world, HAND):
        actors.destroy_actor(part)
    x, y, z = FACES[0][1:4]
    for side in (-1, 1):
        for name, offset, size in (
            ("Mano", (5, 30*side, -37), (17, 16, 19)),
            ("Pulgar", (10, 27*side, -34), (8, 8, 11)),
        ):
            part = piece(name, (x+offset[0], y+offset[1], z+offset[2]), size, "PielTurroV42", "Sphere",
                         moving=True, folder="Cuadrilla")
            tag(part, "FB_Ropa", HAND)
    marker = tag(spawn(unreal.TargetPoint, "Manos actualizadas", (0, 0, 0), folder="Mision"), HANDS_UPDATE)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar las manos actualizadas.")


def upgrade_effects():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, EFFECTS_UPDATE):
        return
    for actor in game.get_all_actors_with_tag(world, EFFECT_PART):
        actors.destroy_actor(actor)
    x, y = START
    pipe = piece("Caño de escape", (x-262, y+69, 34), (14, 14, 53), "Acero", "Cylinder",
                 pitch=90, moving=True, folder="Efectos")
    tag(pipe, EFFECT_PART, "FB_F100")
    tip = piece("Salida del escape", (x-289, y+69, 34), (10, 10, 3), "Goma", "Cylinder",
                pitch=90, moving=True, folder="Efectos")
    tag(tip, EFFECT_PART, "FB_F100", EXHAUST_TIP)
    for label, key, material_name, shape, count in (
        ("Gota de birra", BEER_DROP, "BirraLiquida", "Sphere", 14),
        ("Mancha de birra", BEER_SPLASH, "BirraMojada", "Cylinder", 14),
        ("Humo del escape", EXHAUST_SMOKE, "HumoNegro", "Sphere", 24),
        ("Gota de transpiración", SWEAT_DROP, "Sudor", "Sphere", 10),
    ):
        for index in range(count):
            actor = piece(f"{label} {index+1}", (0, 0, -10000), (1, 1, 1), material_name, shape,
                          moving=True, folder="Efectos")
            actor.set_actor_hidden_in_game(True)
            tag(actor, EFFECT_PART, key)
    marker = tag(spawn(unreal.TargetPoint, "Efectos listos", (0, 0, 0), folder="Mision"), EFFECTS_UPDATE)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar los efectos.")


def upgrade_workshop():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, WORKSHOP_UPDATE):
        return
    for name in (WORKSHOP_PART, OLD_WORKSHOP_UPDATE):
        for actor in game.get_all_actors_with_tag(world, name):
            actors.destroy_actor(actor)

    def build_piece(label, position, size, mat, shape="Cube", **options):
        actor = piece(label, position, size, mat, shape, folder="TallerPeter", **options)
        return tag(actor, WORKSHOP_PART)

    x, y = WORKSHOP_X, WORKSHOP_Y
    build_piece("Entrada al taller", (x, y-300, -2), (1040, 800, 8), "Grava")
    build_piece("Piso del taller", (x, y, 1), (900, 740, 6), "Acero")
    build_piece("Pared del fondo", (x, y+365, 168), (900, 28, 336), "Grava", solid=True)
    build_piece("Techo del taller", (x, y+5, 352), (980, 800, 28), "Noche")
    for side in (-1, 1):
        build_piece("Pared lateral", (x+side*443, y+20, 168), (24, 690, 336),
                    "Grava", solid=True)
        build_piece("Columna del portón", (x+side*439, y-365, 168), (38, 45, 336),
                    "Naranja", solid=True)
        build_piece("Línea de estacionamiento", (x+side*320, y, 5), (12, 570, 4), "Luz")
    build_piece("Frente del taller", (x, y-388, 327), (940, 34, 64), "Noche")
    tag(sign("EL TALLER DE PETER", (x, y-408, 347), 51, -90), WORKSHOP_PART)
    for index, (label, color, _) in enumerate(TRUCK_COLORS):
        can_x, can_y = x + (index-2)*154, y+280
        can = build_piece("Tarro de pintura " + label, (can_x, can_y, 60),
                          (106, 106, 112), color, "Cylinder", solid=True)
        tag(can, WORKSHOP_PART, PAINT_CAN_PREFIX + str(index))
        for height in (13, 111):
            build_piece("Aro metálico", (can_x, can_y, height),
                        (112, 112, 9), "Acero", "Cylinder")
        build_piece("Pintura visible", (can_x, can_y, 116), (89, 89, 5), color, "Cylinder")
        tag(sign(label.upper(), (can_x, can_y-59, 76), 20, -90), WORKSHOP_PART)

    px, py = PETER_X, PETER_Y

    def peter_piece(label, offset, size, mat, shape="Sphere", **options):
        ox, oy, oz = offset
        build_piece("Peter - " + label, (px+ox, py+oy, oz), size, mat, shape, **options)

    for side in (-1, 1):
        peter_piece("zapato", (side*16, -9, 10), (31, 40, 20), "Goma")
        peter_piece("pierna", (side*14, 0, 35), (25, 28, 50), "Azul", "Cube")
        peter_piece("brazo", (side*33, -2, 82), (24, 26, 61), "Piel", roll=side*12)
    peter_piece("campera azul", (0, 0, 79), (60, 43, 67), "Azul")
    peter_piece("cabeza", (0, 0, 133), (52, 46, 62), "Piel")
    for index in range(13):
        angle = math.pi * index / 12
        peter_piece("rulo", (28*math.cos(angle), -3, 135+29*math.sin(angle)),
                    (20, 32, 22), "Noche")
    for side in (-1, 1):
        for z in (118, 130, 145):
            peter_piece("rulo lateral", (side*27, 7, z), (18, 32, 24), "Noche")
        peter_piece("ojo entrecerrado", (side*11, -21, 140), (12, 6, 4), "Goma")
    peter_piece("rulo sobre la frente", (-15, -18, 149), (22, 23, 24), "Noche")
    peter_piece("nariz", (0, -22, 134), (11, 13, 11), "Piel")
    peter_piece("boca abierta", (0, -20, 121), (27, 12, 19), "Noche")
    peter_piece("dientes", (0, -26, 126), (19, 4, 4), "Marfil")
    tag(sign("PETER", (px, py-12, 192), 25, -90), WORKSHOP_PART)
    dialogue = tag(sign(PETER_LINE, (px, py, 282), 19, -90), WORKSHOP_PART, PETER_DIALOGUE)
    dialogue.set_actor_hidden_in_game(True)
    marker = tag(spawn(unreal.TargetPoint, "Taller de Peter listo", (x, y, 0),
                       folder="TallerPeter"), WORKSHOP_UPDATE)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar el taller de Peter.")


def upgrade_mud():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, MUD_UPDATE):
        return
    for name in (OLD_MUD_UPDATE, MUD_PART):
        for actor in game.get_all_actors_with_tag(world, name):
            actors.destroy_actor(actor)

    def surface(label, pos, size, mat, shape="Cube", **options):
        return tag(piece(label, pos, size, mat, shape, folder="Barro", **options), MUD_PART)

    length = MUD_END - MUD_START
    center = (MUD_START + MUD_END) / 2
    mud_rng = random.Random(33)
    surface("Barro húmedo", (center, MUD_Y, 4), (length, 1090, 4), "BarroHumedoV33")
    for side in (-1, 1):
        for i, px in enumerate(range(MUD_START+135, MUD_END-90, 153)):
            py = MUD_Y + side*(245 + 40*math.sin(i*.7))
            surface("Huella irregular", (px, py, 6.5+i*.06),
                    (295, 190, 3), "BarroHundido", "Cylinder")
            if i % 2 == 0:
                surface("Charco de barro", (px, py, 9),
                        (220, 139, 2), "BarroHumedoV33", "Cylinder")
                wave = surface("Reflejo ondulado del barro", (px, py, 11),
                               (75, 13, 1), "ReflejoBarroV33", "Cylinder", moving=True)
                tag(wave, MUD_PART, MUD_RIPPLE)
    for _ in range(28):
        px = mud_rng.uniform(MUD_START+90, MUD_END-90)
        py = MUD_Y + mud_rng.uniform(-495, 495)
        surface("Terrón de barro", (px, py, 6),
                (mud_rng.uniform(32, 100), mud_rng.uniform(22, 75), mud_rng.uniform(7, 21)),
                mud_rng.choice(("Barro", "BarroHumedoV33")), "Sphere")
    for i in range(12):
        drop = surface("Gota de barro", (center, MUD_Y, -60), (17, 13, 15),
                       "BarroHumedoV33", "Sphere", moving=True)
        tag(drop, MUD_PART, MUD_SPLASH)
        drop.set_actor_hidden_in_game(True)
    for side, yaw in ((-1, 180), (1, 0)):
        x = MUD_START - 260 if side < 0 else MUD_END + 180
        surface("Poste de aviso", (x, MUD_Y-620, 130), (23, 23, 260), "Madera")
        tag(sign("BARRO - DESPACIO", (x+side*13, MUD_Y-620, 265), 39, yaw), MUD_PART)
    marker = tag(spawn(unreal.TargetPoint, "Tramo de barro listo", (center, MUD_Y, 0),
                       folder="Barro"), MUD_UPDATE)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar el tramo de barro.")


def upgrade_route():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, ROUTE_UPDATE):
        return
    for name in (ROUTE_PART, OLD_ROUTE_UPDATE, "FB_PuenteRampaV18", "FB_PuenteRampaV19"):
        for actor in game.get_all_actors_with_tag(world, name):
            actors.destroy_actor(actor)

    def frame(start, end):
        dx, dy = end[0]-start[0], end[1]-start[1]
        length = math.hypot(dx, dy)
        return start, dx/length, dy/length, math.degrees(math.atan2(dy, dx))

    start, ux, uy, yaw = frame(*ROUTE[5:7])

    def at(along, side, height):
        return (start[0]+ux*along-uy*side, start[1]+uy*along+ux*side, height)

    def segment(label, along, side, height, size, mat, **options):
        actor = piece(label, at(along, side, height), size, mat, yaw=yaw,
                      folder="PuenteYRampa", **options)
        return tag(actor, ROUTE_PART)

    def slope(label, a, b, bottom, top, width, mat):
        pitch = math.atan2(top-bottom, b-a)
        thickness = 32
        segment(label, (a+b)/2 + thickness/2*math.sin(pitch), 0,
                (bottom+top)/2 - thickness/2*math.cos(pitch),
                (math.hypot(b-a, top-bottom), width, thickness), mat,
                pitch=math.degrees(pitch), solid=True)

    bridge_start, bridge_end = 450, 1990
    bridge_center = (bridge_start+bridge_end)/2
    bridge_length = bridge_end-bridge_start
    segment("Cauce del arroyo", bridge_center, 0, 7,
            (1450, 4600, 3), "ArroyoProfundoV33", shape="Cylinder")
    for along, side, span in ((840, -1420, 1100), (1570, 1470, 1110),
                              (1080, 1800, 880), (1390, -1790, 820)):
        segment("Meandro del arroyo", along, side, 8,
                (690, span, 3), "ArroyoProfundoV33", shape="Cylinder")
    stream_rng = random.Random(133)
    for _ in range(26):
        along = stream_rng.uniform(910, 1510)
        side = stream_rng.uniform(-1700, 1700)
        streak = segment("Espuma en movimiento", along, side, 11,
                         (stream_rng.uniform(6, 16), stream_rng.uniform(95, 300), 1),
                         stream_rng.choice(("CorrienteArroyo", "EspumaArroyoV33")),
                         shape="Cylinder", moving=True)
        tag(streak, ROUTE_PART, STREAM_FLOW)
    for side in (-1, 1):
        for _ in range(15):
            along = stream_rng.choice((650, 1760)) + stream_rng.uniform(-180, 180)
            across = side*stream_rng.uniform(620, 1930)
            segment("Piedra de la orilla", along, across, 9,
                    (stream_rng.uniform(55, 112), stream_rng.uniform(40, 100),
                     stream_rng.uniform(22, 52)), "Grava", shape="Sphere")

    slope("Subida al puente", 125, bridge_start, 0, 66, 1110, "Madera")
    segment("Tablero del puente", bridge_center, 0, 48,
            (bridge_length, 1110, 36), "Madera", solid=True)
    slope("Bajada del puente", bridge_end, 2330, 66, 0, 1110, "Madera")
    for i, along in enumerate(range(bridge_start+25, bridge_end-20, 58)):
        segment("Junta entre tablas", along, 0, 66.5, (4, 1095, 1), "Corteza")
        if i % 3 == 0:
            segment("Tabla gastada", along+27, 0, 66.1, (49, 1095, .4), "Crema")
    for side in (-1, 1):
        segment("Baranda", bridge_center, side*535, 177,
                (bridge_length, 26, 30), "Madera", solid=True)
        for along in range(bridge_start+20, bridge_end, 250):
            segment("Poste del puente", along, side*535, 113, (34, 34, 142), "Madera", solid=True)
        for along in (bridge_start+22, bridge_end-22):
            segment("Reflectante del puente", along, side*535, 191, (35, 36, 12), "Luz")

    # La rampa va en la recta siguiente y deja libre el giro después del puente.
    start, ux, uy, yaw = frame(*ROUTE[6:8])
    slope("Entrada a la rampa", 1100, 1450, 0, 48, RAMP_WIDTH, "Grava")
    grade = (RAMP_HEIGHT-48)/(RAMP_END-1450)
    slope("Rampa de salto", 1450, RAMP_END, 48, RAMP_HEIGHT, RAMP_WIDTH, "Grava")
    for along in range(1510, RAMP_END, 105):
        top = 48 + (along-1450)*grade
        for side in (-1, 1):
            segment("Marca de borde de rampa", along, side*490, top+3,
                    (64, 18, 4), "Luz", pitch=math.degrees(math.atan(grade)))
    for side in (-1, 1):
        segment("Poste de rampa", 850, side*630, 126, (22, 22, 252), "Madera")
        for along in (3420, 4100):
            segment("Marcador de aterrizaje", along, side*480, 25, (30, 30, 50), "Naranja")
    tag(sign("RAMPA - TOMÁ IMPULSO", at(835, -630, 264), 39, yaw+180), ROUTE_PART)

    banner = tag(sign("FELICITACIONES", (DROP[0]+400, DROP[1]+230, 555), 90, -90),
                 ROUTE_PART, DESTINATION_BANNER)
    banner.set_actor_hidden_in_game(True)
    marker = tag(spawn(unreal.TargetPoint, "Puente y rampa listos", (*ROUTE[5], 0),
                       folder="PuenteYRampa"), ROUTE_UPDATE)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar el puente y la rampa.")


def upgrade_landscape():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, LANDSCAPE_UPDATE):
        return
    for name in (OLD_LANDSCAPE_UPDATE, OLD_LANDSCAPE_PART, LANDSCAPE_PART):
        for actor in game.get_all_actors_with_tag(world, name):
            actors.destroy_actor(actor)

    start = game.get_all_actors_with_tag(world, "FB_Arranque")[0]
    start.set_actor_location(V(*START, 120), False, True)

    scenery = random.Random(218)
    for side in (-1, 1):
        for x in range(-5000, 39000, 4200):
            ridge_x = x + scenery.uniform(-1100, 1100)
            ridge_y = side * scenery.uniform(10700, 14500)
            width = scenery.uniform(4800, 7800)
            height = scenery.uniform(3500, 6900)
            tag(piece("Montaña boscosa", (ridge_x, ridge_y, -800),
                      (width, width*.9, height), scenery.choice(("Pino", "Pasto", "Copa")),
                      "Sphere", folder="Paisaje"), LANDSCAPE_PART)
            tag(piece("Ladera rocosa", (ridge_x+width*.18, ridge_y-side*width*.11, -850),
                      (width*.54, width*.58, height*.79), "Grava", "Sphere",
                      yaw=side*20, folder="Paisaje"), LANDSCAPE_PART)
            for _ in range(3):
                tree_x = x + scenery.uniform(-1200, 1200)
                tree_y = side * scenery.uniform(6500, 9000)
                height = scenery.uniform(550, 960)
                tag(piece("Pino de ladera", (tree_x, tree_y, height*.46),
                          (height*.45, height*.45, height), "Pino", "Cone",
                          folder="Paisaje"), LANDSCAPE_PART)
                tag(piece("Matorral de ladera", (tree_x+200, tree_y-side*210, 26),
                          (145, 116, 78), "Brote", "Sphere", folder="Paisaje"), LANDSCAPE_PART)

    marker = tag(spawn(unreal.TargetPoint, "Paisaje listo", (*START, 0),
                       folder="Paisaje"), LANDSCAPE_UPDATE)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar el paisaje.")


def upgrade_highway():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, CHECK_UPDATE):
        return
    for version_tag in (*OLD_CHECK_UPDATES, OLD_CHECK_PART, CHECK_PART):
        for actor in game.get_all_actors_with_tag(world, version_tag):
            actors.destroy_actor(actor)

    elevation = 0

    def put(label, pos, size, mat, shape="Cube", **options):
        x, y, z = pos
        return tag(piece(label, (x, y, z+elevation), size, mat, shape,
                         folder="Autopista", **options), CHECK_PART)

    def post(title, pos, size, yaw):
        x, y, z = pos
        return tag(sign(title, (x, y, z+elevation), size, yaw), CHECK_PART)

    heights = (0,)*6 + (HIGHWAY_HEIGHT,)*4 + (0,)*3
    first_elevated = heights.index(HIGHWAY_HEIGHT)
    headings = [math.atan2(b[1]-a[1], b[0]-a[0]) for a, b in zip(HIGHWAY, HIGHWAY[1:])]

    def rail_point(index, offset):
        incoming = headings[max(0, index-1)]
        outgoing = headings[min(index, len(headings)-1)]
        turn = math.atan2(math.sin(outgoing-incoming), math.cos(outgoing-incoming))
        angle = incoming + turn/2
        reach = offset / math.cos(turn/2)
        x, y = HIGHWAY[index]
        return (x - reach*math.sin(angle), y + reach*math.cos(angle), heights[index]+43)
    # Redondear los empalmes planos antes de marcar carriles. Cada disco
    # queda apenas por encima del tablero para evitar caras coplanares.
    for i in range(1, len(HIGHWAY)-1):
        if heights[i-1] == heights[i] == heights[i+1] and abs(headings[i]-headings[i-1]) > .01:
            ax, ay = HIGHWAY[i]
            put("Empalme redondeado de asfalto", (ax, ay, heights[i]-21.2),
                (1340, 1340, 46), "Asfalto", "Cylinder", solid=True)

    for index, (a, b) in enumerate(zip(HIGHWAY, HIGHWAY[1:])):
        dx, dy = b[0]-a[0], b[1]-a[1]
        length = math.hypot(dx, dy)
        yaw = math.degrees(math.atan2(dy, dx))
        ux, uy = dx/length, dy/length

        base, top = heights[index:index+2]
        grade = (top-base)/length
        pitch = math.degrees(math.atan(grade))

        def point(along, across, z):
            return (a[0]+along*ux-across*uy, a[1]+along*uy+across*ux,
                    base+along*grade+z)

        # El tablero del ramal termina al ras del cruce.
        overlap = 0 if index == 0 else 28
        deck_bias = min(index, 5)*.06
        put("Tablero elevado de autopista", point(length/2, 0, -22+deck_bias),
            (math.hypot(length, top-base)+overlap, 1340, 46),
            "Asfalto", yaw=yaw, pitch=pitch, solid=True)
        if base == top == HIGHWAY_HEIGHT:
            for along in range(600, int(length)-300, 1050):
                for side in (-1, 1):
                    put("Pilar de autopista", point(along, side*445, -177),
                        (95, 106, 325), "Grava")
        if index < first_elevated or max(base, top) > 0:
            for side in (-1, 1):
                start = rail_point(index, side*672)
                end = rail_point(index+1, side*672)
                rx, ry, rz = (end[k]-start[k] for k in range(3))
                rail_center = tuple((start[k]+end[k])/2 for k in range(3))
                put("Guardarraíl de autopista", rail_center,
                    (math.dist(start, end), 25, 76), "Acero",
                    yaw=math.degrees(math.atan2(ry, rx)),
                    pitch=math.degrees(math.atan2(rz, math.hypot(rx, ry))), solid=True)
                if index < first_elevated-1 or top == HIGHWAY_HEIGHT:
                    put("Unión de barrera", end, (30, 30, 76), "Acero", "Cylinder", solid=True)
        if index >= 5:
            for across in (-580, 580):
                put("Línea de borde", point(length/2, across, 3), (length-100, 13, 1),
                    "Marfil", yaw=yaw, pitch=pitch)
        # El cruce interior y los empalmes cortos quedan libres de líneas cruzadas.
        start_mark = 170
        for along in range(start_mark, int(length)-130, 310):
            put("Línea de carril", point(along, 0, 3), (110, 15, 1), "Luz", yaw=yaw, pitch=pitch)
        # Despejar solamente vegetación y piedras generadas que invaden el asfalto.
        for actor in actors.get_all_level_actors():
            label = actor.get_actor_label()
            if not label.startswith(("Pino -", "Piedra")):
                continue
            if str(actor.get_folder_path()) not in ("FleteBosque/Arboles", "FleteBosque/Bosque"):
                continue
            center = actor.get_actor_location()
            ox, oy = center.x-a[0], center.y-a[1]
            along, across = ox*ux+oy*uy, -ox*uy+oy*ux
            if -160 <= along <= length+160 and abs(across) <= 830:
                actors.destroy_actor(actor)

    terminal = HIGHWAY[-1]
    heading = math.atan2(terminal[1]-HIGHWAY[-2][1], terminal[0]-HIGHWAY[-2][0])
    ux, uy = math.cos(heading), math.sin(heading)
    put("Retorno asfaltado", (terminal[0]+235*ux+200*uy,
                              terminal[1]+235*uy-200*ux, 1.5),
        (1370, 1300, 4), "Asfalto", "Cylinder", yaw=math.degrees(heading))

    elevation = HIGHWAY_HEIGHT
    x, y = CHECK_X, CHECK_Y
    for side in (-1, 1):
        put("Guardarraíl del control", (x, y+side*700, 63), (3000, 42, 90),
            "Acero", solid=True)
        for along in range(-1440, 1450, 320):
            put("Soporte de guardarraíl", (x+along, y+side*700, 49),
                (17, 18, 98), "Acero")
    tag(put("Brazo levadizo blanco", (x, y, 58), (64, 64, 1420),
            "BarreraBlancaV56", "Cylinder", roll=90, solid=True, moving=True),
        CHECK_PART, CHECK_GATE)
    for side in (-1, 1):
        put("Guía de la barrera levadiza", (x, y+side*705, 230), (83, 44, 460),
            "Acero")
    for across in range(-600, 601, 200):
        tag(put("Franja roja del brazo levadizo", (x, y+across, 58),
                (65, 65, 108), "BarreraRojaV56", "Cylinder", roll=90, moving=True),
            CHECK_PART, CHECK_GATE)
    for across in (-505, -260, 260, 505):
        put("Cono de control", (x-480, y+across, 31), (46, 46, 59), "Naranja", "Cone")
        put("Banda reflectante del cono", (x-480, y+across, 23),
            (32, 32, 7), "Marfil", "Cylinder")
    post("CONTROL POLICIAL", (x-1050, y+530, 253), 43, 180)
    post("ALTO", (x-61, y+490, 150), 45, 180)

    # Rampa alineada con el carril izquierdo. El labio queda antes de la barrera.
    ramp_start, ramp_end = x-920, x-220
    ramp_y, ramp_base, ramp_top = y-350, 1, 156
    ramp_width, thickness = 445, 24
    ramp_pitch = math.atan2(ramp_top-ramp_base, ramp_end-ramp_start)
    put("Rampa de salto del control",
        ((ramp_start+ramp_end)/2 + thickness/2*math.sin(ramp_pitch), ramp_y,
         (ramp_base+ramp_top)/2 - thickness/2*math.cos(ramp_pitch)),
        (math.hypot(ramp_end-ramp_start, ramp_top-ramp_base), ramp_width, thickness),
        "Asfalto", pitch=math.degrees(ramp_pitch), solid=True)
    for edge in (-1, 1):
        for offset in (125, 325, 525, 650):
            z = ramp_base + offset*math.tan(ramp_pitch)
            put("Marca amarilla de la rampa",
                (ramp_start+offset, ramp_y+edge*189, z+2),
                (78, 15, 2), "Luz", pitch=math.degrees(ramp_pitch))
    post("TOMÁ ENVIÓN", (x-1010, y-610, 192), 29, 180)

    # Patrullero estacionado dentro de la banquina derecha.
    px, py = x-255, y+480
    put("Patrullero - carrocería", (px, py, 68), (435, 166, 64), "Marfil", solid=True)
    put("Patrullero - capó azul", (px+141, py, 102), (136, 160, 11), "Azul")
    put("Patrullero - techo", (px-20, py, 146), (166, 154, 14), "Marfil")
    put("Patrullero - cabina", (px-20, py, 122), (157, 138, 41), "VidrioF100")
    for side in (-1, 1):
        put("Patrullero - franja azul", (px, py+side*84, 82), (423, 4, 20), "Azul")
        for along in (-135, 135):
            put("Patrullero - cubierta", (px+along, py+side*76, 34), (67, 67, 20),
                "Goma", "Cylinder", roll=90)
            put("Patrullero - llanta", (px+along, py+side*88, 34), (35, 35, 4),
                "Acero", "Cylinder", roll=90)
        put("Patrullero - faro", (px+219, py+side*54, 77), (5, 39, 19), "FaroF100")
        put("Patrullero - luz trasera", (px-219, py+side*54, 77), (5, 30, 19), "FrenoF100")
        post("POLICÍA", (px-22, py+side*87, 91), 17, side*90)
    put("Patrullero - soporte de baliza", (px-15, py, 157), (28, 112, 11), "Goma")
    put("Patrullero - baliza azul", (px-15, py-27, 167), (27, 53, 15), "AzulSirena")
    put("Patrullero - baliza roja", (px-15, py+27, 167), (27, 53, 15), "RojoSirena")

    for label, offset, size, mat, shape in (
        ("Torso", (0, 0, 91), (37, 53, 63), "Azul", "Sphere"),
        ("Cabeza", (-6, 0, 140), (35, 40, 43), "Piel", "Sphere"),
        ("Gorra", (-8, 0, 160), (44, 45, 17), "Noche", "Sphere"),
        ("Visera", (-29, 0, 155), (27, 37, 5), "Noche", "Cube"),
        ("Pierna izquierda", (0, -13, 42), (25, 23, 64), "Noche", "Cube"),
        ("Pierna derecha", (0, 13, 42), (25, 23, 64), "Noche", "Cube"),
        ("Bota izquierda", (-8, -13, 12), (42, 26, 22), "Goma", "Sphere"),
        ("Bota derecha", (-8, 13, 12), (42, 26, 22), "Goma", "Sphere"),
        ("Brazo alzado", (-11, -32, 117), (22, 24, 57), "Azul", "Sphere"),
        ("Palma de alto", (-15, -32, 148), (11, 20, 21), "Piel", "Sphere"),
        ("Brazo derecho", (0, 32, 91), (21, 21, 54), "Azul", "Sphere"),
        ("Chapa", (-19, 13, 109), (3, 9, 9), "Luz", "Cube"),
    ):
        ox, oy, oz = offset
        part = put("Policía - " + label, (x-145+ox, y+326+oy, oz), size,
                   mat, shape, moving=True)
        tag(part, CHECK_PART, CHECK_OFFICER)
    dialogue = post("CONTROL VEHICULAR,\nPRESENTAR VTV.", (x-145, y+326, 295), 31, 180)
    tag(dialogue, CHECK_PART, CHECK_TEXT)
    dialogue.set_actor_hidden_in_game(True)
    tag(spawn(unreal.TargetPoint, "Control policial listo", (x, y, 0), folder="Autopista"),
        CHECK_PART, CHECK_UPDATE)
    if not levels.save_current_level():
        for actor in game.get_all_actors_with_tag(world, CHECK_UPDATE):
            actors.destroy_actor(actor)
        raise RuntimeError("Unreal no pudo guardar el control policial.")


def tunnel_entrance():
    ax, ay = ROUTE[1]
    bx, by = TUNNEL_APPROACH
    entry_x = BEER_SPOTS[1][0] - 250
    entry_y = ay + (by-ay)*(entry_x-ax)/(bx-ax)
    return entry_x, entry_y, math.atan2(by-ay, bx-ax)


def upgrade_tunnel():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, TUNNEL_READY):
        return
    for name in (*OLD_TUNNEL_TAGS, TUNNEL_PART):
        for actor in game.get_all_actors_with_tag(world, name):
            actors.destroy_actor(actor)

    west, east, south = TUNNEL_WEST, TUNNEL_EAST, TUNNEL_SOUTH
    half_width, wall, ceiling, slab = 670, 48, 465, 65
    outer = half_width + wall
    yaw = math.degrees(TUNNEL_YAW)

    def box(label, position, size, mat, solid=True):
        return tag(piece(label, tunnel_point(*position), size, mat,
                         yaw=yaw, solid=solid, folder="Tunel"), TUNNEL_PART)

    # La entrada sigue el tramo de tierra donde está la birra de ruta.
    bx, by = TUNNEL_APPROACH
    entry_x, entry_y, approach_yaw = tunnel_entrance()
    entry = (entry_x, entry_y)
    miter = math.tan((TUNNEL_YAW-approach_yaw)/2)
    normal = (-math.sin(approach_yaw), math.cos(approach_yaw))

    def access_span(label, start, end, z, width, thickness, mat, *, solid=True, extra=0):
        dx, dy = end[0]-start[0], end[1]-start[1]
        return tag(piece(label, ((start[0]+end[0])/2, (start[1]+end[1])/2, z),
                         (math.hypot(dx, dy)+extra, width, thickness), mat,
                         yaw=math.degrees(math.atan2(dy, dx)), solid=solid,
                         folder="Tunel"), TUNNEL_PART)

    for offset in (outer-wall/2, -outer+wall/2):
        start = (entry_x+normal[0]*offset, entry_y+normal[1]*offset)
        end = tunnel_point(west+offset*miter, offset)
        access_span("Pared de la entrada", start, end, ceiling/2, wall, ceiling,
                    "Grava", extra=4)
    access_span("Techo de la entrada", entry, (bx, by), ceiling+slab/2+.5,
                2*outer, slab+1, "TunelHormigon", extra=108)
    access_span("Asfalto de la entrada", entry, (bx, by), 4.5, 2*half_width,
                4, "Asfalto", solid=False, extra=106)

    # Tres paredes del camino principal. La pared sur se interrumpe
    # justamente en el ancho libre del ramal.
    for start, end, edge in ((west, east, half_width),
                             (west, -half_width, -half_width-wall),
                             (half_width, east, -half_width-wall)):
        if start == west:
            start += (edge+wall/2)*miter
        box("Pared del camino al taller", ((start+end)/2, edge+wall/2, ceiling/2),
            (end-start, wall, ceiling), "Grava")

    for side in (-1, 1):
        box("Pared del ramal a la autopista",
            (side*(half_width+wall/2), (south-half_width)/2, ceiling/2),
            (wall, -half_width-south, ceiling), "Grava")

    box("Losa del camino al taller", ((west+east)/2, 0, ceiling+slab/2),
        (east-west, 2*outer, slab), "TunelHormigon")
    box("Losa del ramal a la autopista", (0, (south-outer)/2, ceiling+slab/2),
        (2*outer, -outer-south, slab), "TunelHormigon")

    # El terreno del mapa ya aporta la colisión del piso. Estas dos
    # superficies solo cambian el acabado, sin escalones en los portales.
    box("Piso del camino al taller", ((west+east)/2, 0, 4),
        (east-west, 2*half_width, 4), "Asfalto", solid=False)
    box("Piso del ramal a la autopista", (0, (south-half_width)/2, 4),
        (2*half_width, -half_width-south, 4), "Asfalto", solid=False)

    lights = [tunnel_point(along, across) for along, across in
              ((west+400, 0), (west+1180, 0), (-510, 0), (east-320, 0), (0, south+335))]
    lights.extend((entry_x+(bx-entry_x)*t, entry_y+(by-entry_y)*t, 0)
                  for t in (.16, .42, .68, .88))
    for px, py, _ in lights:
        tag(piece("Luminaria", (px, py, ceiling-9), (105, 35, 12), "Luz",
                  yaw=yaw, folder="Tunel"), TUNNEL_PART)
        lamp = tag(spawn(unreal.PointLight, "Luz del túnel",
                         (px, py, ceiling-40), folder="Tunel"), TUNNEL_PART)
        bulb = lamp.get_component_by_class(unreal.PointLightComponent)
        bulb.set_mobility(unreal.ComponentMobility.MOVABLE)
        bulb.set_intensity(2200)
        bulb.set_light_color(unreal.LinearColor(1, .86, .68, 1), False)

    tag(sign("TÚNEL DEL FLETE",
             (entry_x-58*math.cos(approach_yaw), entry_y-58*math.sin(approach_yaw),
              ceiling+slab/2), 37, math.degrees(approach_yaw)+180), TUNNEL_PART)
    for title, pos, angle in (
        ("TALLER DE PETER", (east-12, 0, ceiling-66), 180),
        ("AUTOPISTA", (0, south+14, ceiling-66), 90),
    ):
        tag(sign(title, tunnel_point(*pos), 37, yaw+angle), TUNNEL_PART)

    marker = tag(spawn(unreal.TargetPoint, "Túnel en T listo", tunnel_point(0, 0),
                       folder="Tunel"), TUNNEL_READY)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar el túnel en T.")


def upgrade_tunnel_warning():
    world = editor.get_editor_world()
    ready = "FB_SenalBifurcacionV30"
    part = "FB_PiezaSenalBifurcacionV30"
    if game.get_all_actors_with_tag(world, ready):
        return
    for actor in game.get_all_actors_with_tag(world, part):
        actors.destroy_actor(actor)

    x, y, heading = tunnel_entrance()
    ux, uy = math.cos(heading), math.sin(heading)
    x, y = x-420*ux-810*uy, y-420*uy+810*ux

    def placard(label, depth, z, size, mat, roll=0):
        return tag(piece(label, (x+depth*ux, y+depth*uy, z), size, mat,
                         yaw=math.degrees(heading), roll=roll, folder="Tunel"), part)

    yellow, black = "AmarilloSenalTunel", "NegroSenalTunel"
    placard("Poste de la señal de bifurcación", 4, 126, (7, 8, 252), "Acero")
    placard("Rombo amarillo", 0, 245, (6, 106, 106), yellow, 45)
    placard("Marco negro", -3, 245, (1, 98, 98), black, 45)
    placard("Fondo amarillo", -4, 245, (1, 92, 92), yellow, 45)
    placard("Símbolo T - travesaño", -5, 264, (1, 72, 14), black)
    placard("Símbolo T - pie", -5, 228, (1, 14, 58), black)

    marker = tag(spawn(unreal.TargetPoint, "Señal de bifurcación lista", (x, y, 0),
                       folder="Tunel"), ready)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar la señal de bifurcación.")


def traffic_route(use_highway, reverse=False):
    heights = (0,)*6 + (HIGHWAY_HEIGHT,)*4 + (0,)*3
    entry = (*tunnel_entrance()[:2], 0)
    junction = tunnel_point(0, 0)
    peter = [tunnel_point(TUNNEL_EAST, 0), (*ROUTE[3], 0),
             (14800, 3800, 0), (*BYPASS[-1], 0)]
    bypass = [(x, y, 0) for x, y in BYPASS[3:]]
    tunnel = [*((x, y, 0) for x, y in reversed(TUNNEL_BYPASS_LINK[:-1])),
              entry, (*TUNNEL_APPROACH, 0), junction]
    if use_highway:
        highway = [(x, y, z) for (x, y), z in zip(HIGHWAY, heights)]
        tip = highway[-1]
        prev = highway[-2]
        length = math.dist(tip, prev)
        ux, uy = (tip[0]-prev[0])/length, (tip[1]-prev[1])/length
        turn = [(tip[0]+dx*ux-dy*uy, tip[1]+dx*uy+dy*ux, 0)
                for dx, dy in ((430, 0), (530, -420), (0, -420))]
        nodes = [bypass[0], *tunnel, *highway, *turn, *reversed(highway[:-1]),
                 junction, *peter, *reversed(bypass[1:-1])]
    else:
        nodes = [*bypass, *reversed(peter[:-1]), *reversed(tunnel)]
        if reverse:
            nodes.reverse()

    # Convertir cada eje del camino a su carril antes de redondear las esquinas.
    lanes = []
    for i, (x, y, z) in enumerate(nodes):
        before, after = nodes[i-1], nodes[(i+1)%len(nodes)]
        incoming = math.atan2(y-before[1], x-before[0])
        outgoing = math.atan2(after[1]-y, after[0]-x)
        turn = math.atan2(math.sin(outgoing-incoming), math.cos(outgoing-incoming))
        angle = incoming+turn/2
        offset = 210/max(.67, math.cos(turn/2))
        lanes.append((x-math.sin(angle)*offset, y+math.cos(angle)*offset, z))
        if use_highway and (x, y) in ((20700, -2150), (28200, -2150)):
            forward = (after[0]-before[0]) > 0
            near, far = (CHECK_X-1450, CHECK_X+1450) if forward else (CHECK_X+1450, CHECK_X-1450)
            if (forward and x < CHECK_X) or (not forward and x > CHECK_X):
                lane_y = CHECK_Y+(320 if forward else 105)
                lanes.extend(((near, lane_y, HIGHWAY_HEIGHT), (far, lane_y, HIGHWAY_HEIGHT)))

    points = []
    for i, corner in enumerate(lanes):
        before, after = lanes[i-1], lanes[(i+1)%len(lanes)]
        approach, departure = math.dist(before, corner), math.dist(after, corner)
        if min(approach, departure) < .01:
            continue
        at_tunnel_fork = 3850 < corner[0] < 5600 and 620 < corner[1] < 2200
        trim = .41 if at_tunnel_fork else .25
        radius = 390 if at_tunnel_fork else 270
        cut = min(radius, approach*trim, departure*trim)
        start = tuple(c+(p-c)*cut/approach for p,c in zip(before, corner))
        end = tuple(c+(p-c)*cut/departure for p,c in zip(after, corner))
        for j in range(7):
            t = j/6
            points.append(tuple((1-t)**2*a+2*t*(1-t)*b+t*t*c
                                for a,b,c in zip(start, corner, end)))
    segments = []
    total = 0.0
    for a, b in zip(points, points[1:]+points[:1]):
        length = math.dist(a, b)
        if length > .01:
            segments.append((total, total+length, a, b))
            total += length
    return total, segments


def traffic_position(route, distance):
    total, segments = route
    station = distance % total
    for start, end, a, b in segments:
        if station < end:
            t = (station-start)/(end-start)
            dx, dy, dz = (b[k]-a[k] for k in range(3))
            length = math.hypot(dx, dy)
            return (a[0]+t*dx, a[1]+t*dy, a[2]+t*dz, dx/length, dy/length,
                    math.degrees(math.atan2(dz, length)))


def traffic_schedule(index):
    route = traffic_route(index >= 4, reverse=index in (1, 3))
    fractions = (.12, .19, .63, .71, .24, .56, .86)
    speed = 1030 if index < 4 else 1160
    return route, route[0]*fractions[index], speed


def upgrade_bypass():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, BYPASS_READY):
        return
    for name in ("FB_DesvioListoV34", "FB_DesvioListoV35", "FB_DesvioListoV36", "FB_DesvioListoV37", "FB_DesvioListoV38", BYPASS_PART):
        for actor in game.get_all_actors_with_tag(world, name):
            actors.destroy_actor(actor)

    def put(label, position, size, mat, shape="Cube", **options):
        return tag(piece(label, position, size, mat, shape,
                         folder="DesvioConTrafico", **options), BYPASS_PART)

    # Pavimentar la aproximación recta hasta el túnel para que el desvío
    # nazca de la misma calzada.
    portal = tunnel_entrance()[:2]
    approach = ((BYPASS[0][0]-490, ROUTE[1][1]), ROUTE[1], portal)
    for i, (a, b) in enumerate(zip(approach, approach[1:])):
        dx, dy = b[0]-a[0], b[1]-a[1]
        length = math.hypot(dx, dy)
        yaw = math.degrees(math.atan2(dy, dx))
        put("Acceso asfaltado al túnel", ((a[0]+b[0])/2, (a[1]+b[1])/2, 2.35+i*.08),
            (length+190, 1180, 5), "Asfalto", yaw=yaw)

    for i, (a, b) in enumerate(zip(TUNNEL_BYPASS_LINK, TUNNEL_BYPASS_LINK[1:])):
        dx, dy = b[0]-a[0], b[1]-a[1]
        put("Conexión directa al desvío", ((a[0]+b[0])/2, (a[1]+b[1])/2, 2.24+i*.03),
            (math.hypot(dx, dy)+235, 910, 5), "Asfalto",
            yaw=math.degrees(math.atan2(dy, dx)))

    headings = [math.atan2(b[1]-a[1], b[0]-a[0]) for a, b in zip(BYPASS, BYPASS[1:])]

    def overlap_at(i, width):
        if not 0 < i < len(headings):
            return 0
        delta = headings[i]-headings[i-1]
        turn = abs(math.atan2(math.sin(delta), math.cos(delta)))
        return width*.5*math.tan(turn*.5)+8

    scenery = [a for a in actors.get_all_level_actors()
               if str(a.get_folder_path()) in ("FleteBosque/Arboles", "FleteBosque/Bosque")
               and a.get_actor_label().startswith(("Pino -", "Piedra"))]
    cleared = set()
    for i, (a, b) in enumerate(zip(BYPASS, BYPASS[1:])):
        length = math.dist(a, b)
        ux, uy = (b[0]-a[0])/length, (b[1]-a[1])/length
        yaw = math.degrees(math.atan2(uy, ux))
        width = 990
        before = overlap_at(i, width)
        after = overlap_at(i+1, width)
        middle = (length + after - before)/2
        put("Calzada continua del desvío",
            (a[0]+middle*ux, a[1]+middle*uy, 2.55+i*.065),
            (length+before+after, width, 5), "Asfalto", yaw=yaw)
        # Las primeras marcas comienzan una vez que los caminos se separan.
        for along in range(270 if i >= 3 else int(length), int(length)-180, 345):
            put("Línea central", (a[0]+along*ux, a[1]+along*uy, 6.5),
                (130, 14, 2), "Luz", yaw=yaw)
        for index, actor in enumerate(scenery):
            p = actor.get_actor_location()
            along = min(length, max(0, (p.x-a[0])*ux+(p.y-a[1])*uy))
            if math.hypot(p.x-a[0]-along*ux, p.y-a[1]-along*uy) < 765:
                cleared.add(index)
    for i in sorted(cleared):
        actors.destroy_actor(scenery[i])
    tag(sign("DESVÍO · TRÁNSITO EN AMBOS SENTIDOS", (2920, 1420, 260), 37, 180),
        BYPASS_PART)

    # Nombre, pintura, largo, ancho, altura de cintura, radio de rueda,
    # distancia de ejes, centro y largo de cabina, altura de techo, silueta.
    models = (
        ("Beetle", "Marfil", 416, 181, 86, 34, 254, -10, 233, 149, "redondo"),
        ("206 CC", "PinturaAzul", 384, 172, 79, 31, 244, 0, 176, 133, "abierto"),
        ("Civic", "PlataTrafico", 451, 177, 86, 32, 267, -11, 255, 143, "sedan"),
        ("Ka", "ChampanTrafico", 362, 165, 85, 30, 234, -22, 205, 141, "redondo"),
        ("147", "Marfil", 360, 155, 84, 29, 222, -29, 199, 145, "hatch"),
        ("125", "TurquesaTrafico", 422, 166, 87, 32, 251, -9, 214, 144, "clasico"),
        ("Chevy", "NegroTrafico", 472, 188, 83, 34, 275, -25, 207, 137, "coupe"),
    )
    for i, (name, paint, length, width, belt, tire, wheelbase, cabin_x,
            cabin_length, roof, style) in enumerate(models):
        route, distance, _ = traffic_schedule(i)
        x, y, z, ux, uy, pitch = traffic_position(route, distance)
        yaw = math.degrees(math.atan2(uy, ux))
        root = tag(spawn(unreal.TargetPoint, f"Tránsito {name} {i}", (x, y, z),
                         R(yaw=yaw), folder="DesvioConTrafico"), BYPASS_PART, TRAFFIC_CAR)
        root.get_editor_property("root_component").set_mobility(unreal.ComponentMobility.MOVABLE)

        base_z = z

        def detail(label, offset, size, mat, shape="Cube", **options):
            dx, dy, z = offset
            actor = put(f"{name} - {label}", (x+dx*ux-dy*uy, y+dx*uy+dy*ux, base_z+z),
                        size, mat, shape, yaw=yaw, moving=True, **options)
            if not actor.attach_to_actor(root, "", *attach_rules, False):
                raise RuntimeError(f"No se pudo montar {label} en {name}.")
            return actor

        rounded = style in ("redondo", "abierto", "sedan")
        trim = "CromoF100" if style in ("clasico", "coupe") else "Goma"
        nose = length/2
        half = width/2
        body_shape = "Sphere" if rounded else "Cube"
        detail("Carrocería baja", (0, 0, 48), (length-17, width-20, 51), paint, body_shape)
        detail("Laterales y puertas", (0, 0, belt-23),
               (length*(1.0 if rounded else .96), width, 46), paint, body_shape)
        if rounded:
            detail("Zócalo", (0, 0, 40), (wheelbase-25, width-15, 32), paint)
        for end in (-1, 1):
            detail("Paragolpes", (end*(nose-11), 0, 48), (15, width-19, 12), trim, body_shape)
            detail("Patente", (end*(nose-3), 0, 52), (3, 31, 9), "Crema")
            deck_x = end*(nose-64)
            detail("Capó" if end > 0 else "Baúl", (deck_x, 0, belt-7),
                   (128, width-22, 31 if rounded else 16), paint, body_shape,
                   pitch=-6*end if style in ("sedan", "abierto") else 0)
        detail("Parrilla delantera", (nose-8, 0, 62), (10, width*.57, 18), trim, body_shape)

        cabin_height = roof-belt
        if style == "abierto":
            detail("Interior abierto", (0, 0, belt-5), (146, width-37, 12), "Goma")
            detail("Parabrisas inclinado", (63, 0, belt+26),
                   (7, width-35, 66), "VidrioF100", pitch=36)
            for side in (-1, 1):
                detail("Marco del parabrisas", (63, side*(half-19), belt+26),
                       (10, 7, 70), trim, pitch=36)
                detail("Asiento", (-31, side*37, belt+12), (36, 35, 43), "Goma", "Sphere")
                detail("Apoyacabezas", (-38, side*37, belt+37), (17, 25, 21), "Goma", "Sphere")
        else:
            canopy = "Sphere" if style in ("redondo", "sedan", "coupe") else "Cube"
            detail("Cristales de la cabina", (cabin_x, 0, belt+cabin_height*.35),
                   (cabin_length, width-29, cabin_height+13), "VidrioF100", canopy)
            detail("Techo pintado", (cabin_x-7, 0, roof-7),
                   (cabin_length*(.68 if rounded else .78), width-37, 21), paint, canopy)
            if canopy == "Cube":
                detail("Parabrisas", (cabin_x+cabin_length/2+8, 0, belt+19),
                       (6, width-33, 52), "VidrioF100", pitch=30)
            for side in (-1, 1):
                detail("Pilar central", (cabin_x-12, side*(half-16), belt+cabin_height*.35),
                       (7, 4, cabin_height*.69), trim)

        for side in (-1, 1):
            for axle in (-wheelbase/2, wheelbase/2):
                if style == "redondo":
                    detail("Guardabarros redondeado", (axle, side*(half-14), tire+14),
                           (tire*2.55, 46, tire*2.25), paint, "Sphere")
                wheel = detail("Neumático", (axle, side*(half-2), tire), (2*tire, 2*tire, 25),
                               "Goma", "Cylinder", roll=90)
                tag(wheel, BYPASS_PART, f"FB_NeumaticoV37_{i}")
                detail("Llanta", (axle, side*(half+11), tire),
                       (tire*1.36, tire*1.36, 4), trim if style == "hatch" else "CromoF100",
                       "Cylinder", roll=90)
                detail("Centro de llanta", (axle, side*(half+14), tire),
                       (14, 14, 3), "Acero", "Cylinder", roll=90)
                for angle in (0, 60, 120):
                    spoke = detail("Rayo de llanta", (axle, side*(half+15), tire),
                                   (tire*1.22, 3, 3), "Marfil", pitch=angle)
                    tag(spoke, BYPASS_PART, f"FB_RayoV37_{i}_{angle}")
            detail("Faro delantero", (nose-14, side*(half-27), belt-5),
                   (19, 31 if style != "clasico" else 38, 23), "FaroF100", body_shape)
            detail("Óptica trasera", (-nose+13, side*(half-23), belt-9),
                   (16, 33, 18), "FrenoF100", body_shape)
            detail("Espejo", (cabin_x+cabin_length*.36, side*(half+7), belt+7),
                   (20, 17, 13), trim, "Sphere")
            detail("Manija", (cabin_x-27, side*(half-1), belt-14),
                   (19, 4, 6), trim)
            if style in ("sedan", "clasico"):
                detail("Manija trasera", (cabin_x-93, side*(half-1), belt-14),
                       (18, 4, 6), trim)
            if style == "coupe":
                detail("Franja lateral blanca", (0, side*half, belt-23),
                       (length-36, 3, 8), "Marfil")
                detail("Franja lateral roja", (0, side*(half+2), belt-23),
                       (length-44, 2, 3), "RojoF100")
        exhaust_y = -width*.32
        detail("Pico de escape", (-nose-1, exhaust_y, 31), (12, 9, 9), "CromoF100")
        emitter = detail("Boca del escape", (-nose-9, exhaust_y, 31), (1, 1, 1), "Goma")
        tag(emitter, BYPASS_PART, f"FB_EscapeV37_{i}")
        for _ in range(4):
            puff = put("Humo de escape", (x, y, -200), (5, 5, 5),
                       "HumoNegro", "Sphere", moving=True)
            tag(puff, BYPASS_PART, f"FB_HumoAutoV37_{i}")

    marker = tag(spawn(unreal.TargetPoint, "Desvío con tránsito listo", (*BYPASS[0], 0),
                       folder="DesvioConTrafico"), BYPASS_READY)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar el desvío.")


def upgrade_station():
    world = editor.get_editor_world()
    ready, part = "FB_EstacionListaV41", "FB_PiezaEstacionV41"
    if game.get_all_actors_with_tag(world, ready):
        return
    for actor in game.get_all_actors_with_tag(world, part):
        actors.destroy_actor(actor)

    x, y = STATION_X, STATION_Y

    def put(label, offset, size, mat, shape="Cube", **options):
        dx, dy, z = offset
        return tag(piece(label, (x+dx, y+dy, z), size, mat, shape,
                         folder="EstacionDeServicio", **options), part)

    def title(label, dx, dy, z, size, yaw=-90):
        return tag(sign(label, (x+dx, y+dy, z), size, yaw), part)

    for actor in actors.get_all_level_actors():
        if str(actor.get_folder_path()) not in ("FleteBosque/Arboles", "FleteBosque/Bosque"):
            continue
        if actor.get_actor_label().startswith(("Pino -", "Piedra")):
            p = actor.get_actor_location()
            if abs(p.x-x) < 1780 and -1760 < p.y-y < 1160:
                actors.destroy_actor(actor)

    put("Playa asfaltada", (0, -50, 3), (3300, 2180, 6), "Asfalto")
    for side in (-1, 1):
        put("Acceso asfaltado a la estación", (side*1140, -1290, 3.2),
            (650, 950, 6), "Asfalto", yaw=side*9)
        for offset in (-160, 160):
            put("Línea de acceso", (side*1140+offset, -1340, 7), (13, 520, 2), "Marfil")
    title("ESTACIÓN EL FLETE", -1150, -1270, 505, 53, 180)
    put("Poste cartel de estación", (-1150, -1250, 240), (30, 30, 480), "Acero")

    put("Marquesina de los surtidores", (0, -655, 442), (2310, 635, 75), "LocalVidrio")
    for side in (-1, 1):
        put("Neón de la marquesina", (0, -655+side*320, 449),
            (2290, 10, 20), "LocalNeonCian")
        put("Borde rosa de la marquesina", (side*1157, -655, 449),
            (10, 633, 17), "LocalNeonRosa")
    title("ESTACIÓN EL FLETE", 0, -980, 454, 62)
    for dx in STATION_PUMPS:
        put("Isla", (dx, -655, 11), (340, 150, 22), "Grava")
        put("Columna de marquesina", (dx+127, -655, 226), (42, 54, 430), "Acero", solid=True)
        put("Surtidor", (dx, -655, 94), (84, 64, 144), "LocalRojo", solid=True)
        put("Panel del surtidor", (dx, -690, 125), (58, 10, 37), "LocalVidrio")
        put("Pantalla del surtidor", (dx, -696, 130), (34, 4, 12), "LocalNeonCian")
        put("Manguera", (dx+46, -650, 83), (13, 15, 94), "Goma", "Cylinder")
        put("Pico del surtidor", (dx+49, -668, 127), (14, 29, 14), "Acero")
        lamp = tag(spawn(unreal.PointLight, "Luz de surtidor",
                         (x+dx, y-655, 385), folder="EstacionDeServicio"), part)
        bulb = lamp.get_component_by_class(unreal.PointLightComponent)
        bulb.set_mobility(unreal.ComponentMobility.MOVABLE)
        bulb.set_intensity(2450)
        bulb.set_light_color(unreal.LinearColor(.58, .85, 1, 1), False)

    rooms = ((-920, 1170, "MINIMERCADO"), (90, 705, "HOMBRES"), (880, 705, "MUJERES"))
    for cx, width, label in rooms:
        door = 220 if cx == -920 else 175
        put("Piso " + label, (cx, 414, 8), (width, 840, 12), "Marfil", solid=True)
        put("Pared trasera " + label, (cx, 813, 160), (width, 35, 320), "LocalCrema", solid=True)
        put("Techo " + label, (cx, 403, 335), (width+40, 858, 45), "LocalVidrio")
        for side in (-1, 1):
            put("Pared lateral " + label, (cx+side*(width/2-16), 406, 160),
                (32, 812, 320), "LocalCrema", solid=True)
            front = (width-door)/2
            put("Frente " + label, (cx+side*(door/2+front/2), 2, 157),
                (front, 34, 314), "LocalCrema", solid=True)
        put("Dintel abierto " + label, (cx, 2, 282), (door+10, 44, 76), "LocalVidrio")
        put("Neón " + label, (cx, -25, 332), (width, 10, 13), "LocalNeonRosa")
        title(label, cx, -25, 284, 46)
        lamp = tag(spawn(unreal.PointLight, "Luz interior " + label,
                         (x+cx, y+385, 272), folder="EstacionDeServicio"), part)
        bulb = lamp.get_component_by_class(unreal.PointLightComponent)
        bulb.set_mobility(unreal.ComponentMobility.MOVABLE)
        bulb.set_intensity(3450)

    for row in (260, 445, 635):
        put("Estantería de minimercado", (-1170, row, 56), (385, 77, 92), "LocalVidrio", solid=True)
        for i in range(9):
            put("Productos de góndola", (-1330+i*38, row, 114), (21, 25, 23+i%3*6),
                ("Naranja", "LocalRojo", "Verde")[i%3])
    put("Mostrador", (-590, 635, 62), (245, 97, 101), "LocalCrema", solid=True)
    put("Caja registradora", (-590, 635, 124), (53, 40, 26), "Noche")
    for cx in (90, 880):
        put("Tabique del sanitario", (cx, 599, 126), (20, 365, 225), "LocalCrema", solid=True)
        for side, label in ((-1, "Inodoro"), (1, "Bidet")):
            dx = cx+side*165
            put(label + " pedestal", (dx, 687, 27), (39, 48, 52), "Marfil", "Cylinder")
            put(label + " taza de porcelana", (dx, 678, 52), (58, 75, 30), "Marfil", "Sphere")
            put(label + " interior", (dx, 670, 65), (39, 48, 4), "LocalVidrio", "Sphere")
            if side < 0:
                put("Depósito del inodoro", (dx, 737, 77), (52, 25, 62), "Marfil")
            else:
                put("Boquilla del bidet", (dx, 670, 67), (8, 8, 11), "CromoF100", "Cylinder")
                for j in range(8):
                    drop = put("Agua del bidet", (dx, 670, 75+j*4), (4, 4, 10),
                               "AguaBidetV41", "Sphere", moving=True)
                    tag(drop, part, STATION_WATER)
        put("Pileta para lavarse las manos", (cx+243, 201, 92), (120, 77, 25), "Marfil")
        put("Espejo de baño", (cx+312, 201, 171), (8, 105, 102), "CromoF100")

    marker = tag(spawn(unreal.TargetPoint, "Estación lista", (x, y, 0),
                       folder="EstacionDeServicio"), ready)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar la estación.")


def upgrade_bathroom_effects():
    world = editor.get_editor_world()
    ready = "FB_BanoListoV53"
    if game.get_all_actors_with_tag(world, ready):
        return
    for name in ("FB_BanoListoV52", TOILET_STREAM, BATH_SKIN):
        for actor in game.get_all_actors_with_tag(world, name):
            actors.destroy_actor(actor)
    x, y, z = FACES[0][1:4]
    model = (
        ("Muslo izquierdo", (-2, -14, -53), (23, 23, 35)),
        ("Muslo derecho", (-2, 14, -53), (23, 23, 35)),
        ("Detalle frontal anatómico", (13, 0, -46), (15, 7, 8)),
    )
    for label, (dx, dy, dz), size in model:
        actor = tag(piece(label, (x+dx, y+dy, z+dz), size, "PielTurroV42",
                          "Sphere", moving=True, folder="Cuadrilla"), BATH_SKIN)
        actor.set_actor_hidden_in_game(True)
    for index in range(8):
        drop = tag(piece("Chorro de inodoro", (STATION_X, STATION_Y, -80-index),
                         (2.5, 7, 2.5), "AguaInodoroV52", "Sphere",
                         moving=True, folder="EstacionDeServicio"), TOILET_STREAM)
        drop.set_actor_hidden_in_game(True)
    marker = tag(spawn(unreal.TargetPoint, "Interacciones de baño listas",
                       (STATION_X, STATION_Y, 0), folder="EstacionDeServicio"), ready)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar las interacciones del baño.")


def upgrade_railway():
    world = editor.get_editor_world()
    ready = "FB_PasoNivelListoV58"
    if game.get_all_actors_with_tag(world, ready):
        return
    for version in ("FB_PasoNivelListoV57", RAIL_PART):
        for actor in game.get_all_actors_with_tag(world, version):
            actors.destroy_actor(actor)

    # Migrar solamente la entrega generada en mapas anteriores.
    for actor in actors.get_all_level_actors():
        p = actor.get_actor_location()
        if not (31600 < p.x < 33850 and -4000 < p.y < -1700):
            continue
        folder = str(actor.get_folder_path())
        label = actor.get_actor_label()
        if (folder.startswith("FleteBosque/Casas")
                or actor.actor_has_tag(DESTINATION_BANNER)
                or label.startswith(("Patio de entrega", "Zona para dejar cosas", "02   ENTREGA"))
                or (folder == "FleteBosque/Camino" and label.startswith("Marca estacionamiento"))):
            actor.set_actor_location(V(p.x+10000, p.y, p.z), False, True)

    def put(label, pos, size, mat, shape="Cube", **options):
        return tag(piece(label, pos, size, mat, shape, folder="PasoANivel", **options), RAIL_PART)

    put("Prolongación del camino de entrega", (40125, RAIL_Y, -2),
        (10250, 1150, 8), "Camino")
    for side in (-1, 1):
        for start, end in ((35000, RAIL_X-430), (RAIL_X+430, 45250)):
            put("Huella hacia la entrega", ((start+end)/2, RAIL_Y+side*255, 2.2),
                (end-start, 110, 2), "Huella")
    for actor in actors.get_all_level_actors():
        if str(actor.get_folder_path()) not in ("FleteBosque/Arboles", "FleteBosque/Bosque"):
            continue
        if not actor.get_actor_label().startswith(("Pino -", "Piedra")):
            continue
        p = actor.get_actor_location()
        if ((35000 < p.x < 45600 and abs(p.y-RAIL_Y) < 870)
                or (abs(p.x-RAIL_X) < 295 and -18300 < p.y < 11700)
                or (abs(p.x-DROP[0]) < 1650 and abs(p.y-DROP[1]) < 1600)):
            actors.destroy_actor(actor)

    # Dos rieles rectos con durmientes y pavimento a nivel en el cruce.
    track_start, track_end = -18500, 11900
    center_y = (track_start+track_end)/2
    span = track_end-track_start
    put("Balasto", (RAIL_X, center_y, 2), (335, span, 5), "Grava")
    for y in range(track_start+120, track_end, 120):
        if abs(y-RAIL_Y) > 680:
            put("Durmiente", (RAIL_X, y, 6), (265, 33, 12), "Corteza")
    for side in (-1, 1):
        put("Riel de acero", (RAIL_X+side*77, center_y, 12), (10, span, 12), "Acero")
    put("Pavimento entre las vías", (RAIL_X, RAIL_Y, 9), (297, 1240, 12), "Asfalto")
    for side in (-1, 1):
        px = RAIL_X+side*480
        py = RAIL_Y+side*693
        put("Línea de detención", (px-side*140, RAIL_Y, 5), (18, 1110, 2), "Marfil")
        put("Poste del paso a nivel", (px, py, 170), (24, 25, 340), "Acero")
        put("Cruz ferroviaria blanca", (px+side*15, py, 230), (13, 140, 25), "Marfil", roll=42)
        put("Cruz ferroviaria roja", (px+side*18, py, 230), (13, 140, 25), "BarreraRojaV56", roll=-42)
        put("Caja del semáforo", (px+side*14, py, 309), (26, 108, 61), "Noche")
        for index, lateral in enumerate((-29, 29)):
            lens = (px+side*29, py+lateral, 309)
            put("Piloto rojo apagado", lens, (9, 40, 41), "FrenoF100", "Sphere")
            light = put("Destello rojo", (lens[0]+side*5, lens[1], lens[2]),
                        (9, 36, 37), "SemaforoRojoV57", "Sphere")
            tag(light, RAIL_PART, RAIL_LIGHT+str(index))
            light.set_actor_hidden_in_game(True)

    hinge = V(RAIL_X-575, RAIL_Y-655, 91)
    put("Motor de la barrera", (hinge.x, hinge.y, 56), (66, 58, 112),
        "BarreraRojaV56", solid=True)
    put("Soporte fijo de la barrera", (hinge.x, RAIL_Y+650, 53),
        (35, 33, 106), "Acero", solid=True)
    for offset, length, color in [(650,1300,"BarreraBlancaV56")]+[
            (i, 97, "BarreraRojaV56") for i in range(83, 1260, 180)]:
        bar = put("Brazo pivotante rayado", (hinge.x, hinge.y+offset, hinge.z),
                  (23 if length==1300 else 24, length, 23 if length==1300 else 24),
                  color, moving=True, solid=length==1300)
        tag(bar, RAIL_PART, RAIL_ARM)

    start_y = -23000
    root = tag(spawn(unreal.TargetPoint, "Locomotora azul 664", (RAIL_X, start_y, 0),
                     folder="PasoANivel"), RAIL_PART, RAIL_TRAIN)
    root.get_editor_property("root_component").set_mobility(unreal.ComponentMobility.MOVABLE)

    def train_piece(label, offset, size, mat, shape="Cube", **options):
        x, y, z = offset
        actor = put(label, (RAIL_X+x, start_y+y, z), size, mat, shape, moving=True, **options)
        if not actor.attach_to_actor(root, "", *attach_rules, False):
            raise RuntimeError("No se pudo montar una pieza del tren.")

    train_piece("Chasis locomotora", (0, 0, 91), (308, 994, 56), "Noche", solid=True)
    train_piece("Capó largo azul", (0, -55, 203), (256, 786, 198), "LocomotoraAzulV57")
    train_piece("Cabina elevada", (0, 262, 254), (309, 255, 263), "LocomotoraAzulV57")
    train_piece("Techo locomotora", (0, 255, 390), (323, 273, 32), "Noche")
    train_piece("Nariz alta locomotora", (0, 398, 218), (279, 161, 240), "LocomotoraAzulV57")
    train_piece("Tapa superior de la nariz", (0, 401, 342), (277, 148, 37),
                "LocomotoraAzulV57", "Sphere")
    train_piece("Escape diésel", (0, -98, 334), (58, 65, 63), "Noche", "Cylinder")
    train_piece("Boca del escape", (0, -98, 368), (57, 64, 9), "Goma", "Cylinder")
    for z in (310, 338):
        train_piece("Faro doble cálido", (0, 480, z), (33, 18, 29), "FaroTrenV58", "Sphere")
    number = tag(sign("664", (RAIL_X, start_y+480, 236), 45, 90), RAIL_PART)
    number.get_component_by_class(unreal.TextRenderComponent).set_mobility(unreal.ComponentMobility.MOVABLE)
    if not number.attach_to_actor(root, "", *attach_rules, False):
        raise RuntimeError("No se pudo montar el número de la locomotora.")
    train_piece("Frente rojo", (0, 493, 105), (307, 17, 81), "BarreraRojaV56")
    for edge in (-110, -54, 2, 58, 114):
        train_piece("Franja blanca del frente", (edge, 503, 104), (19, 5, 80), "BarreraBlancaV56", pitch=-28)
    for side in (-1, 1):
        train_piece("Parabrisas del tren", (side*70, 393, 316), (111, 10, 68), "VidrioF100")
        train_piece("Pasamanos frontal", (side*129, 492, 207), (8, 8, 143), "Acero")
        train_piece("Escalón de acceso", (side*136, 472, 65), (51, 69, 9), "Acero")
        train_piece("Pasarela lateral", (side*143, -80, 117), (36, 780, 15), "Acero")
        for dy in (-397, -180, 40, 250):
            train_piece("Parante lateral", (side*157, dy, 169), (6, 6, 102), "Acero")
        train_piece("Baranda lateral", (side*157, -74, 219), (6, 664, 7), "Acero")
        for pos in range(-387, 95, 41):
            train_piece("Rejilla locomotora", (side*129, pos, 237), (7, 15, 89), "Noche")
    for car in range(5):
        y = -908-car*751
        train_piece("Carrocería de pasajeros", (0, y, 178), (296, 714, 186),
                    "CocheCelesteV58", solid=True)
        train_piece("Banda crema de ventanillas", (0, y, 244), (298, 707, 94), "CocheCremaV58")
        train_piece("Techo abovedado", (0, y, 285), (304, 716, 51), "CocheTechoV58", "Sphere")
        train_piece("Bastidor del coche", (0, y, 80), (309, 733, 39), "Noche")
        train_piece("Enganche y fuelle", (0, y+370, 159), (112, 46, 125), "Goma")
        for side in (-1, 1):
            train_piece("Filete amarillo", (side*150, y, 193), (4, 695, 5), "Luz")
            for offset in range(-237, 238, 61):
                train_piece("Marco de ventanilla", (side*150, y+offset, 240),
                            (4, 51, 62), "Marfil")
                train_piece("Ventanilla de pasajeros", (side*154, y+offset, 240),
                            (4, 45, 54), "VidrioF100")
            for offset in (-304, 304):
                train_piece("Puerta del coche", (side*151, y+offset, 202),
                            (7, 66, 153), "CocheCelesteV58")
                train_piece("Vidrio de puerta", (side*156, y+offset, 242),
                            (5, 33, 53), "VidrioF100")
    for y in (-345, 318, *(-908-i*751+d for i in range(5) for d in (-245, 245))):
        for side in (-1, 1):
            train_piece("Rueda ferroviaria", (side*79, y, 52), (81, 81, 30),
                        "Goma", "Cylinder", pitch=90)

    for i in range(16):
        puff = put("Humo de locomotora", (RAIL_X, start_y, -100-i),
                   (30, 30, 25), "HumoNegro", "Sphere", moving=True)
        tag(puff, RAIL_PART, RAIL_SMOKE)
        puff.set_actor_hidden_in_game(True)

    marker = tag(spawn(unreal.TargetPoint, "Paso a nivel listo", (RAIL_X, RAIL_Y, 0),
                       folder="PasoANivel"), ready)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar el paso a nivel.")


def upgrade_diner():
    world = editor.get_editor_world()
    ready = "FB_LocalComidasV31"
    part = "FB_PiezaLocalComidasV31"
    if game.get_all_actors_with_tag(world, ready):
        return
    for actor in game.get_all_actors_with_tag(world, part):
        actors.destroy_actor(actor)

    x, y = 18450, 1720
    for actor in actors.get_all_level_actors():
        if str(actor.get_folder_path()) not in ("FleteBosque/Arboles", "FleteBosque/Bosque"):
            continue
        if actor.get_actor_label().startswith(("Pino -", "Piedra")):
            p = actor.get_actor_location()
            if abs(p.x-x) < 980 and y-670 < p.y < y+1260:
                actors.destroy_actor(actor)

    def put(label, offset, size, mat, shape="Cube", **options):
        dx, dy, z = offset
        return tag(piece(label, (x+dx, y+dy, z), size, mat, shape,
                         folder="LocalComidas", **options), part)

    def title(label, offset, scale, color):
        dx, dy, z = offset
        text_actor = tag(sign(label, (x+dx, y+dy, z), scale, 90), part)
        render = text_actor.get_component_by_class(unreal.TextRenderComponent)
        render.set_text_render_color(color)

    put("Estacionamiento", (0, 790, 3), (1830, 930, 8), "Asfalto")
    put("Acceso desde el camino", (360, 1410, 2), (455, 430, 5), "Grava")
    for dx in (-700, -450, -200, 50):
        put("Marca de estacionamiento", (dx, 935, 8), (9, 390, 2), "Marfil")

    put("Vereda", (0, 355, 9), (1660, 550, 18), "Grava")
    put("Local de comidas", (0, 0, 205), (1490, 840, 410), "LocalCrema", solid=True)
    put("Zócalo rojo", (0, 421, 58), (1490, 10, 95), "LocalRojo")
    put("Marquesina", (0, 105, 426), (1620, 1090, 52), "LocalRojo")
    put("Franja neón turquesa", (0, 652, 433), (1605, 9, 12), "LocalNeonCian")
    put("Franja neón rosa", (0, 652, 415), (1605, 9, 8), "LocalNeonRosa")
    for side in (-1, 1):
        put("Neón lateral", (side*812, 105, 433), (8, 1088, 12), "LocalNeonCian")
        put("Ventanal", (side*440, 426, 206), (505, 12, 207), "LocalVidrio")
        for dx in (-235, 0, 235):
            put("Marco de ventanal", (side*440+dx, 435, 206), (11, 12, 208), "Marfil")
        put("Alféizar de neón", (side*440, 437, 104), (505, 9, 9), "LocalNeonRosa")
    put("Puerta", (0, 430, 149), (188, 14, 270), "LocalVidrio")
    for dx in (-96, 96):
        put("Marco de la puerta", (dx, 442, 150), (11, 10, 274), "Marfil")
    put("Manija", (60, 448, 141), (7, 12, 34), "CromoF100")

    put("Cartel de la azotea", (0, 408, 552), (1190, 38, 208), "Noche")
    for z in (454, 650):
        put("Borde neón del cartel", (0, 430, z), (1170, 9, 10), "LocalNeonRosa")
    title("FLETE BURGER", (0, 432, 573), 101, unreal.Color(255, 233, 153, 255))
    title("HAMBURGUESAS  •  PAPAS  •  BEBIDAS", (0, 432, 490), 31,
          unreal.Color(114, 255, 247, 255))
    for label, z, size, mat, shape in (
        ("Pan inferior", 479, (250, 200, 45), "BirraDorado", "Sphere"),
        ("Medallón", 509, (246, 194, 31), "Corteza", "Cylinder"),
        ("Lechuga", 531, (253, 201, 18), "LocalNeonCian", "Cylinder"),
        ("Tomate", 548, (232, 191, 18), "LocalRojo", "Cylinder"),
        ("Pan superior", 585, (250, 200, 85), "BirraDorado", "Sphere"),
    ):
        put("Hamburguesa gigante - " + label, (-657, 452, z), size, mat, shape)

    for dx, color in ((-560, unreal.LinearColor(1, .08, .42, 1)),
                      (560, unreal.LinearColor(.06, .78, 1, 1))):
        lamp = tag(spawn(unreal.PointLight, "Baño de neón del local",
                         (x+dx, y+605, 350), folder="LocalComidas"), part)
        bulb = lamp.get_component_by_class(unreal.PointLightComponent)
        bulb.set_mobility(unreal.ComponentMobility.MOVABLE)
        bulb.set_intensity(2000)
        bulb.set_light_color(color, False)

    marker = tag(spawn(unreal.TargetPoint, "Local de comidas listo", (x, y, 0),
                       folder="LocalComidas"), ready)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar el local de comidas.")


def upgrade_district():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, DISTRICT_READY):
        return
    for actor in game.get_all_actors_with_tag(world, DISTRICT_PART):
        actors.destroy_actor(actor)

    def put(label, position, size, mat, **options):
        return tag(piece(label, position, size, mat, folder="BarrioAutopista",
                         **options), DISTRICT_PART)

    # Las dos filas quedan al sur del tablero elevado, frente al recorrido.
    buildings = (
        (20300, -4820, 3, 880, 720, "BarrioLadrillo", "balcones"),
        (21580, -4870, 5, 790, 810, "BarrioArena", "vertical"),
        (22850, -4700, 4, 980, 690, "BarrioSalvia", "balcones"),
        (24220, -4940, 6, 860, 900, "BarrioGris", "vertical"),
        (25610, -4730, 3, 1020, 700, "BarrioBlanco", "balcones"),
        (26980, -4920, 5, 880, 780, "BarrioLadrillo", "vertical"),
        (21680, -6500, 4, 1130, 810, "BarrioBlanco", "vertical"),
        (24850, -6590, 5, 1120, 930, "BarrioArena", "balcones"),
        (27000, -6440, 4, 1060, 760, "BarrioSalvia", "vertical"),
    )
    for actor in actors.get_all_level_actors():
        if str(actor.get_folder_path()) != "FleteBosque/Arboles":
            continue
        p = actor.get_actor_location()
        if any(abs(p.x-x) < w/2+130 and abs(p.y-y) < d/2+130
               for x, y, _, w, d, _, _ in buildings):
            actors.destroy_actor(actor)

    put("Vereda frente a la autopista", (23640, -4210, 2), (7850, 220, 8), "Grava")
    put("Calle interna del barrio", (23640, -5750, 1), (7850, 460, 6), "Asfalto")

    for x, y, floors, width, depth, base, style in buildings:
        height = floors*295
        front = y+depth/2
        put(f"Edificio de {floors} pisos", (x, y, height/2),
            (width, depth, height), base, solid=True)
        put("Cornisa de azotea", (x, y, height+12), (width+34, depth+34, 24), "Grava")
        put("Entrada del edificio", (x, front+5, 106), (113, 14, 212), "BarrioVidrio")
        for floor in range(floors):
            window_z = 166+floor*295
            bays = (-.34, .34) if floor == 0 else (-.34, 0, .34)
            for bay in bays:
                put("Ventanal frontal", (x+bay*width, front+6, window_z),
                    (width*.20, 14, 122), "BarrioVidrio")
            for side in (-1, 1):
                put("Ventana lateral", (x+side*(width/2+5), y+depth*.12, window_z),
                    (12, depth*.48, 111), "BarrioVidrio")
            if style == "balcones" and floor > 0:
                put("Losa de balcón", (x, front+48, window_z-72),
                    (width*.56, 106, 18), "BarrioBlanco")
                put("Baranda de balcón", (x, front+98, window_z-27),
                    (width*.56, 10, 72), "Acero")
        if style == "vertical":
            for side in (-1, 1):
                put("Franja de fachada", (x+side*width*.19, front+7, height/2),
                    (26, 18, height), "BarrioBlanco")

    marker = tag(spawn(unreal.TargetPoint, "Barrio de la autopista listo",
                       (23640, -5750, 0), folder="BarrioAutopista"), DISTRICT_READY)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar el barrio de la autopista.")


def upgrade_cigarette():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, CIG_UPDATE):
        return
    for actor in game.get_all_actors_with_tag(world, CIG_PART):
        actors.destroy_actor(actor)
    for key, size, mat, shape in (
        ("Papel", (15, 3, 3), "Marfil", "Sphere"),
        ("Filtro", (5, 3, 3), "BirraDorado", "Sphere"),
        ("Brasa", (2.4, 3.2, 3.2), "BrasaCig", "Sphere"),
        ("Encendedor", (6, 3.5, 10), "Azul", "Cube"),
        ("Tapa", (6, 3.5, 3), "Acero", "Cube"),
        ("Llama", (4, 4, 9), "LlamaCig", "Sphere"),
    ):
        actor = piece(key, (0, 0, -10000), size, mat, shape, moving=True, folder="Cigarrillo")
        tag(actor, CIG_PART, CIG_PART+key)
        actor.set_actor_hidden_in_game(True)
    for index in range(36):
        actor = piece(f"Humo blanco {index+1}", (0, 0, -10000), (1, 1, 1),
                      "HumoBlanco", "Sphere", moving=True, folder="Cigarrillo")
        tag(actor, CIG_PART, CIG_SMOKE)
        actor.set_actor_hidden_in_game(True)
    marker = tag(spawn(unreal.TargetPoint, "Cigarrillo listo", (0, 0, 0), folder="Cigarrillo"),
                 CIG_UPDATE)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar el cigarrillo.")


def vector_add(a, b):
    return V(a.x+b.x, a.y+b.y, a.z+b.z)


def vector_sub(a, b):
    return V(a.x-b.x, a.y-b.y, a.z-b.z)


def scaled(a, value):
    return V(a.x*value, a.y*value, a.z*value)


def distance(a, b):
    return math.hypot(a.x-b.x, a.y-b.y)


def attached(actor, parent, socket, location):
    if not actor.attach_to_actor(parent, socket, *attach_rules, False):
        raise RuntimeError("No se pudo fijar una pieza a " + parent.get_name())
    actor.set_actor_relative_location(location, False, True)


def lower_key(name):
    key = unreal.Key()
    key.set_editor_property("key_name", name)
    return key


geometry = getattr(unreal, "FletesTunnelGeometrySubsystem", None)


def euclidean_location(actor):
    # Route, cargo and animation coordinates are authored on the flat map.
    return geometry.get_euclidean_actor_location(actor) if geometry else actor.get_actor_location()


def project_location(context, position):
    return geometry.to_spherical_location(context, position) if geometry else position


def place_actor(actor, position, sweep, teleport):
    if geometry:
        position = geometry.project_actor_location(actor, position)
    return actor.set_actor_location(position, sweep, teleport)


def start_effect(pool, position, velocity, lifetime, scale):
    effect = next((slot for slot in pool if not slot["lifetime"]), None)
    if effect is not None:
        effect.update(position=position, velocity=velocity, age=0.0, lifetime=lifetime)
        actor = effect["actor"]
        actor.set_actor_scale3d(scale)
        place_actor(actor, position, False, True)
        actor.set_actor_hidden_in_game(False)


def stop_effect(effect):
    effect["lifetime"] = 0.0
    effect["actor"].set_actor_hidden_in_game(True)


def beer_impact_position(context, hit, position):
    if hit is not None:
        try:
            # HitResult.to_tuple() usa el orden de Break Hit Result.
            result = hit.to_tuple()
            impact_point, impact_normal = result[5], result[7]
            if impact_normal.z <= .45:
                return None
            return geometry.from_spherical_location(context, impact_point) if geometry else impact_point
        except (AttributeError, IndexError, TypeError, RuntimeError, ValueError):
            # En versiones que no exponen esos datos, el piso base del mapa está en Z=0.
            if position.z <= 6:
                return V(position.x, position.y, 0)
            return None
    if position.z <= 0:
        return V(position.x, position.y, 0)
    return None


class Playtest:
    def __init__(self, paint_options):
        self.paint_options = paint_options
        self.world = None
        self.state = None
        self.failed = False
        self.keys = {name: lower_key(name) for name in
                     ("W", "A", "S", "D", "E", "F", "G", "Left", "Right",
                      "SpaceBar", "LeftControl", "RightControl", "LeftShift", "RightShift",
                      "LeftMouseButton", "RightMouseButton")}
        self.blink_rng = random.Random()
        self.effect_rng = random.Random()

    def find(self, world, name):
        return game.get_all_actors_with_tag(world, name)

    def boot(self, world, controller, truck_pawn):
        if self.failed or not self.find(world, READY):
            return None
        if not truck_pawn or not truck_pawn.get_component_by_class(unreal.SkeletalMeshComponent):
            return None
        walker = self.find(world, "FB_Turro")[0]
        camera = self.find(world, "FB_Camara")[0]
        walker.set_editor_property("use_controller_rotation_yaw", False)
        movement = walker.character_movement
        movement.set_editor_property("max_walk_speed", WALK_SPEED)
        movement.set_editor_property("max_walk_speed_crouched", CROUCH_SPEED)
        movement.set_editor_property("crouched_half_height", 54.0)
        movement.set_editor_property("jump_z_velocity", 475.0)
        movement.set_editor_property("orient_rotation_to_movement", False)
        agent = movement.get_editor_property("nav_agent_props")
        agent.set_editor_property("can_crouch", True)
        movement.set_editor_property("nav_agent_props", agent)
        body_mesh = truck_pawn.get_component_by_class(unreal.SkeletalMeshComponent)
        midpoint, bounds, _ = unreal.SystemLibrary.get_component_bounds(body_mesh)
        guess = midpoint.z - bounds.z - euclidean_location(truck_pawn).z
        root_ground = max(-90, min(25, guess))
        original_meshes = truck_pawn.get_components_by_class(unreal.MeshComponent)
        for mesh in original_meshes:
            mesh.set_hidden_in_game(True, False)
            mesh.set_visibility(False, False)

        paint_meshes = []
        for part in self.find(world, "FB_F100"):
            pos = vector_sub(euclidean_location(part), V(*START, 0))
            pos.z += root_ground
            attached(part, truck_pawn, "", pos)
            mesh = part.get_component_by_class(unreal.StaticMeshComponent)
            original = mesh.get_material(0) if mesh else None
            if original and not part.get_actor_label().startswith("Optica trasera"):
                if original.get_name() == "M_RojoF100":
                    paint_meshes.append((mesh, 0))
                elif original.get_name() == "M_RojoF100Opaco":
                    paint_meshes.append((mesh, 1))
        dialogue = next(iter(self.find(world, PETER_DIALOGUE)), None)
        outfit = []
        arms = {}
        walk_origin = V(*FACES[0][1:4])
        bath_skin = self.find(world, BATH_SKIN)
        for actor in bath_skin:
            attached(actor, walker, "", vector_sub(euclidean_location(actor), walk_origin))
            actor.set_actor_hidden_in_game(True)
        clothes = self.find(world, "FB_Ropa")
        hat_bindings = (("FB_GorraTurroV47", (-3, 0, 56)),)
        hat_parts = [(part, offset) for name, offset in hat_bindings
                     for part in self.find(world, name)]
        head = next(iter(self.find(world, "FB_CabezaTurroV45")), None)
        for part in clothes:
            if part.actor_has_tag(HAND) or any(part == hat for hat, _ in hat_parts):
                continue
            pos = vector_sub(euclidean_location(part), walk_origin)
            attached(part, walker, "", pos)
            gait = next((kind for kind in ("Borcego", "Pantalon", "Brazo")
                         if part.actor_has_tag("FB_Paso_" + kind)), None)
            outfit.append((part, pos, part.get_actor_rotation(), part.get_actor_scale3d(), gait,
                           part.actor_has_tag(BLINK + "Turro")))
            if gait == "Brazo":
                arms[pos.y > 0] = part
        for hat, offset in hat_parts:
            attached(hat, walker, "", V(*offset))
            hat.set_actor_relative_rotation(R(yaw=180), False, True)
            if head and not hat.attach_to_actor(head, "", *attach_rules, False):
                raise RuntimeError("No se pudo fijar la gorra a la cabeza.")
        for hand in self.find(world, HAND):
            location = euclidean_location(hand)
            arm = arms.get(location.y > walk_origin.y)
            if arm is None:
                attached(hand, walker, "", vector_sub(location, walk_origin))
            elif not hand.attach_to_actor(arm, "", *attach_rules, False):
                raise RuntimeError("No se pudo vincular la mano al brazo.")
        eyes = [
            dict(parts=[(part, part.get_actor_scale3d()) for part in self.find(world, BLINK + name)],
                 playable=playable, next=self.blink_rng.uniform(1.2, 4.6), scale=1.0)
            for name, _, _, _, playable, _ in FACES
        ]
        effects = {key: [dict(actor=actor, lifetime=0.0) for actor in self.find(world, key)]
                   for key in (BEER_DROP, BEER_SPLASH, EXHAUST_SMOKE, SWEAT_DROP)}
        for slot in effects[EXHAUST_SMOKE]:
            mesh = slot["actor"].get_component_by_class(unreal.StaticMeshComponent)
            slot["material"] = mesh.create_dynamic_material_instance(0)
        cigarette = {}
        for key in CIG_KEYS:
            part = next(iter(self.find(world, CIG_PART+key)), None)
            if part:
                attached(part, walker, "", V())
                cigarette[key] = part
        smoke = []
        for actor in self.find(world, CIG_SMOKE):
            mesh = actor.get_component_by_class(unreal.StaticMeshComponent)
            smoke.append(dict(actor=actor, lifetime=0.0, material=mesh.create_dynamic_material_instance(0)))
        tailpipe = next(iter(self.find(world, EXHAUST_TIP)), None)
        controller.possess(walker)
        controller.set_control_rotation(R())
        controller.set_view_target_with_blend(camera)
        return dict(truck=truck_pawn, walker=walker, camera=camera, driving=False,
                    pressed=set(), yaw=0.0, pitch=-20.0, camera_focus=0.0,
                    cargo_state={}, bed_z=CARGO_Z+root_ground,
                    held=None, drinking=None, punch=None, hud=0, notice="", notice_time=0,
                    finished=False, outfit=outfit, clothes=clothes, phase=0.0, eyes=eyes,
                    bathroom=None, toilet_stream=self.find(world, TOILET_STREAM),
                    bath_skin=bath_skin, skin_material=material("PielTurroV42"),
                    pants_material=material("PantalonCuadrillaV40"),
                    crouch_input=False, crouch_pose=0.0, capsule_drop=0.0, walk_speed=WALK_SPEED,
                    stand_height=walker.capsule_component.get_scaled_capsule_half_height(),
                    fuel=64.0, fueling=False,
                    bidet_water=[(a, euclidean_location(a)) for a in self.find(world, STATION_WATER)],
                    health=100, previous_speed=0.0, impact_cooldown=0.0,
                    cigarette=cigarette, cigarette_time=None, puff_index=0,
                    cigarette_smoke=smoke, cigarette_hands=(0.0, 0.0),
                    effects=effects, tailpipe=tailpipe, smoke_timer=0.0, sweat_timer=0.0,
                    liquid_effects_enabled=True,
                    beers={a: self.find(world, f"FB_Birra_{i}")
                           for i in range(len(BEER_SPOTS))
                           for a in self.find(world, f"FB_Birra_{i}")
                           if a.actor_has_tag("FB_Birra")},
                    peter_dialogue=dialogue, peter_time=0.0,
                    paint_meshes=paint_meshes,
                    paint_cans=[(index, euclidean_location(can))
                                for index in range(len(self.paint_options))
                                for can in self.find(world, PAINT_CAN_PREFIX + str(index))],
                    wheels=[(wheel, wheel.actor_has_tag(FRONT_WHEEL_TAG))
                            for wheel in self.find(world, WHEEL_TAG)],
                    wheel_spin=0.0, wheel_steer=0.0,
                    driver=self.find(world, DRIVER_TAG), rope_mode="suelta",
                    rope_fixed=next(iter(self.find(world, ROPE_LEFT)), None),
                    rope_receiver=next(iter(self.find(world, ROPE_RIGHT)), None),
                    rope_hook=next(iter(self.find(world, ROPE_HOOK)), None),
                    rope_links=self.find(world, ROPE_LINK),
                    mud_mesh=body_mesh, dry_damping=body_mesh.get_linear_damping(),
                    in_mud=False, mud_position=None, ramp_along=None,
                    surface_time=0.0, traffic_time=0.0, traffic_cooldown=0.0,
                    pedestrian_fall=None, pedestrian_immunity=0.0,
                    vehicle_tumble=False, tumble_landing=None,
                    traffic=[(a, traffic_schedule(int(a.get_actor_label().rsplit(" ", 1)[1])))
                             for a in self.find(world, TRAFFIC_CAR)],
                    traffic_fx=[
                        ([(a, angle) for angle in (0, 60, 120)
                          for a in self.find(world, f"FB_RayoV37_{i}_{angle}")],
                         self.find(world, f"FB_NeumaticoV37_{i}"),
                         next(iter(self.find(world, f"FB_EscapeV37_{i}")), None),
                         self.find(world, f"FB_HumoAutoV37_{i}"))
                        for i in range(7)
                    ],
                    stream_streaks=[(a, euclidean_location(a)) for a in self.find(world, STREAM_FLOW)],
                    mud_ripples=[(a, a.get_actor_scale3d()) for a in self.find(world, MUD_RIPPLE)],
                    mud_splash=self.find(world, MUD_SPLASH),
                    mud_splash_visible=False,
                    arrived=False, check_active=False, check_step=0.0,
                    gate_height=0.0,
                    rail_clock=0.0, rail_angle=None, rail_flash=None, rail_hit=-1,
                    rail_smoke=self.find(world, RAIL_SMOKE),
                    rail_train=next(iter(self.find(world, RAIL_TRAIN)), None),
                    rail_arms=[(a, euclidean_location(a).y-(RAIL_Y-655)) for a in self.find(world, RAIL_ARM)],
                    rail_lights=[self.find(world, RAIL_LIGHT+str(i)) for i in range(2)],
                    gate_parts=[(a, euclidean_location(a)) for a in self.find(world, CHECK_GATE)],
                    check_parts=[(part, euclidean_location(part)) for part in self.find(world, CHECK_OFFICER)],
                    check_text=next(iter(self.find(world, CHECK_TEXT)), None),
                    destination_banner=next(iter(self.find(world, DESTINATION_BANNER)), None),
                    original_meshes=original_meshes)

    def collection(self, world, state):
        for index, name in enumerate(("Heladera", "Caja", "Valija")):
            key = "FB_Carga_" + name
            parts = self.find(world, key)
            center = self.find(world, "FB_CargaCentro_" + name)[0]
            ref = euclidean_location(center)
            height = center.get_actor_scale3d().z * 100
            state["cargo_state"][name] = {
                "parts": [(a, vector_sub(euclidean_location(a), ref)) for a in parts],
                "center": center, "height": height, "stage": "por cargar", "index": index,
            }

    def say(self, state, message):
        state["notice"] = message
        state["notice_time"] = 2.5
        state["hud"] = 0

    def toggle_truck(self, pc, s):
        truck, walker = s["truck"], s["walker"]
        vehicle_component = getattr(unreal, "ChaosVehicleMovementComponent", None)
        move = truck.get_component_by_class(vehicle_component) if vehicle_component else None
        if s["driving"]:
            vel = truck.get_velocity()
            moving_exit = math.hypot(vel.x, vel.y) > 100
            side = truck.get_actor_right_vector()
            location = vector_add(euclidean_location(truck), scaled(side, 218 if moving_exit else 185))
            location.z = max(s["stand_height"]+2, location.z+(70 if moving_exit else 35))
            place_actor(walker, location, False, True)
            pc.possess(walker)
            if game.get_player_pawn(self.world, 0) != walker:
                pc.possess(truck)
                pc.set_view_target_with_blend(s["camera"])
                return self.say(s, "No se pudo bajar. Probá de nuevo con E.")
            s["driving"] = False
            if move:
                move.set_throttle_input(0)
                move.set_handbrake_input(not moving_exit)
            walker.set_actor_hidden_in_game(False)
            walker.set_actor_enable_collision(True)
            for part in s["clothes"]:
                part.set_actor_hidden_in_game(False)
            for part in s["driver"]:
                part.set_actor_hidden_in_game(True)
            s["yaw"] = truck.get_actor_rotation().yaw + s["yaw"]
            s["pitch"] = -20.0
            pc.set_control_rotation(R(yaw=s["yaw"]))
            pc.set_view_target_with_blend(s["camera"])
            if moving_exit:
                speed = max(1.0, math.hypot(vel.x, vel.y))
                keep = min(.72, 940/speed)
                launch = V(vel.x*keep+side.x*280, vel.y*keep+side.y*280, 270)
                yaw = math.degrees(math.atan2(launch.y, launch.x))+180
                walker.set_actor_rotation(R(yaw=yaw), True)
                walker.launch_character(launch, True, True)
                s["pedestrian_fall"] = 0.0
                s["vehicle_tumble"] = True
                s["tumble_landing"] = None
                s["pedestrian_immunity"] = 6.5
                self.say(s, "¡Saltaste de la F-100!")
            else:
                self.say(s, "Bajaste de la F-100.")
        elif s["held"]:
            self.say(s, "Deja la carga en la caja de la camioneta primero.")
        elif distance(euclidean_location(truck), euclidean_location(walker)) <= BOARD_RADIUS:
            walker.stop_jumping()
            walker.un_crouch()
            s["crouch_input"] = False
            pc.possess(truck)
            if game.get_player_pawn(self.world, 0) != truck:
                pc.possess(walker)
                pc.set_view_target_with_blend(s["camera"])
                return self.say(s, "No se pudo subir. Probá de nuevo con E.")
            s["driving"] = True
            s["punch"] = None
            walker.set_actor_hidden_in_game(True)
            walker.set_actor_enable_collision(False)
            for part in s["clothes"]:
                part.set_actor_hidden_in_game(True)
            for part in s["driver"]:
                part.set_actor_hidden_in_game(False)
            pc.set_control_rotation(R(yaw=truck.get_actor_rotation().yaw))
            pc.set_view_target_with_blend(s["camera"])
            s["yaw"] = 0.0
            s["pitch"] = -18.0
            s["camera_focus"] = 0.0
            if move:
                move.set_handbrake_input(False)
                move.set_sleeping(False)
            self.say(s, "Subiste a la F-100. WASD para manejar.")
        else:
            self.say(s, "Acercate a la F-100 para subir.")

    def nearby_cargo(self, s):
        position = euclidean_location(s["walker"])
        cargo = s["cargo_state"]
        loaded_trip = all(item["stage"] in ("en caja", "entregado", "descargando") for item in cargo.values())
        at_drop = loaded_trip and distance(euclidean_location(s["truck"]), V(*DROP, 0)) < 900
        candidates = [
            (distance(position, euclidean_location(item["center"])), name, item)
            for name, item in cargo.items()
            if item["stage"] in ("por cargar", "caido") or (item["stage"] == "en caja" and at_drop)
        ]
        nearest = min(candidates, default=None, key=lambda entry: entry[0])
        return nearest if nearest and nearest[0] <= 285 else None

    def handle_cargo(self, s, nearest=None):
        if s["driving"]:
            return self.say(s, "Bajate para mover la carga.")
        if s["drinking"] is not None:
            return
        walker = s["walker"]
        truck = s["truck"]
        wp = euclidean_location(walker)
        cargo = s["cargo_state"]
        if s["held"]:
            item = cargo[s["held"]]
            if item["stage"] == "llevando" and distance(wp, euclidean_location(truck)) < 370:
                spots = ((-148, -38), (-101, 41), (-211, 44))
                x, y = spots[item["index"]]
                center = V(x, y, s["bed_z"] + item["height"]/2 + 9)
                for actor, offset in item["parts"]:
                    attached(actor, truck, "", vector_add(center, offset))
                    actor.set_actor_relative_rotation(R(), False, True)
                item["stage"] = "en caja"
                s["held"] = None
                return self.say(s, "Cargado en la caja.")
            if item["stage"] == "descargando" and distance(wp, V(DROP[0]+500, DROP[1]+290, 0)) < 390:
                center = V(DROP[0]+470+95*item["index"], DROP[1]+320, item["height"]/2)
                for actor, offset in item["parts"]:
                    actor.detach_from_actor(*((unreal.DetachmentRule.KEEP_WORLD,)*3))
                    place_actor(actor, vector_add(center, offset), False, True)
                    actor.set_actor_rotation(R(), True)
                item["stage"] = "entregado"
                s["held"] = None
                s["finished"] = all(i["stage"] == "entregado" for i in cargo.values())
                return self.say(s, "FLETE COMPLETADO" if s["finished"] else "Objeto entregado.")
            return self.say(s, "Acercate a la camioneta." if item["stage"] == "llevando"
                            else "Lleva el objeto al borde del patio, del lado de la casa.")
        nearest = nearest or self.nearby_cargo(s)
        if not nearest:
            return self.say(s, "Acercate a un objeto. Para descargar, estaciona en ENTREGA.")
        _, name, item = nearest
        if s["rope_mode"] == "en mano":
            return self.say(s, "Enganchá la soga o devolvé el gancho antes de mover carga.")
        if item["stage"] == "en caja" and s["rope_mode"] == "atada":
            return self.say(s, "Desenganchá la soga del lado derecho con E.")
        if item["stage"] in ("por cargar", "caido"):
            item["stage"] = "llevando"
        else:
            item["stage"] = "descargando"
        for actor, offset in item["parts"]:
            attached(actor, walker, "", vector_add(V(76, 0, max(-8, item["height"]/2-48)), offset))
            actor.set_actor_relative_rotation(R(), False, True)
        s["held"] = name
        self.say(s, "Llevando: " + name)

    def drink(self, s, label):
        parts = []
        for part in s["beers"][label]:
            spec = bottle_spec(part)
            if spec is not None:
                parts.append((part, (spec[0]-BEER_GRIP_HEIGHT)*BEER_HELD_SCALE))
        if not parts:
            return self.say(s, "Faltan las piezas de la botella.")
        for part, _ in parts:
            part.set_actor_scale3d(scaled(part.get_actor_scale3d(), BEER_HELD_SCALE))
            attached(part, s["walker"], "", V(32, 40, -30))
        label.set_actor_hidden_in_game(True)
        del s["beers"][label]
        cap = max(parts, key=lambda entry: entry[1])[0]
        s["drinking"] = dict(parts=parts, elapsed=0.0, lift=0.0, cap=cap, drip_timer=0.0)
        self.say(s, "Tomando una birra…")

    def start_cigarette(self, s):
        if (s["driving"] or s["held"] or s["drinking"] is not None
                or s["rope_mode"] == "en mano" or s["cigarette_time"] is not None):
            return
        if len(s["cigarette"]) == len(CIG_KEYS):
            s["cigarette_time"] = 0.0
            s["puff_index"] = 0

    def emit_cigarette_smoke(self, s):
        walker = s["walker"]
        forward = walker.get_actor_forward_vector()
        origin = euclidean_location(s["cigarette"]["Filtro"])
        origin = vector_add(origin, scaled(forward, 12))
        for _ in range(13):
            speed = self.effect_rng.uniform(58, 188)
            velocity = vector_add(scaled(forward, speed),
                                  V(self.effect_rng.uniform(-23, 23), self.effect_rng.uniform(-38, 38),
                                    self.effect_rng.uniform(14, 76)))
            start_effect(s["cigarette_smoke"], origin, velocity,
                         self.effect_rng.uniform(.9, 1.9), V(.08, .08, .08))

    def animate_cigarette(self, s, dt):
        for puff in s["cigarette_smoke"]:
            if not puff["lifetime"]:
                continue
            puff["age"] += dt
            ratio = puff["age"]/puff["lifetime"]
            if ratio >= 1:
                stop_effect(puff)
                continue
            puff["position"] = vector_add(puff["position"], scaled(puff["velocity"], dt))
            place_actor(puff["actor"], puff["position"], False, True)
            size = .09 + .48*ratio
            puff["actor"].set_actor_scale3d(V(size, size, size*.84))
            if puff["material"]:
                puff["material"].set_scalar_parameter_value("Opacidad", .43*(1-ratio)**1.3)
        s["cigarette_hands"] = (0.0, 0.0)
        if s["cigarette_time"] is None:
            return
        elapsed = s["cigarette_time"] + dt
        if s["driving"]:
            s["cigarette_time"] = None
            for part in s["cigarette"].values():
                part.set_actor_hidden_in_game(True)
            return
        s["cigarette_time"] = elapsed
        burn = elapsed-CIG_LIGHT_TIME
        height = s["stand_height"]
        mouth_z = (29+height)*(1-.28*s["crouch_pose"])-height+s["capsule_drop"]
        mouth = V(23, 4, mouth_z)
        lift = min(1.0, max(0.0, (elapsed-.12)/.5))
        pocket = V(7, 31, mouth_z-59)
        cigarette = vector_add(pocket, scaled(vector_sub(mouth, pocket), lift))
        lighter_lift = max(0.0, min(1.0, (elapsed-.23)/.65, (CIG_LIGHT_TIME-elapsed)/.28))
        lighter = vector_add(V(9, -31, mouth_z-61), V(34*lighter_lift, 33*lighter_lift, 48*lighter_lift))
        next_puff = s["puff_index"]
        if next_puff < len(CIG_PUFFS):
            until_puff = CIG_PUFFS[next_puff]-burn
            draw = max(0.0, min(1.0, (.43-until_puff)/.20))
        else:
            draw = 0.0
        right_hand = min(lift, max(0.0, (1.07-elapsed)/.25)) if burn < 0 else draw
        if not s["held"] and s["drinking"] is None:
            s["cigarette_hands"] = (right_hand, lighter_lift)
        for key, position, visible in (
            ("Filtro", cigarette, elapsed >= .12),
            ("Papel", vector_add(cigarette, V(8, 0, 0)), elapsed >= .12),
            ("Brasa", vector_add(cigarette, V(15, 0, 0)), elapsed >= 1.12),
            ("Encendedor", lighter, .23 <= elapsed < CIG_LIGHT_TIME),
            ("Tapa", vector_add(lighter, V(0, 0, 5)), .23 <= elapsed < CIG_LIGHT_TIME),
            ("Llama", vector_add(lighter, V(0, 0, 10)), 1.0 <= elapsed < 1.37),
        ):
            part = s["cigarette"][key]
            part.set_actor_relative_location(position, False, True)
            part.set_actor_hidden_in_game(not visible)
        while s["puff_index"] < len(CIG_PUFFS) and burn >= CIG_PUFFS[s["puff_index"]]:
            self.emit_cigarette_smoke(s)
            s["puff_index"] += 1
        if s["puff_index"] == len(CIG_PUFFS):
            for part in s["cigarette"].values():
                part.set_actor_hidden_in_game(True)
            s["cigarette_time"] = None
            s["cigarette_hands"] = (0.0, 0.0)

    def animate_drink(self, s, dt):
        drink = s["drinking"]
        if drink is None:
            return
        drink["elapsed"] += dt
        elapsed = drink["elapsed"]
        if elapsed >= DRINK_DURATION:
            for part, _ in drink["parts"]:
                part.set_actor_hidden_in_game(True)
            s["drinking"] = None
            s["health"] = min(100, s["health"] + 25)
            self.say(s, f"BIRRA tomada. Vida: {s['health']}/100")
            return
        lift = min(1.0, elapsed/.32, (DRINK_DURATION-elapsed)/.26)
        lift = lift*lift*(3-2*lift)
        drink["lift"] = lift
        pitch = 5 + 74*lift
        angle = math.radians(pitch)
        x, y = 32 + 29*lift, 40 - 36*lift
        height = s["stand_height"]
        z = (-30 + 54*lift + height)*(1.0-.28*s["crouch_pose"]) - height + s["capsule_drop"]
        rotation = R(pitch=pitch)
        for part, offset in drink["parts"]:
            part.set_actor_relative_location(V(x-offset*math.sin(angle), y, z+offset*math.cos(angle)), False, True)
            part.set_actor_relative_rotation(rotation, False, True)

    def emit_beer_spill(self, s, dt):
        drink = s["drinking"]
        if drink is None or drink["lift"] <= .92:
            return
        drink["drip_timer"] -= dt
        if drink["drip_timer"] <= 0:
            forward = s["walker"].get_actor_forward_vector()
            mouth = vector_add(euclidean_location(drink["cap"]), V(7*forward.x, 7*forward.y, -3))
            velocity = V(33*forward.x+self.effect_rng.uniform(-8, 8),
                         33*forward.y+self.effect_rng.uniform(-8, 8), -36)
            start_effect(s["effects"][BEER_DROP], mouth, velocity, .90, V(.05, .05, .13))
            drink["drip_timer"] = .055

    def emit_sweat(self, s, dt):
        if not s["held"]:
            s["sweat_timer"] = 0.0
            return
        s["sweat_timer"] -= dt
        if s["sweat_timer"] > 0:
            return
        walker = s["walker"]
        front, right = walker.get_actor_forward_vector(), walker.get_actor_right_vector()
        side = self.effect_rng.choice((-1, 1))
        compression = 1.0-.28*s["crouch_pose"]
        height = (50+s["stand_height"])*compression-s["stand_height"]+s["capsule_drop"]
        cheek = vector_add(euclidean_location(walker), V(24*front.x+15*side*right.x,
                                                        24*front.y+15*side*right.y, height))
        velocity = V(14*front.x+25*side*right.x, 14*front.y+25*side*right.y, -21)
        start_effect(s["effects"][SWEAT_DROP], cheek, velocity, .85, V(.045, .045, .085))
        s["sweat_timer"] = .20 if s["held"] == "Heladera" else .35

    def animate_liquids(self, s, dt):
        channel = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
        debug = unreal.DrawDebugTrace.NONE
        walker = s["walker"]
        for key in (BEER_DROP, SWEAT_DROP):
            for effect in s["effects"][key]:
                if not effect["lifetime"]:
                    continue
                effect["age"] += dt
                previous = effect["position"]
                velocity = effect["velocity"]
                position = vector_add(previous, V(velocity.x*dt, velocity.y*dt,
                                                  velocity.z*dt-490*dt*dt))
                hit = unreal.SystemLibrary.line_trace_single(
                    walker, project_location(walker, previous), project_location(walker, position),
                    channel, False, [walker], debug)
                if hit is not None or position.z <= 0:
                    if key == BEER_DROP:
                        ground = beer_impact_position(walker, hit, position)
                        if ground is not None:
                            start_effect(s["effects"][BEER_SPLASH], vector_add(ground, V(0, 0, 1.3)),
                                         V(), 3.8, V(.09, .075, .012))
                    stop_effect(effect)
                elif effect["age"] >= effect["lifetime"]:
                    stop_effect(effect)
                else:
                    effect["position"] = position
                    effect["velocity"] = V(velocity.x, velocity.y, velocity.z-980*dt)
                    place_actor(effect["actor"], position, False, True)
        for effect in s["effects"][BEER_SPLASH]:
            if not effect["lifetime"]:
                continue
            effect["age"] += dt
            ratio = effect["age"] / effect["lifetime"]
            if ratio >= 1:
                stop_effect(effect)
            else:
                spread = min(1.0, effect["age"]*7) * min(1.0, (1-ratio)*4)
                effect["actor"].set_actor_scale3d(V(.09+.13*spread, .075+.09*spread, .012))

    def update_liquid_effects(self, s, dt):
        if not s["liquid_effects_enabled"]:
            return
        try:
            self.emit_beer_spill(s, dt)
            self.emit_sweat(s, dt)
            self.animate_liquids(s, dt)
        except Exception:
            s["liquid_effects_enabled"] = False
            unreal.log_warning("FleteBosque PIE - efectos de líquido:\n" + traceback.format_exc())
            for key in (BEER_DROP, BEER_SPLASH, SWEAT_DROP):
                for effect in s["effects"][key]:
                    if effect["lifetime"]:
                        try:
                            stop_effect(effect)
                        except (AttributeError, RuntimeError, TypeError):
                            unreal.log_warning("FleteBosque PIE - no se pudo ocultar una gota.")

    def animate_smoke(self, s, dt):
        truck = s["truck"]
        velocity = truck.get_velocity()
        speed = math.hypot(velocity.x, velocity.y)
        pool = s["effects"][EXHAUST_SMOKE]
        if speed > 60 and s["tailpipe"] is not None:
            s["smoke_timer"] -= dt
            if s["smoke_timer"] <= 0:
                front = truck.get_actor_forward_vector()
                outlet = vector_add(euclidean_location(s["tailpipe"]), scaled(front, -6))
                drift = V(-102*front.x+self.effect_rng.uniform(-20, 20),
                          -102*front.y+self.effect_rng.uniform(-20, 20), self.effect_rng.uniform(18, 32))
                start_effect(pool, outlet, drift, 1.35, V(.12, .12, .10))
                s["smoke_timer"] += .13 - .075*min(1.0, speed/2100)
                s["smoke_timer"] = max(0.0, s["smoke_timer"])
        else:
            s["smoke_timer"] = 0.0
        for effect in pool:
            if not effect["lifetime"]:
                continue
            effect["age"] += dt
            ratio = effect["age"]/effect["lifetime"]
            if ratio >= 1:
                stop_effect(effect)
                continue
            actor = effect["actor"]
            position = vector_add(effect["position"], scaled(effect["velocity"], dt))
            effect["position"] = position
            width = .12 + .61*ratio
            place_actor(actor, position, False, True)
            actor.set_actor_scale3d(V(width*1.22, width, width*.83))
            if effect["material"] is not None:
                effect["material"].set_scalar_parameter_value("Opacidad", .75*(1-ratio)**1.5)

    def push_cargo(self, s):
        walker = s["walker"]
        position = euclidean_location(walker)
        forward = walker.get_actor_forward_vector()
        closest = PUNCH_REACH
        target = None
        for name in ("Caja", "Valija"):
            item = s["cargo_state"].get(name)
            if not item or item["stage"] != "por cargar":
                continue
            center = euclidean_location(item["center"])
            delta = vector_sub(center, position)
            reach = math.hypot(delta.x, delta.y)
            ahead = delta.x*forward.x + delta.y*forward.y
            if 0 < reach <= closest and ahead >= .75*reach and abs(delta.z) <= 105:
                target = name, item, center
                closest = reach
        if target is None:
            return

        name, item, center = target
        destination = vector_add(center, V(68*forward.x, 68*forward.y, 0))
        start = V(position.x, position.y, center.z)
        size = item["center"].get_actor_scale3d()
        half_size = V(size.x*50, size.y*50, max(1, size.z*50-2))
        ignored = [walker, *(actor for actor, _ in item["parts"])]
        channel = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
        debug = unreal.DrawDebugTrace.NONE
        world_center = project_location(walker, center)
        if unreal.SystemLibrary.line_trace_single(walker, project_location(walker, start), world_center,
                                                  channel, False, ignored, debug):
            return
        if unreal.SystemLibrary.box_trace_single(walker, world_center, project_location(walker, destination),
                                                 half_size, R(), channel, False, ignored, debug):
            return
        for actor, offset in item["parts"]:
            place_actor(actor, vector_add(destination, offset), False, True)
        self.say(s, "Empujaste la " + name.lower() + ".")

    def animate_punch(self, s, dt):
        punch = s["punch"]
        if punch is None:
            return
        if s["held"] or s["drinking"] is not None:
            s["punch"] = None
            return
        previous = punch["elapsed"]
        elapsed = previous + dt
        if previous < PUNCH_PEAK <= elapsed:
            self.push_cargo(s)
        if elapsed >= PUNCH_DURATION:
            s["punch"] = None
            return
        reach = min(elapsed/PUNCH_PEAK, (PUNCH_DURATION-elapsed)/(PUNCH_DURATION-PUNCH_PEAK))
        punch["elapsed"] = elapsed
        punch["reach"] = reach*reach*(3-2*reach)

    def in_workshop(self, s):
        position = euclidean_location(s["truck"])
        return abs(position.x-WORKSHOP_X) <= 220 and abs(position.y-WORKSHOP_Y) <= 115

    def paint_truck(self, s, color_index):
        if not s["paint_meshes"]:
            self.say(s, "No se encontraron piezas de carrocería para pintar.")
            return
        label, materials = self.paint_options[color_index]
        for mesh, finish in s["paint_meshes"]:
            mesh.set_material(0, materials[finish])
        self.say(s, "Peter pintó la F-100 de " + label.lower() + ".")

    def update_peter(self, s, dt):
        dialogue = s["peter_dialogue"]
        if not dialogue or s["peter_time"] <= 0:
            return
        s["peter_time"] -= dt
        if s["peter_time"] <= 0:
            dialogue.set_actor_hidden_in_game(True)
            return
        eye = euclidean_location(s["camera"])
        angle = math.degrees(math.atan2(eye.y-PETER_Y, eye.x-PETER_X))
        dialogue.set_actor_rotation(R(yaw=angle), True)

    def rope_action(self, s, position):
        fixed, receiver = s["rope_fixed"], s["rope_receiver"]
        if not fixed or not receiver:
            return None
        mode = s["rope_mode"]
        near_fixed = distance(position, euclidean_location(fixed)) <= 115
        near_receiver = distance(position, euclidean_location(receiver)) <= 115
        if mode == "en mano":
            if near_receiver:
                return "enganchar soga"
            if near_fixed:
                return "devolver gancho"
            return "llevar gancho al otro lado"
        if mode == "atada" and near_receiver:
            return "soltar soga"
        if mode == "suelta" and near_fixed:
            return "agarrar gancho"
        return None

    def use_rope(self, s, action):
        if action == "agarrar gancho":
            s["rope_mode"] = "en mano"
            self.say(s, "Rodeá la caja y apretá E en la argolla del otro lado.")
        elif action == "enganchar soga":
            s["rope_mode"] = "atada"
            self.say(s, "Soga enganchada. Carga asegurada.")
        elif action == "soltar soga":
            s["rope_mode"] = "suelta"
            self.say(s, "Soga desenganchada. El gancho volvió al lado fijo.")
        elif action == "devolver gancho":
            s["rope_mode"] = "suelta"
            self.say(s, "Gancho guardado.")

    def update_rope(self, s):
        fixed, receiver, hook = s["rope_fixed"], s["rope_receiver"], s["rope_hook"]
        if not fixed or not receiver or not hook:
            return
        start = euclidean_location(fixed)
        right = s["truck"].get_actor_right_vector()
        mode = s["rope_mode"]
        points = [start]
        if mode == "atada":
            items = [item for item in s["cargo_state"].values() if item["stage"] == "en caja"]
            for item in items:
                center = euclidean_location(item["center"])
                top = vector_add(center, V(0, 0, item["height"]/2+4))
                points.append(top)
            points[1:] = sorted(points[1:], key=lambda p: (p.x-start.x)*right.x + (p.y-start.y)*right.y)
            end = euclidean_location(receiver)
        elif mode == "en mano":
            walker = s["walker"]
            end = vector_add(euclidean_location(walker), scaled(walker.get_actor_forward_vector(), 36))
            end.z -= 36
        else:
            end = vector_add(vector_add(start, scaled(right, -9)), V(0, 0, -24))
        points.append(end)
        place_actor(hook, end, False, True)
        for index, link in enumerate(s["rope_links"]):
            visible = index+1 < len(points)
            link.set_actor_hidden_in_game(not visible)
            if visible:
                a, b = points[index:index+2]
                delta = vector_sub(b, a)
                horizontal = math.hypot(delta.x, delta.y)
                place_actor(link, scaled(vector_add(a, b), .5), False, True)
                link.set_actor_rotation(R(yaw=math.degrees(math.atan2(delta.y, delta.x)),
                                          pitch=math.degrees(math.atan2(delta.z, horizontal))), True)
                link.set_actor_scale3d(V(max(.01, math.hypot(horizontal, delta.z)/100), .032, .032))

    def at_fuel_pump(self, s):
        truck = s["truck"]
        p, v = euclidean_location(truck), truck.get_velocity()
        return (abs(p.z) < 180 and math.hypot(v.x, v.y) < 45
                and any(math.hypot(p.x-STATION_X-dx, p.y-STATION_Y+655) < 310
                        for dx in STATION_PUMPS))

    def update_station(self, s, dt):
        t = s["surface_time"]
        for i, (actor, home) in enumerate(s["bidet_water"]):
            phase = (t*2.5+i*.125) % 1
            place_actor(actor, V(home.x+3*math.sin(phase*math.tau),
                                       home.y-17*phase, 70+51*4*phase*(1-phase)),
                                     False, True)
        if not s["driving"]:
            s["fueling"] = False
            return
        truck = s["truck"]
        speed = truck.get_velocity()
        if s["fueling"] and self.at_fuel_pump(s):
            s["fuel"] = min(100.0, s["fuel"]+dt*24)
            if s["fuel"] >= 100:
                s["fueling"] = False
                self.say(s, "Tanque lleno.")
            return
        s["fueling"] = False
        s["fuel"] = max(0.0, s["fuel"] - math.hypot(speed.x, speed.y)*dt/1900)
        if s["fuel"] == 0:
            component = getattr(unreal, "ChaosVehicleMovementComponent", None)
            movement = truck.get_component_by_class(component) if component else None
            if movement:
                movement.set_throttle_input(0)

    def start_bathroom(self, s, action, fixture):
        walker = s["walker"]
        walker.un_crouch()
        walker.character_movement.stop_movement_immediately()
        seated = action == "sentarse en el bidet"
        x, y = fixture
        yaw = -90 if seated else 90
        place_actor(walker, V(x, y-91, s["stand_height"]+15), True, False)
        walker.set_actor_rotation(R(yaw=yaw), True)
        s["yaw"] = 48 if seated else yaw
        s["pitch"] = -13
        s["punch"] = None
        s["bathroom"] = dict(elapsed=0.0, seated=seated, fixture=fixture)
        self.say(s, "Ahhh, qué alivio..." if seated else "Usando el inodoro...")

    def animate_bathroom(self, s, dt):
        state = s["bathroom"]
        state["elapsed"] += dt
        time = state["elapsed"]
        seated = state["seated"]
        duration = 2.9 if seated else 3.65
        blend = max(0.0, min(1.0, time/.42, (duration-time)/.52))
        blend = blend*blend*(3-2*blend)
        walker = s["walker"]
        walker.character_movement.stop_movement_immediately()
        s["crouch_pose"] = 0.0
        s["capsule_drop"] = 0.0
        for actor, origin, angle, scale, gait, eye in s["outfit"]:
            label = actor.get_actor_label()
            x, y, z = origin.x, origin.y, origin.z
            pitch, roll = angle.pitch, angle.roll
            sx, sy, sz = scale.x, scale.y, scale.z
            if seated:
                if gait == "Pantalon":
                    x, z = x-60*blend, z-3*blend
                    pitch -= 62*blend
                elif gait == "Borcego":
                    x -= 43*blend
                else:
                    x -= 86*blend
                    if gait == "Brazo":
                        pitch += 20*blend
                if label.startswith("Turro - Sonrisa"):
                    sy *= 1+.32*blend
                    sz *= 1+.30*blend
                    z += 2*blend
                elif " - Ceja" in label:
                    roll += (1 if y > 0 else -1)*15*blend
            elif label.startswith("Cintura"):
                actor.get_editor_property("static_mesh_component").set_material(
                    0, s["skin_material"] if blend > .35 else s["pants_material"])
            elif gait == "Pantalon":
                z -= 19*blend
                sz *= 1-.45*blend
            elif gait == "Brazo":
                x += 5*blend
                pitch += 30*blend
                y *= 1-.25*blend
            actor.set_actor_relative_location(V(x, y, z), False, True)
            actor.set_actor_relative_rotation(R(yaw=angle.yaw, pitch=pitch, roll=roll), False, True)
            if not eye:
                actor.set_actor_scale3d(V(sx, sy, sz))
        if seated:
            for actor, scale in s["eyes"][0]["parts"]:
                actor.set_actor_scale3d(V(scale.x, scale.y, scale.z*(1-.83*blend)))
        for actor in s["bath_skin"]:
            actor.set_actor_hidden_in_game(seated or blend <= .35)
        for i, drop in enumerate(s["toilet_stream"]):
            visible = not seated and .64 < time < 3.05
            drop.set_actor_hidden_in_game(not visible)
            if visible:
                x, y = state["fixture"]
                t = (time*4.5+i/len(s["toilet_stream"])) % 1
                place_actor(drop, V(x, y-72+70*t, 64+15*t*(1-t)),
                                        False, True)
        if time >= duration:
            s["bathroom"] = None
            self.say(s, "Listo.")

    def interaction_target(self, s):
        if s["bathroom"] is not None:
            return None, None
        if s["driving"]:
            if s["fuel"] < 100 and self.at_fuel_pump(s):
                return "cancelar carga de combustible" if s["fueling"] else "cargar combustible", None
            return "bajar", None
        if s["drinking"] is not None:
            return "tomando birra", None
        if s["held"]:
            return "dejar carga", None
        position = euclidean_location(s["walker"])
        for x, y, action in BATHROOM_FIXTURES:
            if math.hypot(position.x-x, position.y-(y-87)) < 96 and position.y < y-28:
                return action, (x, y)
        closest_can = min(s["paint_cans"], default=None,
                          key=lambda can: distance(position, can[1]))
        if closest_can and distance(position, closest_can[1]) <= PAINT_REACH:
            return "pintar la F-100", closest_can[0]
        rope_action = self.rope_action(s, position)
        if rope_action:
            return rope_action, None
        if s["peter_dialogue"] and distance(position, V(PETER_X, PETER_Y, 0)) <= 220:
            return "hablar con Peter", None
        beer = min(s["beers"], default=None, key=lambda a: distance(position, euclidean_location(a)))
        if beer is not None and distance(position, euclidean_location(beer)) <= BEER_RADIUS:
            return "agarrar birra", beer
        cargo = self.nearby_cargo(s)
        truck_distance = distance(position, euclidean_location(s["truck"]))
        if cargo and cargo[0] <= truck_distance:
            return "agarrar carga", cargo
        if truck_distance <= BOARD_RADIUS:
            return "subir a la F-100", None
        return None, None

    def interact(self, pc, s):
        action, target = self.interaction_target(s)
        if action in ("usar el inodoro", "sentarse en el bidet"):
            self.start_bathroom(s, action, target)
        elif action == "cargar combustible":
            s["fueling"] = True
            self.say(s, "Cargando combustible. Mantené la F-100 frenada.")
        elif action == "cancelar carga de combustible":
            s["fueling"] = False
        elif action in ("subir a la F-100", "bajar"):
            self.toggle_truck(pc, s)
        elif action in ("agarrar gancho", "enganchar soga", "soltar soga", "devolver gancho"):
            self.use_rope(s, action)
        elif action == "hablar con Peter":
            s["peter_time"] = 8.0
            s["peter_dialogue"].set_actor_hidden_in_game(False)
            self.say(s, "Tocá E junto al tarro del color que quieras para la F-100.")
        elif action == "pintar la F-100":
            self.paint_truck(s, target)
        elif action == "agarrar birra":
            self.drink(s, target)
        elif action in ("agarrar carga", "dejar carga"):
            self.handle_cargo(s, target)
        elif action is None:
            self.say(s, "Acercate a la F-100, a una birra o a la carga.")

    def update_walk_input(self, s, pressed, previous):
        walker = s["walker"]
        crouch = "LeftControl" in pressed or "RightControl" in pressed
        if crouch != s["crouch_input"]:
            if crouch:
                walker.crouch()
            else:
                walker.un_crouch()
            s["crouch_input"] = crouch
        normal_speed = CARRY_SPEEDS.get(s["held"], WALK_SPEED)
        sprint = not crouch and not s["held"] and ("LeftShift" in pressed or "RightShift" in pressed)
        speed = RUN_SPEED if sprint else normal_speed
        if speed != s["walk_speed"]:
            movement = walker.character_movement
            movement.set_editor_property("max_walk_speed", speed)
            movement.set_editor_property("max_walk_speed_crouched", CROUCH_SPEED*normal_speed/WALK_SPEED)
            s["walk_speed"] = speed
        if "SpaceBar" in pressed and "SpaceBar" not in previous and not crouch:
            walker.jump()
        elif "SpaceBar" in previous and "SpaceBar" not in pressed:
            walker.stop_jumping()

    def spill_cargo(self, s, speed, jump_velocity=None):
        if s["rope_mode"] == "atada":
            return
        fallen = []
        for name, item in s["cargo_state"].items():
            if item["stage"] != "en caja":
                continue
            origin = euclidean_location(item["center"])
            ground = item["height"]/2+9
            duration = .58
            if jump_velocity is None:
                position = euclidean_location(s["truck"])
                side = 1 if position.y <= MUD_Y else -1
                landing = V(origin.x + min(230, speed*.25), position.y+side*240, ground)
            else:
                side = -1 if len(fallen) % 2 else 1
                sideways = side*(175+45*len(fallen))
                upward = max(0, jump_velocity.z)*.7
                duration = (upward + math.sqrt(upward**2 + 1960*max(0, origin.z-ground)))/980
                duration = max(.58, duration)
                landing = V(origin.x + jump_velocity.x*duration*.48 - jump_velocity.y/speed*sideways,
                            origin.y + jump_velocity.y*duration*.48 + jump_velocity.x/speed*sideways,
                            ground)
            for actor, _ in item["parts"]:
                actor.detach_from_actor(*((unreal.DetachmentRule.KEEP_WORLD,)*3))
                actor.set_actor_rotation(R(), True)
            item["stage"] = "cayendo"
            item["fall"] = dict(origin=origin, landing=landing, elapsed=0.0,
                                duration=duration, arc=200 if jump_velocity is None else 490*duration**2)
            fallen.append(name)
            if jump_velocity is None:
                break
        if fallen:
            self.say(s, f"Carga caída: {', '.join(fallen)}. Frená y bajate para volver a cargar.")

    def update_ramp(self, s):
        start, end = ROUTE[6:8]
        dx, dy = end[0]-start[0], end[1]-start[1]
        length = math.hypot(dx, dy)
        ux, uy = dx/length, dy/length
        truck = s["truck"]
        position = euclidean_location(truck)
        x, y = position.x-start[0], position.y-start[1]
        along = x*ux + y*uy
        previous = s["ramp_along"]
        s["ramp_along"] = along
        if not s["driving"] or previous is None or not previous < RAMP_END <= along:
            return
        if abs(y*ux-x*uy) > RAMP_WIDTH/2 or position.z < RAMP_HEIGHT-80:
            return
        velocity = truck.get_velocity()
        if velocity.x*ux+velocity.y*uy > 100:
            self.spill_cargo(s, math.hypot(velocity.x, velocity.y), velocity)

    def hit_pedestrian(self, s, x, y, z, old, ux, uy):
        if s["driving"] or s["bathroom"] is not None or s["pedestrian_immunity"] > 0:
            return
        walker = s["walker"]
        p = euclidean_location(walker)
        ground = p.z-walker.capsule_component.get_scaled_capsule_half_height()
        if abs(ground-z) > 82:
            return
        dx, dy = x-old.x, y-old.y
        distance_sq = dx*dx+dy*dy
        if 0 < distance_sq < 250**2:
            t = max(0.0, min(1.0, ((p.x-old.x)*dx+(p.y-old.y)*dy)/distance_sq))
            x, y = old.x+t*dx, old.y+t*dy
        ox, oy = p.x-x, p.y-y
        if ((ox*ux+oy*uy)/238)**2 + ((-ox*uy+oy*ux)/120)**2 >= 1:
            return

        s["pedestrian_fall"] = 0.0
        s["pedestrian_immunity"] = 2.45
        s["punch"] = None
        walker.character_movement.stop_movement_immediately()
        self.say(s, "¡Te chocaron! El Turro se levanta solo.")

    def animate_pedestrian_fall(self, s, dt):
        if s["vehicle_tumble"]:
            self.animate_vehicle_tumble(s, dt)
            return
        elapsed = s["pedestrian_fall"] + dt
        down = min(1.0, elapsed/.25)
        recovery = max(0.0, min(1.0, (elapsed-1.03)/.62))
        blend = down*down*(3-2*down) * (1-recovery*recovery*(3-2*recovery))
        s["walker"].character_movement.stop_movement_immediately()
        self.apply_fall_pose(s, 86*blend, 0, 0)
        s["pedestrian_fall"] = None if elapsed >= 1.65 else elapsed

    def apply_fall_pose(self, s, pitch, tuck, pivot_lift):
        angle = math.radians(pitch)
        c, sin = math.cos(angle), math.sin(angle)
        capsule = s["walker"].capsule_component.get_scaled_capsule_half_height()
        drop = s["stand_height"] - capsule
        compression = 1.0 - .28*s["crouch_pose"]
        pivot = -capsule+15+pivot_lift
        for part, origin, base, _, gait, _ in s["outfit"]:
            height = (origin.z+s["stand_height"])*compression - s["stand_height"]+drop
            x = origin.x
            if gait in ("Pantalon", "Borcego"):
                height += (22 if gait == "Pantalon" else 38)*tuck
                x += (18 if gait == "Pantalon" else 27)*tuck
            lift = height-pivot
            part.set_actor_relative_location(
                V(x*c-lift*sin, origin.y, pivot+x*sin+lift*c), False, True)
            part.set_actor_relative_rotation(
                R(pitch=base.pitch+math.degrees(angle), yaw=base.yaw, roll=base.roll),
                False, True)

    def animate_vehicle_tumble(self, s, dt):
        walker = s["walker"]
        movement = walker.character_movement
        elapsed = s["pedestrian_fall"] + dt
        s["pedestrian_fall"] = elapsed
        if s["tumble_landing"] is None:
            if elapsed < .14 or (movement.is_falling() and elapsed < 4.0):
                self.apply_fall_pose(s, min(18, elapsed*55), 0, 0)
                return
            s["tumble_landing"] = elapsed

        landed = elapsed-s["tumble_landing"]
        if landed < .92:
            progress = landed/.92
            eased = progress*progress*(3-2*progress)
            tuck = math.sin(math.pi*min(1.0, progress*1.10))
            self.apply_fall_pose(s, 18+(806-18)*eased, tuck, 55*tuck)
        else:
            movement.stop_movement_immediately()
            rise = max(0.0, min(1.0, (landed-1.23)/.62))
            rise = rise*rise*(3-2*rise)
            self.apply_fall_pose(s, 86*(1-rise), 0, 0)
        if landed >= 1.85:
            s["pedestrian_fall"] = None
            s["vehicle_tumble"] = False
            s["pedestrian_immunity"] = .65

    def update_railway(self, s, dt):
        train = s["rail_train"]
        if train is None:
            return
        s["rail_clock"] += max(0.0, dt)
        clock = s["rail_clock"]+10
        cycle, phase = divmod(clock, RAIL_INTERVAL)
        signed = phase-RAIL_INTERVAL if phase >= RAIL_INTERVAL-11 else phase
        on_track = -11 <= signed < 10
        train_y = RAIL_Y-493+1450*signed if on_track else -23000
        if abs(euclidean_location(train).y-train_y) > .01:
            place_actor(train, V(RAIL_X, train_y, 0), False, True)

        for i, puff in enumerate(s["rail_smoke"]):
            age = (s["rail_clock"]+i*.17) % 2.65
            visible = on_track and signed-age >= -11
            puff.set_actor_hidden_in_game(not visible)
            if visible:
                size = .14+.44*math.sin(math.pi*age/2.65)
                place_actor(puff, V(RAIL_X+age*29+13*math.sin(i*2.1+age),
                                          train_y-98-age*1490, 373+age*131), False, True)
                puff.set_actor_scale3d(V(size, size*1.11, size*.86))

        if -8 <= signed < -5:
            openness = (-5-signed)/3
        elif -5 <= signed < 5:
            openness = 0.0
        elif 5 <= signed < 8:
            openness = (signed-5)/3
        else:
            openness = 1.0
        angle = math.radians(84*openness)
        if angle != s["rail_angle"]:
            s["rail_angle"] = angle
            for actor, offset in s["rail_arms"]:
                place_actor(actor, V(RAIL_X-575, RAIL_Y-655+offset*math.cos(angle),
                      91+offset*math.sin(angle)), False, True)
                actor.set_actor_rotation(R(roll=-math.degrees(angle)), True)
        flash = int(s["rail_clock"]*3.5)%2 if -8 <= signed < 8 else -1
        if flash != s["rail_flash"]:
            s["rail_flash"] = flash
            for group, lenses in enumerate(s["rail_lights"]):
                for lens in lenses:
                    lens.set_actor_hidden_in_game(flash != group)

        pos = euclidean_location(s["truck"])
        if (on_track and s["rail_hit"] != cycle and abs(pos.x-RAIL_X) < 325
                and -35 < pos.z < 285 and -4410 < pos.y-train_y < 650):
            s["rail_hit"] = cycle
            side = 1 if pos.x >= RAIL_X else -1
            impulse = V(side*1120, 1520, 1730)
            s["mud_mesh"].add_impulse(impulse, "", True)
            s["mud_mesh"].add_angular_impulse_in_degrees(V(220, side*225, side*145), "", True)
            s["rope_mode"] = "suelta"
            self.say(s, "¡El tren se llevó puesta la F-100!")
            self.spill_cargo(s, math.hypot(impulse.x, impulse.y), impulse)

    def update_traffic(self, s, dt):
        s["traffic_time"] += dt
        s["pedestrian_immunity"] = max(0.0, s["pedestrian_immunity"]-dt)
        s["traffic_cooldown"] = max(0, s["traffic_cooldown"]-dt)
        truck = s["truck"]
        pos = euclidean_location(truck)
        gate_requested = False
        for actor, (route, start, speed) in s["traffic"]:
            x, y, z, ux, uy, pitch = traffic_position(route, start+speed*s["traffic_time"])
            old = euclidean_location(actor)
            place_actor(actor, V(x, y, z), False, True)
            actor.set_actor_rotation(R(yaw=math.degrees(math.atan2(uy, ux)), pitch=pitch), True)
            index = int(actor.get_actor_label().rsplit(" ", 1)[1])
            spokes, wheels, emitter, puffs = s["traffic_fx"][index]
            radius = (34, 31, 32, 30, 29, 32, 34)[index]
            spin = -math.degrees(speed*s["traffic_time"]/radius) % 360
            for wheel in wheels:
                wheel.set_actor_relative_rotation(R(pitch=spin, roll=90), False, True)
            for spoke, angle in spokes:
                spoke.set_actor_relative_rotation(R(pitch=angle+spin), False, True)
            if emitter:
                origin = euclidean_location(emitter)
                for j, puff in enumerate(puffs):
                    phase = (s["traffic_time"]*1.8+j/4+index*.13) % 1.0
                    trail = 12+phase*118
                    scale = .04+.18*math.sin(math.pi*phase)
                    place_actor(puff, V(origin.x-ux*trail, origin.y-uy*trail, origin.z+phase*30),
                        False, True)
                    puff.set_actor_scale3d(V(scale, scale, scale*.78))
            if abs(y-CHECK_Y) < 670 and abs(z-HIGHWAY_HEIGHT) < 40:
                gate_requested |= -1850 < (x-CHECK_X)*ux < 420
            self.hit_pedestrian(s, x, y, z, old, ux, uy)
            if s["traffic_cooldown"] or not -45 < pos.z-z < 165:
                continue
            # Barrido del auto en el cuadro, descartando el salto de fin de recorrido.
            dx, dy = x-old.x, y-old.y
            travel_sq = dx*dx+dy*dy
            if 0 < travel_sq < 250**2:
                t = max(0.0, min(1.0, ((pos.x-old.x)*dx+(pos.y-old.y)*dy)/travel_sq))
                x, y = old.x+t*dx, old.y+t*dy
            ox, oy = pos.x-x, pos.y-y
            longitudinal, lateral = ox*ux+oy*uy, -ox*uy+oy*ux
            if (longitudinal/385)**2 + (lateral/183)**2 >= 1:
                continue
            velocity = truck.get_velocity()
            relative = math.hypot(ux*speed-velocity.x, uy*speed-velocity.y)
            if relative < 240:
                continue
            side = -1 if lateral < 0 else 1
            impulse = V(ux*610-uy*side*465, uy*610+ux*side*465, 665)
            mesh = s["mud_mesh"]
            mesh.add_impulse(impulse, "", True)
            mesh.add_angular_impulse_in_degrees(V(ux*side*98, uy*side*98, side*72), "", True)
            s["traffic_cooldown"] = 1.25
            s["rope_mode"] = "suelta"
            self.spill_cargo(s, math.hypot(impulse.x, impulse.y), impulse)

        if abs(pos.x-CHECK_X) < 340 and abs(pos.y-CHECK_Y) < 740 and pos.z > HIGHWAY_HEIGHT-70:
            gate_requested |= s["gate_height"] > 0
        direction = 1 if gate_requested else -1
        height = max(0.0, min(390.0, s["gate_height"]+direction*dt*520))
        if height != s["gate_height"]:
            s["gate_height"] = height
            for actor, home in s["gate_parts"]:
                place_actor(actor, V(home.x, home.y, home.z+height), False, True)

    def animate_stream_and_mud(self, s, dt):
        s["surface_time"] += dt
        t = s["surface_time"]
        dx = ROUTE[6][0]-ROUTE[5][0]
        dy = ROUTE[6][1]-ROUTE[5][1]
        length = math.hypot(dx, dy)
        for i, (actor, home) in enumerate(s["stream_streaks"]):
            slide = (t*(85+i%4*19) + i*41) % 440 - 220
            place_actor(actor, V(home.x-slide*dy/length, home.y+slide*dx/length,
                                       home.z+.3*math.sin(t*3+i)), False, True)

        mover = s["truck"] if s["driving"] else s["walker"]
        pos, velocity = euclidean_location(mover), mover.get_velocity()
        speed = math.hypot(velocity.x, velocity.y)
        near = MUD_START-1200 < pos.x < MUD_END+1200 and abs(pos.y-MUD_Y) < 1700
        if near:
            for i, (actor, scale) in enumerate(s["mud_ripples"]):
                pulse = 1 + .46*math.sin(t*4+i*.91)
                actor.set_actor_scale3d(V(scale.x*pulse, scale.y/pulse, scale.z))
        splashing = (MUD_START < pos.x < MUD_END and abs(pos.y-MUD_Y) < 540
                     and pos.z < 200 and speed > 95)
        if splashing != s["mud_splash_visible"]:
            for actor in s["mud_splash"]:
                actor.set_actor_hidden_in_game(not splashing)
            s["mud_splash_visible"] = splashing
        if splashing:
            ux, uy = velocity.x/speed, velocity.y/speed
            spread = 145 if s["driving"] else 25
            for i, actor in enumerate(s["mud_splash"]):
                phase = (t*(2.45+i%3*.21)+i*.117) % 1
                side = -1 if i%2 else 1
                lateral = side*(spread + phase*(47+i%4*11))
                trail = (135 if s["driving"] else 16)+phase*min(speed*.16, 135)
                height = 9+(120 if s["driving"] else 57)*4*phase*(1-phase)
                place_actor(actor, V(pos.x-ux*trail-uy*lateral,
                                           pos.y-uy*trail+ux*lateral, height), False, True)

    def update_mud(self, s, dt):
        for item in s["cargo_state"].values():
            if item["stage"] != "cayendo":
                continue
            fall = item["fall"]
            fall["elapsed"] += dt
            alpha = min(1.0, fall["elapsed"]/fall["duration"])
            center = vector_add(fall["origin"], scaled(vector_sub(fall["landing"], fall["origin"]), alpha))
            center.z += fall["arc"]*alpha*(1-alpha)
            for actor, offset in item["parts"]:
                place_actor(actor, vector_add(center, offset), False, True)
            if alpha >= 1:
                item["stage"] = "caido"
                del item["fall"]

        truck = s["truck"]
        position = euclidean_location(truck)
        inside = MUD_START <= position.x <= MUD_END and abs(position.y-MUD_Y) <= 550
        previous = s["mud_position"]
        s["mud_position"] = position
        if inside != s["in_mud"]:
            s["in_mud"] = inside
            damping = s["dry_damping"] + (2.15 if inside else 0)
            s["mud_mesh"].set_linear_damping(damping)
        if not (inside and s["driving"] and previous):
            return
        velocity = truck.get_velocity()
        speed = math.hypot(velocity.x, velocity.y)
        if speed < 315 and s["previous_speed"] < 380:
            return
        if any(previous.x < ridge <= position.x or position.x <= ridge < previous.x
               for ridge in MUD_RIDGES):
            self.spill_cargo(s, speed)

    def update_damage(self, s, dt):
        s["impact_cooldown"] = max(0.0, s["impact_cooldown"] - dt)
        velocity = s["truck"].get_velocity()
        speed = math.hypot(velocity.x, velocity.y)
        lost_speed = s["previous_speed"] - speed
        if s["driving"] and not s["in_mud"] and dt <= .09 and lost_speed > 440 and not s["impact_cooldown"]:
            damage = min(35, max(10, round(lost_speed / 36)))
            s["health"] = max(0, s["health"] - damage)
            s["impact_cooldown"] = .7
            self.say(s, f"Impacto fuerte. -{damage} de vida.")
        s["previous_speed"] = speed

    def animate_walk(self, s, dt):
        walker = s["walker"]
        velocity = walker.get_velocity()
        speed = math.hypot(velocity.x, velocity.y)
        weight = 0.0 if walker.character_movement.is_falling() else min(1.0, speed / 335.0)
        run = max(0.0, min(1.0, (speed-WALK_SPEED)/(RUN_SPEED-WALK_SPEED)))
        s["phase"] = (s["phase"] + speed * dt * math.tau / 195.0) % math.tau
        previous_pose = s["crouch_pose"]
        height = s["stand_height"]
        drop = height - walker.capsule_component.get_scaled_capsule_half_height()
        target = float(drop > .1)
        pose = previous_pose + max(-12*dt, min(12*dt, target-previous_pose))
        compression = 1.0 - .28*pose
        pose_changed = pose != previous_pose
        drink = s["drinking"]
        punch = s["punch"]
        previous_carry = s.get("carry_pose", 0.0)
        carry_target = 1.0 if s["held"] == "Heladera" else (.68 if s["held"] else 0.0)
        carry = previous_carry + max(-dt*6, min(dt*6, carry_target-previous_carry))
        s["carry_pose"] = carry
        for actor, origin, angle, scale, gait, eye in s["outfit"]:
            y, yaw = origin.y, angle.yaw
            if gait:
                step = math.sin(s["phase"]) * weight * (-1 if origin.y < 0 else 1)
                if gait == "Brazo":
                    swing, lift, tilt = -2*step, 0, -(24+12*run)*step
                    if carry > 0:
                        swing = swing*(1-carry) + 5*carry
                        lift = -2*carry
                        tilt = tilt*(1-carry) + 68*carry
                        y -= (1 if origin.y > 0 else -1)*5*carry
                    elif drink is not None and origin.y > 0:
                        reach = drink["lift"]
                        swing = swing*(1-reach) + 6*reach
                        lift = 2*reach
                        tilt = tilt*(1-reach) + 76*reach
                        y -= 10*reach
                        yaw -= 45*reach
                    elif s["cigarette_hands"][0 if origin.y > 0 else 1] > 0:
                        reach = s["cigarette_hands"][0 if origin.y > 0 else 1]
                        swing = swing*(1-reach) + 6*reach
                        lift = 2*reach
                        tilt = tilt*(1-reach) + 74*reach
                        side = 1 if origin.y > 0 else -1
                        y -= side*16*reach
                        yaw -= side*40*reach
                    elif punch is not None and origin.y > 0:
                        reach = punch["reach"]
                        swing = swing*(1-reach) + 11*reach
                        lift = 1*reach
                        tilt = tilt*(1-reach) + 84*reach
                        y -= 5*reach
                        yaw -= 16*reach
                else:
                    swing = (21+5*run-6*carry)*step
                    lift, tilt = max(0.0, step)*(11+5*run), (17+7*run)*step
                actor.set_actor_relative_rotation(R(pitch=angle.pitch+tilt, yaw=yaw,
                                                    roll=angle.roll), False, True)
            else:
                swing, lift = -carry*(6 if origin.z > -20 else 3), -2*carry
            if gait or pose_changed or carry != previous_carry or drop != s["capsule_drop"]:
                z = (origin.z+lift+height)*compression - height + drop
                actor.set_actor_relative_location(V(origin.x+swing, y, z), False, True)
            if pose_changed and not eye:
                actor.set_actor_scale3d(V(scale.x, scale.y, scale.z*compression))
        s["crouch_pose"], s["capsule_drop"] = pose, drop

    def animate_eyes(self, s, dt):
        duration = .17
        for group in s["eyes"]:
            group["next"] -= dt
            elapsed = -group["next"]
            aperture = 1.0
            if elapsed >= duration:
                group["next"] = self.blink_rng.uniform(2.5, 5.4)
            elif elapsed > 0:
                aperture -= .94*math.sin(math.pi*elapsed/duration)
            compression = 1.0 - .28*s["crouch_pose"] if group["playable"] else 1.0
            factor = aperture*compression
            if factor != group["scale"]:
                for actor, scale in group["parts"]:
                    actor.set_actor_scale3d(V(scale.x, scale.y, scale.z*factor))
                group["scale"] = factor

    def update_view(self, controller, s, pressed, dt):
        mouse_x, mouse_y = controller.get_input_mouse_delta()
        keyboard_turn = int("Right" in pressed) - int("Left" in pressed)
        yaw_delta = mouse_x*MOUSE_SENSITIVITY + keyboard_turn*100*dt
        s["yaw"] = (s["yaw"] + yaw_delta) % 360
        s["pitch"] = max(-65.0, min(12.0, s["pitch"] + mouse_y*MOUSE_SENSITIVITY))

        vehicle = s["driving"]
        orbiting = not vehicle and "RightMouseButton" in pressed
        actor = s["truck"] if vehicle else s["walker"]
        view_yaw = s["yaw"] + (actor.get_actor_rotation().yaw if vehicle else 0)
        yaw = math.radians(view_yaw)
        forward = V(math.cos(yaw), math.sin(yaw), 0)
        right = V(-math.sin(yaw), math.cos(yaw), 0)
        if not vehicle and s["pedestrian_fall"] is None and s["bathroom"] is None:
            x = int("W" in pressed) - int("S" in pressed)
            y = int("D" in pressed) - int("A" in pressed)
            if not orbiting and (yaw_delta or x or y):
                actor.set_actor_rotation(R(yaw=view_yaw), True)
            if x or y:
                actor.add_movement_input(forward, x, False)
                actor.add_movement_input(right, y, False)

        pitch = math.radians(s["pitch"])
        focus = s["camera_focus"]
        focus += (float(orbiting) - focus) * min(1.0, 8*dt)
        s["camera_focus"] = focus
        arm = 660 if vehicle else 380 - 140*focus
        height = 155 if vehicle else 65 - 13*s["crouch_pose"] - 18*focus
        pivot = vector_add(euclidean_location(actor), V(0, 0, height))
        direction = vector_add(scaled(forward, math.cos(pitch)), V(0, 0, math.sin(pitch)))
        eye = vector_add(pivot, scaled(direction, -arm))
        eye.z = max(45.0, eye.z)
        world_pivot = project_location(actor, pivot)
        world_eye = project_location(actor, eye)
        aim_pitch = math.degrees(math.atan2(world_pivot.z-world_eye.z, distance(world_pivot, world_eye)))
        place_actor(s["camera"], eye, False, True)
        s["camera"].set_actor_rotation(R(pitch=aim_pitch, yaw=view_yaw), True)

    def animate_wheels(self, s, dt):
        truck = s["truck"]
        velocity = truck.get_velocity()
        forward = truck.get_actor_forward_vector()
        speed = velocity.x*forward.x + velocity.y*forward.y + velocity.z*forward.z
        if abs(speed) >= 2:
            s["wheel_spin"] = (s["wheel_spin"] - math.degrees(speed*dt/WHEEL_RADIUS)) % 360
        keys = s["pressed"]
        direction = int("D" in keys) - int("A" in keys) if s["driving"] else 0
        target = direction*26
        s["wheel_steer"] += (target-s["wheel_steer"]) * min(1.0, 12*dt)
        for wheel, front in s["wheels"]:
            wheel.set_actor_relative_rotation(
                R(pitch=s["wheel_spin"], yaw=s["wheel_steer"] if front else 0, roll=90),
                False, True)

    def update_checkpoint(self, s, dt):
        text = s["check_text"]
        if not text:
            return
        vehicle = euclidean_location(s["truck"])
        approaching = (CHECK_X-1550 <= vehicle.x <= CHECK_X+1300
                       and abs(vehicle.y-CHECK_Y) < 675
                       and vehicle.z >= HIGHWAY_HEIGHT-60)
        if approaching != s["check_active"]:
            s["check_active"] = approaching
            text.set_actor_hidden_in_game(not approaching)
            if approaching:
                self.say(s, "CONTROL VEHICULAR, PRESENTAR VTV.")
        target = 1.0 if approaching else 0.0
        previous = s["check_step"]
        step = previous + max(-dt*1.7, min(dt*1.7, target-previous))
        s["check_step"] = step
        if step != previous:
            for part, home in s["check_parts"]:
                place_actor(part, V(home.x, home.y-326*step, home.z), False, True)
            place_actor(text, V(CHECK_X-145, CHECK_Y+326*(1-step), HIGHWAY_HEIGHT+295), False, True)
        if approaching:
            eye = euclidean_location(s["camera"])
            pos = euclidean_location(text)
            text.set_actor_rotation(R(yaw=math.degrees(math.atan2(eye.y-pos.y, eye.x-pos.x))), True)

    def update_destination(self, s):
        if not s["arrived"]:
            if distance(euclidean_location(s["truck"]), V(*DROP, 0)) > 550:
                return
            if not all(item["stage"] in ("en caja", "descargando", "entregado")
                       for item in s["cargo_state"].values()):
                return
            s["arrived"] = True
            if s["destination_banner"]:
                s["destination_banner"].set_actor_hidden_in_game(False)
            self.say(s, "¡FELICITACIONES! Llegaste a destino con toda la carga.")

        banner = s["destination_banner"]
        if banner:
            eye = euclidean_location(s["camera"])
            offset = vector_sub(eye, euclidean_location(banner))
            yaw = math.degrees(math.atan2(offset.y, offset.x))
            banner.set_actor_rotation(R(yaw=yaw), True)

    def hud(self, pc, s, dt):
        s["hud"] -= dt
        s["notice_time"] -= dt
        if s["hud"] > 0:
            return
        s["hud"] = .10
        cargo = s["cargo_state"]
        picked = sum(item["stage"] in ("en caja", "descargando", "entregado") for item in cargo.values())
        fallen = [name for name, item in cargo.items() if item["stage"] in ("cayendo", "caido")]
        delivered = sum(item["stage"] == "entregado" for item in cargo.values())
        vehicle = euclidean_location(s["truck"])
        if s["finished"]:
            objective = "¡FELICITACIONES!   |   FLETE COMPLETADO   |   3/3 entregados"
        elif fallen:
            objective = f"RECUPERÁ LA CARGA   |   {', '.join(fallen)}   |   {picked}/3 cargados"
        elif picked < 3:
            meters = round(distance(vehicle, V(*PARKING, 0)) / 100)
            objective = f"01 CARGA   |   {picked}/3 cargados   |   casa a {meters} m"
        else:
            meters = round(distance(vehicle, V(*DROP, 0)) / 100)
            objective = f"02 ENTREGA   |   {delivered}/3 entregados   |   patio a {meters} m"
        if s["driving"]:
            controls = f"WASD conducir | Mouse camara | Nafta {math.ceil(s['fuel'])}%"
            if self.at_fuel_pump(s) and s["fuel"] < 100:
                controls += " | E cancelar carga" if s["fueling"] else " | E cargar combustible"
            else:
                vel = s["truck"].get_velocity()
                controls += (" | E saltar" if math.hypot(vel.x, vel.y) > 100 else " | E bajar")
            if s["in_mud"]:
                controls += " | BARRO: cruzá despacio"
            elif self.in_workshop(s):
                controls += " | Frená y bajá para elegir pintura"
            elif distance(vehicle, V(WORKSHOP_X, WORKSHOP_Y, 0)) < 1300:
                controls += " | Estacioná entre las líneas del taller"
        else:
            action, target = self.interaction_target(s)
            if action == "agarrar carga":
                action = "agarrar " + target[1].lower()
            if action == "pintar la F-100":
                action = "pintar de " + self.paint_options[target][0].lower()
            action_hint = "Tomando birra…" if action == "tomando birra" else "E " + (action or "interactuar")
            controls = ("WASD caminar | Shift correr | Espacio saltar | Ctrl agacharse\n"
                        "Clic izq. empujar | F fumar | G carga | " + action_hint)
        notice = ("\n" + s["notice"]) if s["notice_time"] > 0 else ""
        unreal.SystemLibrary.print_string(pc, objective+f"   |   VIDA {s['health']}/100"+"\n"+controls+notice, True, False,
                                         unreal.LinearColor(1, .84, .54, 1), .22, "FB_HUD")

    def tick(self, dt):
        world = editor.get_game_world()
        if world != self.world:
            self.world, self.state, self.failed = world, None, False
        if not world or self.failed or MAP.rsplit("/",1)[1] not in world.get_name():
            return
        try:
            pc = game.get_player_controller(world, 0)
            if not pc:
                return
            if self.state is None:
                self.state = self.boot(world, pc, game.get_player_pawn(world, 0))
                if self.state is None:
                    return
                self.collection(world, self.state)
            s = self.state
            pressed = {name for name, key in self.keys.items() if pc.is_input_key_down(key)}
            previous = s["pressed"]
            edge = pressed - previous
            s["pressed"] = pressed
            if s["pedestrian_fall"] is None and s["bathroom"] is None:
                if "E" in edge:
                    self.interact(pc, s)
                elif "F" in edge:
                    self.start_cigarette(s)
                elif "G" in edge:
                    self.handle_cargo(s)
            self.animate_cigarette(s, dt)
            if s["pedestrian_fall"] is not None:
                self.animate_drink(s, min(.10, dt))
                self.animate_pedestrian_fall(s, min(.10, dt))
            elif s["bathroom"] is not None:
                self.animate_bathroom(s, min(.10, dt))
            elif not s["driving"]:
                if ("LeftMouseButton" in edge and s["punch"] is None
                    and not s["held"] and s["drinking"] is None):
                    s["punch"] = dict(elapsed=0.0, reach=0.0)
                self.update_walk_input(s, pressed, previous)
                self.animate_drink(s, min(.10, dt))
                self.animate_punch(s, min(.10, dt))
                self.animate_walk(s, min(.05, dt))
            if s["bathroom"] is None:
                self.animate_eyes(s, min(.10, dt))
            self.update_view(pc, s, pressed, min(.05, dt))
            self.update_peter(s, min(.10, dt))
            self.update_destination(s)
            self.update_checkpoint(s, min(.10, dt))
            self.update_mud(s, min(.10, dt))
            self.animate_stream_and_mud(s, min(.10, dt))
            self.update_station(s, min(.10, dt))
            self.update_traffic(s, min(.10, dt))
            self.update_railway(s, dt)
            self.update_ramp(s)
            self.update_rope(s)
            self.update_damage(s, dt)
            self.update_liquid_effects(s, min(.10, dt))
            self.animate_smoke(s, min(.10, dt))
            self.animate_wheels(s, min(.10, dt))
            for mesh in s["original_meshes"]:
                mesh.set_hidden_in_game(True, False)
            self.hud(pc, s, min(.10, dt))
        except Exception:
            self.failed = True
            unreal.log_error("FleteBosque PIE:\n" + traceback.format_exc())


def main():
    if editor.get_game_world():
        raise RuntimeError("Detene Play antes de ejecutar el script.")
    if not all(MESH.values()):
        raise RuntimeError("Faltan las mallas BasicShapes de Unreal.")
    assets.make_directory(ROOT)
    import_turro_meshes()
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    if registry.get_assets_by_package_name(MAP):
        if editor.get_editor_world().get_name() != MAP.rsplit("/", 1)[1]:
            if not levels.load_level(MAP):
                raise RuntimeError("No se pudo abrir el mapa del flete.")
        if not game.get_all_actors_with_tag(editor.get_editor_world(), READY):
            old = actors.get_all_level_actors()
            generated = [a for a in old if str(a.get_folder_path()).startswith("FleteBosque/")]
            mode = select_vehicle_mode(editor.get_editor_world())
            for actor in generated:
                actors.destroy_actor(actor)
            build(mode)
    else:
        mode = select_vehicle_mode(editor.get_editor_world())
        if not levels.new_level(MAP):
            raise RuntimeError("No se pudo crear el nivel " + MAP)
        build(mode)
    upgrade_details()
    upgrade_truck()
    upgrade_houses_and_eyes()
    upgrade_bottles()
    upgrade_hands()
    upgrade_crew()
    upgrade_effects()
    upgrade_workshop()
    upgrade_mud()
    upgrade_route()
    upgrade_landscape()
    upgrade_highway()
    upgrade_railway()
    upgrade_tunnel()
    upgrade_tunnel_warning()
    upgrade_district()
    upgrade_diner()
    upgrade_bypass()
    upgrade_station()
    upgrade_bathroom_effects()
    upgrade_cigarette()
    paint_options = [(label, (material(base), material(shade)))
                     for label, base, shade in TRUCK_COLORS]
    handler = getattr(builtins, "_flete_bosque_tick", None)
    if handler is not None:
        unreal.unregister_slate_post_tick_callback(handler)
    session = Playtest(paint_options)
    builtins._flete_bosque_tick = unreal.register_slate_post_tick_callback(session.tick)
    spawn_point = next((a for a in actors.get_all_level_actors() if a.actor_has_tag("FB_Arranque")), None)
    if spawn_point:
        actors.set_selected_level_actors([spawn_point])
    unreal.log("FLETE BOSQUE LISTO - V58: tren de pasajeros con humo y paso cada 30 segundos. Usá Play en el viewport.")


main()

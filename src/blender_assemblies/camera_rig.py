"""
src/blender_assemblies/camera_rig.py
====================================
Dynamic Multi-Angle Camera Choreography for 9:16 Vertical Engineering Reels:
  - CAD Mechanical Mode (setup_5_shot_camera):
      Shot 1: Hero 3/4 exterior establishing shot (closed housing)
      Shot 2: Reveal dolly-in as front cover slides forward
      Shot 3: Mechanism macro low-angle close-up
      Shot 4: Elevated top-3/4 angle
      Shot 5: Wide 3/4 hero outro
  - Procedural Data Stage Mode (setup_data_stage_camera):
      Apple-style cinematic dolly/pan across 3D glass floor
      Depth of Field enabled (f-stop 1.8) focusing on traveling data packets
      Follows data flow across nodes and pulls back for hero overview
"""

from typing import Dict, Any, List, Optional, Tuple
import bpy
from .cad_helpers import set_bezier_interpolation


def setup_5_shot_camera(
    scene: bpy.types.Scene,
    total_frames: int,
    beats: List[Dict[str, Any]],
    mode: str = "DEFAULT",
) -> bpy.types.Object:
    """
    Set up the 9:16 vertical camera rig.
    Dispatches to setup_data_stage_camera if mode == 'DATA_STAGE'.
    """
    if mode == "DATA_STAGE":
        return setup_data_stage_camera(scene, total_frames, beats)

    # Create or retrieve camera
    cam_data = bpy.data.cameras.new("MainCamera")
    cam_data.lens = 32.0
    cam_data.sensor_fit = "HORIZONTAL"  # Full horizontal field of view for 9:16 portrait
    cam_obj = bpy.data.objects.new("MainCamera", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # Create target empty centered in the visual sweet spot (z=0.15)
    target_empty = bpy.data.objects.new("CamTarget", None)
    target_empty.empty_display_type = "PLAIN_AXES"
    scene.collection.objects.link(target_empty)
    target_empty.location = (0.0, 0.0, 0.15)

    # Track-To constraint
    track_constraint = cam_obj.constraints.new(type="TRACK_TO")
    track_constraint.target = target_empty
    track_constraint.track_axis = "TRACK_NEGATIVE_Z"
    track_constraint.up_axis = "UP_Y"

    # Frame landmarks
    f_shot1_end = max(10, int(total_frames * 0.15))
    f_shot2_end = max(f_shot1_end + 10, int(total_frames * 0.30))
    f_shot3_end = max(f_shot2_end + 15, int(total_frames * 0.55))
    f_shot4_end = max(f_shot3_end + 15, int(total_frames * 0.80))
    f_shot5_end = total_frames

    # If sentence timings provided, align closely with beats
    if len(beats) >= 4:
        f_shot1_end = beats[0]["end_frame"]
        f_shot2_end = beats[1]["end_frame"]
        f_shot3_end = beats[len(beats) // 2]["end_frame"]
        f_shot4_end = beats[-2]["end_frame"]

    # ── SHOT 1: HERO 3/4 EXTERIOR (0% - 15%) ──
    # Slightly elevated CamTarget z (+0.28) places the 3D assembly in the lower-middle 9:16 band,
    # keeping the top subtitle zone (y = 0..420px) completely clear.
    cam_obj.location = (1.15, -4.55, 1.05)
    target_empty.location = (0.0, 0.0, 0.28)
    cam_data.lens = 40.0
    cam_obj.keyframe_insert(data_path="location", frame=1)
    target_empty.keyframe_insert(data_path="location", frame=1)
    cam_data.keyframe_insert(data_path="lens", frame=1)

    cam_obj.location = (0.95, -4.25, 0.92)
    cam_obj.keyframe_insert(data_path="location", frame=f_shot1_end)
    target_empty.location = (0.0, 0.0, 0.28)
    target_empty.keyframe_insert(data_path="location", frame=f_shot1_end)

    # ── SHOT 2: REVEAL ORBITAL PUSH-IN (15% - 30%) ──
    cam_obj.location = (0.55, -3.75, 0.72)
    target_empty.location = (0.0, 0.0, 0.26)
    cam_data.lens = 43.0
    cam_obj.keyframe_insert(data_path="location", frame=f_shot2_end)
    target_empty.keyframe_insert(data_path="location", frame=f_shot2_end)
    cam_data.keyframe_insert(data_path="lens", frame=f_shot2_end)

    # ── SHOT 3: MECHANISM MACRO CLOSE-UP (30% - 55%) ──
    cam_obj.location = (-0.65, -3.55, 0.55)
    target_empty.location = (-0.05, 0.0, 0.24)
    cam_data.lens = 45.0
    cam_obj.keyframe_insert(data_path="location", frame=f_shot3_end)
    target_empty.keyframe_insert(data_path="location", frame=f_shot3_end)
    cam_data.keyframe_insert(data_path="lens", frame=f_shot3_end)

    # ── SHOT 4: ELEVATED TOP-3/4 ORBIT (55% - 80%) ──
    cam_obj.location = (0.85, -3.75, 1.38)
    target_empty.location = (0.0, 0.05, 0.28)
    cam_data.lens = 42.0
    cam_obj.keyframe_insert(data_path="location", frame=f_shot4_end)
    target_empty.keyframe_insert(data_path="location", frame=f_shot4_end)
    cam_data.keyframe_insert(data_path="lens", frame=f_shot4_end)

    # ── SHOT 5: WIDE 3/4 HERO OUTRO (80% - 100%) ──
    cam_obj.location = (0.95, -4.15, 0.95)
    target_empty.location = (0.0, 0.0, 0.28)
    cam_data.lens = 40.0
    cam_obj.keyframe_insert(data_path="location", frame=f_shot5_end)
    target_empty.keyframe_insert(data_path="location", frame=f_shot5_end)
    cam_data.keyframe_insert(data_path="lens", frame=f_shot5_end)

    set_bezier_interpolation(cam_obj)
    set_bezier_interpolation(target_empty)
    set_bezier_interpolation(cam_data)

    return cam_obj


def setup_data_stage_camera(
    scene: bpy.types.Scene,
    total_frames: int,
    beats: List[Dict[str, Any]],
    node_coords: Optional[List[Tuple[float, float, float]]] = None,
) -> bpy.types.Object:
    """
    Apple-Style Cinematic Dolly/Pan Camera Choreography for 3D Data-Flow Stage:
      - Starts low and close to Node 0 with Depth of Field (f-stop 1.8) blurring the background.
      - Dollies and pans along the glossy 3D glass floor, tracking the glowing data packet pulses as they travel between nodes.
      - Pulls back to an elevated 3/4 hero overview for the concluding beat.
    """
    if not node_coords:
        node_coords = [
            (-1.10, -2.00, 0.0),  # Node 0 (Front Left)
            ( 1.05, -0.70, 0.0),  # Node 1 (Mid Right)
            (-1.00,  0.80, 0.0),  # Node 2 (Upper Left)
            ( 1.10,  2.20, 0.0),  # Node 3 (Far Right)
        ]

    # Camera Creation
    cam_data = bpy.data.cameras.new("DataStageCamera")
    cam_data.lens = 32.0
    cam_data.sensor_fit = "HORIZONTAL"

    # Depth of Field (f-stop 1.8 for creamy background bokeh)
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 1.8

    cam_obj = bpy.data.objects.new("DataStageCamera", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # Focus Target Empty (Tracks active node / data packet)
    target_empty = bpy.data.objects.new("DataCamTarget", None)
    target_empty.empty_display_type = "PLAIN_AXES"
    scene.collection.objects.link(target_empty)
    cam_data.dof.focus_object = target_empty

    # Track-To constraint
    track_constraint = cam_obj.constraints.new(type="TRACK_TO")
    track_constraint.target = target_empty
    track_constraint.track_axis = "TRACK_NEGATIVE_Z"
    track_constraint.up_axis = "UP_Y"

    # Choreograph camera movement across beats
    # Frame 1: Low-angle macro close-up on Node 0
    n0 = node_coords[0]
    target_empty.location = (n0[0], n0[1], 0.28)
    cam_obj.location = (n0[0] + 0.40, n0[1] - 1.45, 0.38)
    cam_data.lens = 34.0
    cam_data.dof.aperture_fstop = 1.8

    target_empty.keyframe_insert("location", frame=1)
    cam_obj.keyframe_insert("location", frame=1)
    cam_data.keyframe_insert("lens", frame=1)
    cam_data.dof.keyframe_insert("aperture_fstop", frame=1)

    num_nodes = len(node_coords)
    num_beats = len(beats)

    if num_beats > 0:
        for b_idx, beat in enumerate(beats):
            st_frame = beat.get("start_frame", 1)
            end_frame = beat.get("end_frame", total_frames)

            # Active destination node index
            dest_idx = min(num_nodes - 1, (b_idx + 1))
            dest_node = node_coords[dest_idx]

            # Camera follows packet flow
            cam_x_offset = -0.45 if dest_node[0] > 0 else 0.45
            cam_y_offset = -1.40
            cam_z = 0.42 + 0.05 * (b_idx % 2)

            target_empty.location = (dest_node[0], dest_node[1], 0.28)
            cam_obj.location = (dest_node[0] + cam_x_offset, dest_node[1] + cam_y_offset, cam_z)
            cam_data.lens = 32.0

            target_empty.keyframe_insert("location", frame=end_frame)
            cam_obj.keyframe_insert("location", frame=end_frame)
            cam_data.keyframe_insert("lens", frame=end_frame)

    # Outro Shot: Smooth pull-back to elevated 3/4 hero overview
    f_pullback_start = max(1, int(total_frames * 0.82))
    target_empty.keyframe_insert("location", frame=f_pullback_start)
    cam_obj.keyframe_insert("location", frame=f_pullback_start)

    # Final frame: Wide hero establishing pull-back
    target_empty.location = (0.0, 0.15, 0.20)
    cam_obj.location = (0.0, -4.20, 2.10)
    cam_data.lens = 30.0
    cam_data.dof.aperture_fstop = 2.8

    target_empty.keyframe_insert("location", frame=total_frames)
    cam_obj.keyframe_insert("location", frame=total_frames)
    cam_data.keyframe_insert("lens", frame=total_frames)
    cam_data.dof.keyframe_insert("aperture_fstop", frame=total_frames)

    set_bezier_interpolation(cam_obj)
    set_bezier_interpolation(target_empty)
    set_bezier_interpolation(cam_data)

    return cam_obj

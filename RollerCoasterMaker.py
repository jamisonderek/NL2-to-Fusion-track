import adsk.core, adsk.fusion, traceback
import io
import math
import os
import re
from typing import NamedTuple

def mm(value):
    return value / 10.0

# ====== USER SETTINGS ======
SPLINE_SIZE = 50
COMPONENT_NAME = 'MyTrack'
SCALE = 1.0/3.0 
LEFT_RAIL = mm(15.24)
RIGHT_RAIL = mm(15.24)
GUIDE = mm(20)

# We have lots of (X,Y,Z) coordinates, which we will call XYZ.
class XYZ(NamedTuple):
    x: float
    y: float
    z: float

# Each entry of CSV file from https://nl2csv.traincarts.net/ or NL2 Pro export.
class CsvEntry(NamedTuple):
    num: int  # This is just a line number (which is ignored)
    pos: XYZ  # This is our position
    front: XYZ # Add this vector to go forward or subtract it to go backward.
    left: XYZ # Add this vector to go left or substract it to go right.
    up: XYZ # Add this vector to go up or subtract it to go down.

# Return all of the data from CSV file. Reorienting XYZ data for fusion.
def load_csv(ui, filepath):
    csv_data = []

    with io.open(filepath, 'r', encoding='utf-8-sig') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = [p.strip() for p in re.split(r'[\t ]+', line) if p] # TAB delimited file

            if len(parts) >= 13:
                try:
                    if (not(parts[0].isdigit())): # first column is a number
                        continue

                    num = int(parts[0])
                    # NOTE: We swap Y and Z and invert the resulting Y (so we are in fusion coordinate system).
                    pos = XYZ(float(parts[1]), -float(parts[3]), float(parts[2]))
                    front = XYZ(float(parts[4]), -float(parts[6]), float(parts[5]))
                    left = XYZ(float(parts[7]), -float(parts[9]), float(parts[8]))
                    up = XYZ(float(parts[10]), -float(parts[12]), float(parts[11]))
                    csv_data.append(CsvEntry(num, pos, front, left, up))
                    # ui.messageBox(f'data:{csv_data[len(csv_data)-1]}', 'Info')
                except:
                    continue
    return csv_data

# returns list of ranges (indexes) for each spline
def calc_spline_indexes(ui, data, spline_size):
    spline_length = len(data)
    spline_count = math.ceil(spline_length / spline_size)
    spline_size = math.ceil(spline_length / spline_count)
    splines = []
    index = 0
    for i in range(0,spline_count):
        start_index = 0 if (index <= 0) else index-2
        end_index = spline_length-1 if (index+spline_size >= spline_length) else index+spline_size-1
        splines.append(range(start_index, end_index))
        index = index + spline_size
    return splines

def guide_pos(csv_data, index):
    x = csv_data[index].pos.x * SCALE
    y = csv_data[index].pos.y * SCALE
    z = csv_data[index].pos.z * SCALE
    return adsk.core.Point3D.create(x,y,z)

def create_guide_splines(ui, component, csv_data, spline_indexes, index):
    if index >= len(spline_indexes):
        return None
    sketch = component.sketches.add(component.xYConstructionPlane)
    sketch.name = f'GuidePath{index}'
    coll = adsk.core.ObjectCollection.create()
    for pt_index in spline_indexes[index]:
        coll.add(guide_pos(csv_data, pt_index))
    sketch.sketchCurves.sketchFittedSplines.add(coll)
    return sketch

def left_spline_pos(csv_data, index):
    x = (csv_data[index].pos.x * SCALE) + (csv_data[index].left.x * LEFT_RAIL)
    y = (csv_data[index].pos.y * SCALE) + (csv_data[index].left.y * LEFT_RAIL)
    z = (csv_data[index].pos.z * SCALE) + (csv_data[index].left.z * LEFT_RAIL)
    return adsk.core.Point3D.create(x,y,z)

def create_left_splines(ui, component, csv_data, spline_indexes, index):
    if index >= len(spline_indexes):
        return None
    sketch = component.sketches.add(component.xYConstructionPlane)
    sketch.name = f'LeftRail{index}'
    coll = adsk.core.ObjectCollection.create()
    for pt_index in spline_indexes[index]:
        coll.add(left_spline_pos(csv_data, pt_index))
    sketch.sketchCurves.sketchFittedSplines.add(coll)
    return sketch

def right_spline_pos(csv_data, index):
    x = (csv_data[index].pos.x * SCALE) + (csv_data[index].left.x * -RIGHT_RAIL)
    y = (csv_data[index].pos.y * SCALE) + (csv_data[index].left.y * -RIGHT_RAIL)
    z = (csv_data[index].pos.z * SCALE) + (csv_data[index].left.z * -RIGHT_RAIL)
    return adsk.core.Point3D.create(x,y,z)

def create_right_splines(ui, component, csv_data, spline_indexes, index):
    if index >= len(spline_indexes):
        return None
    sketch = component.sketches.add(component.xYConstructionPlane)
    sketch.name = f'RightRail{index}'
    coll = adsk.core.ObjectCollection.create()
    for pt_index in spline_indexes[index]:
        coll.add(right_spline_pos(csv_data, pt_index))
    sketch.sketchCurves.sketchFittedSplines.add(coll)
    return sketch

def bottom_spline_pos(csv_data, index):
    x = (csv_data[index].pos.x * SCALE) + (csv_data[index].up.x * -GUIDE)
    y = (csv_data[index].pos.y * SCALE) + (csv_data[index].up.y * -GUIDE)
    z = (csv_data[index].pos.z * SCALE) + (csv_data[index].up.z * -GUIDE)
    return adsk.core.Point3D.create(x,y,z)

def create_bottom_splines(ui, component, csv_data, spline_indexes, index):
    if index >= len(spline_indexes):
        return None
    sketch = component.sketches.add(component.xYConstructionPlane)
    sketch.name = f'Bottom{index}'
    coll = adsk.core.ObjectCollection.create()
    for pt_index in spline_indexes[index]:
        coll.add(bottom_spline_pos(csv_data, pt_index))
    sketch.sketchCurves.sketchFittedSplines.add(coll)
    return sketch

def create_planes(ui, component, num):
    g_pt = component.sketches.itemByName(f'GuidePath{num}').sketchCurves.sketchFittedSplines.item(0).fitPoints.item(0)
    l_pt = component.sketches.itemByName(f'LeftRail{num}').sketchCurves.sketchFittedSplines.item(0).fitPoints.item(0)
    b_pt = component.sketches.itemByName(f'Bottom{num}').sketchCurves.sketchFittedSplines.item(0).fitPoints.item(0)
    planeInput = component.constructionPlanes.createInput()
    planeInput.setByThreePoints(g_pt, l_pt, b_pt)
    plane = component.constructionPlanes.add(planeInput)
    plane.name = f'TrackSection{num}'

def get_spline_points(component, name):
    x = component.sketches.itemByName(name).sketchCurves.sketchFittedSplines.item(0).fitPoints
    x_pts = []
    for i in range(x.count):
        x_pts.append(x.item(i))
    return x_pts

def create_profile_sketch(ui, component, track_num):
    # If anything is not found, we should get errors about NoneType.
    plane = component.constructionPlanes.itemByName(f'TrackSection{track_num}')

    guide_pts = get_spline_points(component, f'GuidePath{track_num}')
    left_pts = get_spline_points(component, f'LeftRail{track_num}')
    right_pts = get_spline_points(component, f'RightRail{track_num}')
    bottom_pts = get_spline_points(component, f'Bottom{track_num}')
    
    #ui.messageBox(f'plane:{plane}\nguide_pts_cnt:{len(guide_pts)}', 'info')
    
    # Create a sketch on the plane
    sketch = component.sketches.add(plane)
    sketch.name = plane.name + '_Profile'

    # Helpful references
    lines = sketch.sketchCurves.sketchLines
    circles = sketch.sketchCurves.sketchCircles
    constraints = sketch.geometricConstraints
    dims = sketch.sketchDimensions
    
    # Project our reference points onto the plane
    guide_proj = sketch.project2([guide_pts[0]], True)[0]
    left_proj   = sketch.project2([left_pts[0]], True)[0]
    right_proj   = sketch.project2([right_pts[0]], True)[0]
    bottom_proj = sketch.project2([bottom_pts[0]], True)[0]
    guide_geo = guide_proj.geometry
    left_geo = left_proj.geometry
    right_geo = right_proj.geometry
    bottom_geo = bottom_proj.geometry
    
    # create construction line between left and guide.
    to_left = lines.addByTwoPoints(guide_geo, left_geo)
    to_left.isConstruction = True
    constraints.addCoincident(to_left.startSketchPoint, guide_proj)
    constraints.addCoincident(to_left.endSketchPoint, left_proj)

    # create construction line between right and guide.
    to_right = lines.addByTwoPoints(guide_geo, right_geo)
    to_right.isConstruction = True
    constraints.addCoincident(to_right.startSketchPoint, guide_proj)
    constraints.addCoincident(to_right.endSketchPoint, right_proj)

    # create construction line between guide and bottom
    drop_line = lines.addByTwoPoints(guide_geo, bottom_geo)
    drop_line.isConstruction = True
    constraints.addCoincident(drop_line.startSketchPoint, guide_proj)
    constraints.addCoincident(drop_line.endSketchPoint, bottom_proj)

    # create point on mid of construction line
    #mid_pt = sketch.sketchPoints.add(adsk.core.Point3D.create(bottom_geo.x, bottom_geo.y, (guide_geo.z + bottom_geo.z + 1)/2)) # Nearby
    #constraints.addMidPoint(mid_pt, drop_line)
    
    drop_dist_mm = 15
    drop_pt = sketch.sketchPoints.add(adsk.core.Point3D.create(bottom_geo.x, (guide_geo.y + bottom_geo.y)/2, bottom_geo.z)) # About mid-point
    constraints.addCoincident(drop_pt, drop_line)
    text_pt = guide_geo.copy()
    text_pt.translateBy(adsk.core.Vector3D.create(2.5,-drop_dist_mm/20,0))
    dim = dims.addDistanceDimension(guide_proj, drop_pt, adsk.fusion.DimensionOrientations.AlignedDimensionOrientation, text_pt)
    dim.parameter.expression = f'{drop_dist_mm} mm'
            
    # create a 3mm diameter circle
    bottom_rail_circle = circles.addByCenterRadius(drop_pt.geometry, mm(3.0 / 2))
    constraints.addCoincident(bottom_rail_circle.centerSketchPoint, drop_pt)
    text_pt = bottom_rail_circle.centerSketchPoint.geometry.copy()
    #ui.messageBox(f'text_pt:{text_pt}', 'Info')
    text_pt.translateBy(adsk.core.Vector3D.create(bottom_rail_circle.radius + 0.2, 0.2, 0))
    dim = dims.addDiameterDimension(bottom_rail_circle, text_pt)
    dim.parameter.expression = '3 mm'
    
    # angled left line (21.80 deg = triangle with ratio 0.38x0.95)
    angled_left_line = lines.addByTwoPoints(left_geo, drop_pt.geometry)
    angled_left_line.isConstruction = True
    constraints.addCoincident(angled_left_line.startSketchPoint, to_left)
    constraints.addCoincident(angled_left_line.endSketchPoint, drop_pt)
    text_pt2 = adsk.core.Point3D.create(drop_pt.geometry.x,drop_pt.geometry.y,drop_pt.geometry.z)
    text_pt2.translateBy(adsk.core.Vector3D.create(-1.4, 0.5, 0))
    angle_left_dim = dims.addAngularDimension(angled_left_line, drop_line, text_pt2)
    angle_left_dim.parameter.expression = '-21.80 deg'

    # angled right line
    angled_right_line = lines.addByTwoPoints(right_geo, bottom_geo)
    angled_right_line.isConstruction = True
    constraints.addCoincident(angled_right_line.startSketchPoint, to_right)
    constraints.addCoincident(angled_right_line.endSketchPoint, drop_pt)
    text_pt3 = adsk.core.Point3D.create(drop_pt.geometry.x,drop_pt.geometry.y,drop_pt.geometry.z)
    text_pt3.translateBy(adsk.core.Vector3D.create(1.4, 0.7, 0))
    angle_right_dim = dims.addAngularDimension(drop_line, angled_right_line, text_pt3)
    angle_right_dim.parameter.expression = '-21.80 deg'

    return sketch

 
def run(context):
    ui = None
    try:
        # Make sure our script is running in the DESIGN workspace in Fusion.
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        if not design:
            ui.messageBox('The DESIGN workspace must be active.', 'Roller Coaster Track Builder')
            return
        
        # Prompt the user to select a CSV file with No,PosXYZ,FrontXYZ,LeftXYZ & UpXYZ data.
        dlg = ui.createFileDialog()
        dlg.title = 'Select any CSV from the track folder'
        dlg.filter = 'Comma Separated Values (*.csv);;All Files (*.*)'
        dlg.initialFilename = 'test1.csv'
        if dlg.showOpen() != adsk.core.DialogResults.DialogOK:
            return

        # Create a progress dialog
        progress = ui.createProgressDialog()
        progress.isCancelButtonShown = True
        progress.hide()

        # Load in the data from the CSV file.
        csv_data = load_csv(ui, dlg.filename)
        if (len(csv_data)<=0):
            ui.messageBox('Fail:\nSuccessfully parsed lines:{}'.format(len(csv_data)))
            return
        #ui.messageBox('Success:\nSuccessfully parsed lines:{}'.format(len(csv_data)))
        
        # Create root component
        root = design.rootComponent
        transform = adsk.core.Matrix3D.create()
        occ = root.occurrences.addNewComponent(transform)
        trackComp = occ.component
        trackComp.name = COMPONENT_NAME
        
        # Calculate the indexes for the splines
        spline_indexes = calc_spline_indexes(ui, csv_data, SPLINE_SIZE)

        # For quicker debugging we only process a section of track
        spline_indexes = spline_indexes[5:7] #15]

        # Create guide spline
        progress.show('Guide Spline', 'Creating guide spline', 0, len(spline_indexes))
        for x in range(0, len(spline_indexes)):
            progress.progressValue = x + 1
            progress.message = f'Segment {x}'
            create_guide_splines(ui, trackComp, csv_data, spline_indexes, x)
            app.activeViewport.fit()

        # Create left spline
        progress.show('Left Spline', 'Creating left spline', 0, len(spline_indexes))
        for x in range(0, len(spline_indexes)):
            progress.progressValue = x + 1
            progress.message = f'Segment {x}'
            create_left_splines(ui, trackComp, csv_data, spline_indexes, x)
            app.activeViewport.fit()

        # Create right spline
        progress.show('Right Spline', 'Creating right spline', 0, len(spline_indexes))
        for x in range(0, len(spline_indexes)):
            progress.progressValue = x + 1
            progress.message = f'Segment {x}'
            create_right_splines(ui, trackComp, csv_data, spline_indexes, x)
            app.activeViewport.fit()

        # Create bottom spline
        progress.show('Bottom Spline', 'Creating bottom spline', 0, len(spline_indexes))
        for x in range(0, len(spline_indexes)):
            progress.progressValue = x + 1
            progress.message = f'Segment {x}'
            create_bottom_splines(ui, trackComp, csv_data, spline_indexes, x)
            app.activeViewport.fit()

        # Create a construction plane (intersecting Left, Guide, Bottom) at beginning of each spline.
        # We can later do a Sweep [center as path+guide rail] on this plane.
        for x in range(0, len(spline_indexes)):
            create_planes(ui, trackComp, x)

        # Draw profile on first section
        create_profile_sketch(ui, trackComp, 0)
        
        
#                adsk.doEvents()
#                if progress.wasCancelled:
#                    break

    except:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))
    
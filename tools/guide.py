"""Create the printable guide and API reference from the same build as the website."""
from html import escape
from io import BytesIO
from PIL import Image
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor as color
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph
from reference import content

W,H = A4
L = 43
B = W-2*L
navy, blue, grey, pale, line = '#10213e','#2457e6','#43536d','#eef3ff','#d7e0f1'


def generate(root, target, info, records):
    vendor = root/'doxygen/vendor'
    for font, file in [('Text','Inter_400Regular'), ('Bold','Inter_700Bold'), ('Title','SpaceGrotesk_700Bold')]:
        pdfmetrics.registerFont(TTFont(font, str(vendor/(file+'.ttf'))))
    c = Canvas(str(target), pagesize=A4, pageCompression=1)
    c.setTitle('OverLap | Two-projector image blending')
    c.setAuthor('PBL4 Group G2-1')
    c.setSubject('Operation, verification and Python API reference')
    def label(x,y,s,size=10,font='Text',ink=navy,right=False):
        c.setFillColor(color(ink))
        c.setFont(font,size)
        (c.drawRightString if right else c.drawString)(x,H-y,s)
    def rect(x,y,w,h,ink,r=0):
        c.setFillColor(color(ink))
        c.roundRect(x,H-y-h,w,h,r,stroke=0,fill=1)
    def text(x,y,s,width=B,size=10.4,ink=grey,font='Text',draw=True):
        style = ParagraphStyle('p',fontName=font,fontSize=size,leading=size*1.38,textColor=color(ink))
        p=Paragraph(escape(s),style)
        _,h=p.wrap(width,H)
        if draw: p.drawOn(c,x,H-y-h)
        return h
    def rule(y):
        rect(L,y,B,0.65,line)
    def mark():
        for coords,fill in [([(14,10),(4,56),(44,56)],blue), ([(50,10),(20,56),(60,56)],'#7d9cf2'),
                            ([(32,37.6),(20,56),(44,56)],'#0b2a7a')]:
            p=c.beginPath()
            for i,(x,y) in enumerate(coords):
                (p.lineTo if i else p.moveTo)(L+x*.37,H-23-y*.37)
            p.close()
            c.setFillColor(color(fill))
            c.drawPath(p,stroke=0,fill=1)
        for x in (14,50):
            c.setFillColor(color(navy))
            c.circle(L+x*.37,H-26.7,1.6,fill=1,stroke=0)
    def begin(title, section, heading=None):
        if c.getPageNumber()>1 or getattr(c,'_ol_started',False):
            c.showPage()
        c._ol_started=True
        key='page'+str(c.getPageNumber())
        c.bookmarkPage(key)
        c.addOutlineEntry(title,key,0)
        mark()
        label(L+30,40,'Over',16,'Title')
        label(L+30+pdfmetrics.stringWidth('Over','Title',16),40,'Lap',16,'Title',blue)
        label(W-L,38,section,9,'Bold',blue,True)
        rule(57)
        rule(795)
        label(L,814,'PBL4   /   G2-1       •       Documentation edition '+info['edition'],8.5,'Text',grey)
        label(W-L,814,f'{c.getPageNumber():02}',10,'Bold',blue,True)
        label(L,97,heading or title,26,'Title')
    def sub(y,s):
        label(L,y,s,15,'Title')
    def code(y,lines):
        rect(L,y,B,14*len(lines)+18,pale,5)
        for i,s in enumerate(lines):
            label(L+11,y+18+i*14,s,9.5,'Courier','#153a87')
    def rows(y,pairs,col=145):
        for key,value in pairs:
            rule(y)
            a=text(L,y+7,key,col-9,9.6,navy,'Bold')
            b=text(L+col,y+7,value,B-col,9.6)
            y+=max(a,b)+15
        rule(y)
        return y
    def picture(s,x,y,w,h):
        path=root/'doxygen/sample'/s
        # Store photographs as JPEG streams in the PDF. Keep rulers lossless.
        if 'pattern' in s:
            image=str(path)
        else:
            stream=BytesIO()
            with Image.open(path) as im:
                im.save(stream,format='JPEG',quality=93,subsampling=0,optimize=True)
            stream.seek(0)
            image=ImageReader(stream)
        c.drawImage(image,x,H-y-h,w,h)
    begin('Two-projector image blending','OPERATING GUIDE    /    PYTHON REFERENCE')
    text(L,111,'Two projectors cover the same 587 columns of a panorama. Without correction, that strip receives light twice. OverLap uses complementary masks to balance the two contributions.')
    for y,src,num,desc in [(158,'preview_1_no_blending','01    Before blending','Both frames contribute full brightness.'),
                           (416,'preview_2_blended','02    After blending','The overlap shares the light between the two frames.')]:
        picture('preview/'+src+'.png',L,y,B,B*800/1973)
        label(L,y+224,num,10,'Bold',blue)
        label(W-L,y+224,desc,9,'Text',grey,True)
    sub(686,'Using this guide')
    text(L,698,'Start on page 2 to run the example, then follow the room setup on page 3. Pages 4–5 explain the mask calculations, verification and rebuild process. The Python reference begins on page 6. Use the PDF bookmarks to jump to a class.')
    label(L,773,'Simulated output   /   1973 × 800 px   /   Gamma 1.8',9,'Bold',blue)
    begin('Run the sample project','01    /    QUICK START')
    text(L,111,'Open Terminal in the folder containing main.py. The following commands use macOS. The interactive commands require the desktop version of OpenCV.')
    sub(168,'Install the dependencies')
    code(181,['python3 -m venv .venv','source .venv/bin/activate','python3 -m pip install -r requirements.txt','python3 main.py --help'])
    sub(292,'Prepare a working copy')
    text(L,302,'Each command rebuilds the projector entries in the selected configuration. Copy it once to keep your original settings intact. The --out option controls generated images only.')
    code(345,['mkdir -p demo','cp config.json demo/room.json','python3 main.py --config demo/room.json --out demo prepare','open demo/preview'])
    sub(460,'Choose the overlap source')
    y=rows(473,[('--geometry','Trace rays from the measured room dimensions. This overrides both pixel settings.'),
                ('--overlap-px N','Override the saved overlap for one run. Choose an integer from 1 to 1279 for a 1280-pixel frame.'),
                ('Saved overlap','With neither override, prepare uses a nonzero overlap_px from the file. Zero or a missing value selects geometry mode.')],122)
    sub(y+33,'Check the output')
    text(L,y+44,'Use left/ and right/ for individual projector frames. The masks/ directory holds greyscale weights. The two files in preview/ simulate the combined screen. Geometry mode also writes step masks for comparison.')
    code(y+99,['python3 main.py --config demo/room.json --out geometry prepare --geometry'])
    text(L,y+142,'To test the supplied sample in a temporary directory instead, run python3 ../documentation/tools/check_example.py.',size=9.4)
    begin('Align, tune and display','02    /    PROJECTOR SETUP')
    text(L,112,'Use a laptop for each projector. Align the tops of the extended desktops and set the projectors to the same resolution, zoom and picture mode. Disable automatic brightness adjustments.')
    sub(167,'1   Measure the overlap')
    text(L,177,'Run the matching command on each laptop. Replace 1470 with the horizontal screen offset. For a projector to the left of the laptop display, use the negative projector width.')
    code(219,['python3 main.py --config demo/room.json pattern --side left --offset-x 1470',
              'python3 main.py --config demo/room.json pattern --side right --offset-x 1470'])
    w=(B-12)/2
    for i,side in enumerate(['left','right']):
        picture(f'{side}/{side}_0_pattern.png',L+(w+12)*i,277,w,w*800/1280)
    text(L,442,'Read the red scale at the start of the blue image. Set overlap_px on both laptops. The short ticks are 10 pixels apart. A ruler can also be saved with --save demo/ruler.png.',size=9.8)
    sub(500,'2   Tune the mask')
    code(511,['python3 main.py --config demo/room.json tune --side left --offset-x 1470'])
    text(L,555,'Use a / d to change the overlap by one pixel, or A / D for ten. Use g / h to adjust gamma by 0.1 and t to toggle the on-screen values. Press s to save or Esc to cancel. Transfer the saved values to the other laptop and prepare both sides again.')
    sub(633,'3   Show each side')
    code(646,['python3 main.py --config demo/room.json --out demo prepare',
              'python3 main.py --config demo/room.json --out demo show --side left --offset-x 1470'])
    text(L,704,'Select right on the second laptop. Compare with --what original to diagnose alignment. Press any key to close each window. If the seam is bright after alignment, try lowering gamma. For a dark seam, try raising it.')
    begin('How the masks work','03    /    DESIGN')
    text(L,111,'In the supplied configuration, each 1280-pixel frame has 693 columns of exclusive coverage. The shared strip runs from column 693 through 1279, inclusive.')
    x1=L+B*693/1973
    x2=L+B*1280/1973
    rect(x1,158,x2-x1,155,pale)
    rect(L,165,x2-L,22,blue,3)
    rect(x1,193,W-L-x1,22,'#08736b',3)
    label(L+9,180,'Left    /    1280 px',9,'Bold','#ffffff')
    label(W-L-9,208,'Right    /    1280 px',9,'Bold','#ffffff',True)
    label((W-70)/2,234,'587 px overlap',9,'Bold',navy)
    for xs,ink in [([(L,249),(x1,249),(x2,307),(W-L,307)],blue), ([(L,307),(x1,307),(x2,249),(W-L,249)],'#08736b')]:
        c.setLineWidth(2.2)
        c.setStrokeColor(color(ink))
        for (a,b),(d,e) in zip(xs,xs[1:]): c.line(a,H-b,d,H-e)
    for x,val in [(L,'0'),(x1-9,'693'),(x2-11,'1280'),(W-L-34,'1973 px')]:
        label(x,326,val,9,'Text',grey)
    sub(364,'Light weights')
    text(L,376,'For a strip of N columns, index each pixel from i = 0 to N − 1. Sampling at the pixel centre gives two weights that sum to one.')
    code(420,['alpha_left = 1 - (i + 0.5) / N       alpha_right = (i + 0.5) / N'])
    text(L,466,'Geometry mode traces each projector pixel to the screen and maps the result back to both image planes. The smooth mask divides each horizontal edge distance by the sum of the two distances. The model assumes level projectors perpendicular to a flat screen.')
    sub(545,'Gamma correction')
    text(L,557,'Each projector multiplies the colour channels by the light weight raised to the power 1 / gamma. At gamma 1.8, a pixel multiplier of about 0.68 gives half the light.')
    y=rows(604,[('Light share','Pixel multiplier at gamma 1.8'),('75%','0.85'),('50%','0.68'),('25%','0.46')])
    text(L,y+14,'The simulation applies the same display model to both sides. Verify gamma and alignment on the physical screen.',size=9.5)
    begin('Verification and build','04    /    DOCUMENTATION')
    sub(138,'Check the measured-mode example')
    code(150,['python3 ../documentation/tools/check_example.py'])
    text(L,197,'The sample run compared each colour channel in the 587-column overlap with the input resized to 1973 × 800. Errors are absolute differences on a 0–255 scale. The check also exports both rulers and generates the geometry-mode images.')
    rows(260,[('Before blending','Mean error 43.2549, maximum 81.'),('After blending','Mean error 0.0866, maximum 1.')])
    sub(357,'Rebuild the website and reference')
    text(L,368,'Use Python 3.10 or later and Doxygen 1.18.0. Run these commands from the documentation repository with the application and UML repositories beside it.')
    code(411,['python3 -m pip install -r tools/requirements.txt','python3 tools/package.py','open html/index.html'])
    sub(508,'Documentation coverage')
    text(L,519,'The build checks Python declarations against Doxygen output. A matched description confirms coverage. The team still needs to review its meaning.')
    for i,(key,v) in enumerate(info['coverage'].items()):
        x=L+(i%2)*(B/2+7)
        y=574+i//2*34
        rect(x,y-16,B/2-7,29,pale,3)
        label(x+9,y+2,key,9.7,'Text')
        label(x+B/2-17,y+2,f"{v['documented']} / {v['total']}",10,'Bold',blue,True)
    text(L,716,"Source "+info['python_source_sha256'][:12]+"   /   Built "+info['built_utc'][:16].replace("T"," ")+" UTC",size=9.5,ink=blue,font='Bold')
    text(L,742,'The website includes the complete source browser, before and after images, UML diagrams and machine-readable coverage report.',size=9.5)

    # Flow each API record as one block. Long classes can continue on a fresh page.
    def member_rows(obj):
        pieces = [(content(obj.find('briefdescription')), 'Text', grey)]
        for item in obj.findall('.//parameterlist/parameteritem'):
            name = content(item.find('parameternamelist'))
            desc = content(item.find('parameterdescription'))
            pieces.append((name+'   —   '+desc, 'Text', grey))
        for section in obj.findall('.//simplesect'):
            if section.get('kind') in ('return','attention'):
                tag = 'Returns' if section.get('kind')=='return' else 'Note'
                pieces.append((tag+'   —   '+content(section),'Text',navy))
        return pieces
    compact=False
    def put_method(y, obj, draw):
        name=obj.findtext('name')+obj.findtext('argsstring','')
        y+=text(L,y,name,B,10 if compact else 10.7,blue,'Bold',draw)+(2 if compact else 4)
        pieces = member_rows(obj)
        if compact:
            y+=text(L+10,y,'   '.join(s for s,_,_ in pieces),B-10,9.35,grey,'Text',draw)
        else:
            for s,face,ink in pieces:
                y+=text(L+10,y,s,B-10,9.6,ink,face,draw)+1
        if draw: rule(y+6)
        return y+(15 if compact else 18)
    def methods(parent, y, title):
        for obj in parent.findall('./sectiondef/memberdef[@kind="function"]'):
            if put_method(y,obj,False)>790:
                begin(title+'   /   continued','PYTHON API')
                y=124
            y=put_method(y,obj,True)
            if y>792: raise ValueError('Reference entry too long: '+obj.findtext('name'))
        return y
    begin('Module functions','PYTHON API    /    ENTRY POINTS')
    y=120
    for name, obj in sorted(records.items()):
        if obj.get('kind')!='namespace' or obj.find('./sectiondef/memberdef[@kind="function"]') is None: continue
        if y>648:
            begin('Module functions   /   continued','PYTHON API')
            y=120
        label(L,y+12,name,13,'Title')
        y=methods(obj,y+23,'Module functions')+6
    for name,obj in sorted(records.items()):
        if obj.get('kind')!='class': continue
        cls=name.split('.')[-1]
        begin(cls,'PYTHON API    /    CLASS REFERENCE')
        label(L,119,name,10,'Bold',blue)
        y=135+text(L,135,content(obj.find('briefdescription')))+14
        fields=obj.findall('./sectiondef/memberdef[@kind="variable"]')
        if fields:
            label(L,y+11,'Attributes and constants',10,'Bold')
            y+=19
            for field in fields:
                if y>750:
                    begin(cls+'   /   continued','PYTHON API')
                    y=124
                a=text(L,y,field.findtext('name'),115,9,blue,'Bold')
                b=text(L+120,y,content(field.find('briefdescription')),B-120,9)
                y+=max(a,b)+4
            y+=10
        rule(y)
        test=y+14
        compact=False
        for method in obj.findall('./sectiondef/memberdef[@kind="function"]'):
            test=put_method(test,method,False)
        compact=test>787
        end=methods(obj,y+14,cls)
        panels = {
          'ImageOutput':('A prepared frame','left/left_2_blended.png','The right edge fades across the overlap. The other projector supplies the remaining light.'),
          'PatternOutput':('Left calibration ruler','left/left_0_pattern.png','Tick spacing is 10 px. The ruler counts inward from the edge facing the second projector.'),
          'ScreenSimulator':('Simulated screen','preview/preview_2_blended.png','The simulator converts both images to light before adding their contributions.'),
          'ImageSplitter':('Left crop before masking','left/left_1_original.png','The left crop includes the first 1280 columns of the resized panorama.'),
          'TunerOutput':('Right projector with its mask','right/right_2_blended.png','The tuner redraws the mask on the current crop. Run prepare again after saving to recompute the crop.')
        }
        if cls in panels and end<632:
            caption,src,desc=panels[cls]
            ratio=1973/800 if cls=='ScreenSimulator' else 1.6
            w=min((780-end-40)*ratio,280)
            picture(src,L,end+16,w,w/ratio)
            label(L+w+17,end+32,caption,10,'Bold')
            text(L+w+17,end+45,desc,B-w-17,9.5)
        elif cls=='ScreenSimulator' and end<695:
            text(L,end+10,'The geometry preview samples the screen at 800 pixels per metre. In measured mode its width equals twice the projector width minus the overlap.')
    c.save()

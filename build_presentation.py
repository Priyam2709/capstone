import sys
import os
import pptx
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def create_deck(filename="DRISHTI_AI_Project_Presentation.pptx"):
    prs = pptx.Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Color Palette Definitions
    NAVY = RGBColor(15, 23, 42)         # #0f172a
    LIGHT_BG = RGBColor(248, 250, 252)  # #f8fafc
    WHITE = RGBColor(255, 255, 255)
    TEAL = RGBColor(15, 118, 110)       # #0f766e
    BLUE = RGBColor(37, 99, 235)        # #2563eb
    DARK_TEXT = RGBColor(30, 41, 59)    # #1e293b
    MUTED_TEXT = RGBColor(100, 116, 139)# #64748b
    GREEN_ACC = RGBColor(5, 150, 105)   # #059669
    AMBER_ACC = RGBColor(217, 119, 6)   # #d97706
    CARD_BG = RGBColor(255, 255, 255)
    CARD_BORDER = RGBColor(226, 232, 240)
    CARD_BORDER_GREEN = RGBColor(167, 243, 208)
    CARD_BORDER_AMBER = RGBColor(254, 215, 170)

    def add_bg(slide, color):
        shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
        shape.fill.solid()
        shape.fill.fore_color.rgb = color
        shape.line.fill.background()
        return shape

    def add_header(slide, title_text, category_text="DRISHTI-AI | CAPSTONE PROJECT (SIH26038)"):
        # Category / Breadcrumb
        cat_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.35))
        tf_cat = cat_box.text_frame
        tf_cat.word_wrap = True
        tf_cat.margin_left = tf_cat.margin_top = tf_cat.margin_right = tf_cat.margin_bottom = 0
        p_cat = tf_cat.paragraphs[0]
        p_cat.text = category_text.upper()
        p_cat.font.size = Pt(11)
        p_cat.font.bold = True
        p_cat.font.color.rgb = TEAL

        # Title
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.75), Inches(11.7), Inches(0.6))
        tf_title = title_box.text_frame
        tf_title.word_wrap = True
        tf_title.margin_left = tf_title.margin_top = tf_title.margin_right = tf_title.margin_bottom = 0
        p_title = tf_title.paragraphs[0]
        p_title.text = title_text
        p_title.font.size = Pt(24)
        p_title.font.bold = True
        p_title.font.color.rgb = NAVY

        # Subtle divider
        div = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.4), Inches(11.7), Inches(0.02))
        div.fill.solid()
        div.fill.fore_color.rgb = CARD_BORDER
        div.line.fill.background()

    def add_card(slide, left, top, width, height, title, points, status_type="achieved"):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = CARD_BORDER_GREEN if status_type == "achieved" else (CARD_BORDER_AMBER if status_type == "ongoing" else CARD_BORDER)
        card.line.width = Pt(1.5)

        # Status badge / Header block inside card
        header_box = slide.shapes.add_textbox(left + Inches(0.25), top + Inches(0.2), width - Inches(0.5), Inches(0.6))
        tf_h = header_box.text_frame
        tf_h.word_wrap = True
        tf_h.margin_left = tf_h.margin_top = tf_h.margin_right = tf_h.margin_bottom = 0
        p_badge = tf_h.paragraphs[0]
        
        if status_type == "achieved":
            p_badge.text = "[ PHASE 1: WHAT HAS BEEN ACHIEVED ]"
            p_badge.font.color.rgb = GREEN_ACC
        elif status_type == "ongoing":
            p_badge.text = "[ CURRENT STATUS: WORK IN PROGRESS & NEXT STEPS ]"
            p_badge.font.color.rgb = AMBER_ACC
        else:
            p_badge.text = "[ OVERVIEW / ANALYSIS ]"
            p_badge.font.color.rgb = BLUE

        p_badge.font.size = Pt(10)
        p_badge.font.bold = True

        p_t = tf_h.add_paragraph()
        p_t.text = title
        p_t.font.size = Pt(15)
        p_t.font.bold = True
        p_t.font.color.rgb = NAVY
        p_t.space_before = Pt(3)

        # Content text box
        body_box = slide.shapes.add_textbox(left + Inches(0.25), top + Inches(0.85), width - Inches(0.5), height - Inches(1.0))
        tf_b = body_box.text_frame
        tf_b.word_wrap = True
        tf_b.margin_left = tf_b.margin_top = tf_b.margin_right = tf_b.margin_bottom = 0

        for i, pt in enumerate(points):
            p = tf_b.paragraphs[0] if i == 0 else tf_b.add_paragraph()
            p.text = f"-  {pt}"
            p.font.size = Pt(11.5)
            p.font.color.rgb = DARK_TEXT
            p.space_after = Pt(8)
            p.line_spacing = 1.12

    def add_styled_table(slide, left, top, width, height, headers, rows, col_widths=None, highlight_row=None):
        table_shape = slide.shapes.add_table(len(rows) + 1, len(headers), left, top, width, height)
        table = table_shape.table
        if col_widths:
            for idx, w in enumerate(col_widths):
                table.columns[idx].width = w

        # Header row
        for c_idx, h_text in enumerate(headers):
            cell = table.cell(0, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = h_text
            p.font.size = Pt(10.5)
            p.font.bold = True
            p.font.color.rgb = WHITE
            p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER

        # Data rows
        for r_idx, row_data in enumerate(rows):
            is_hl = (highlight_row is not None and r_idx == highlight_row)
            bg_color = RGBColor(236, 253, 245) if is_hl else (WHITE if r_idx % 2 == 0 else RGBColor(241, 245, 249))
            for c_idx, val in enumerate(row_data):
                cell = table.cell(r_idx + 1, c_idx)
                cell.fill.solid()
                cell.fill.fore_color.rgb = bg_color
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                tf = cell.text_frame
                tf.word_wrap = True
                p = tf.paragraphs[0]
                p.text = str(val)
                p.font.size = Pt(10)
                p.font.bold = is_hl or (c_idx == 0)
                p.font.color.rgb = TEAL if is_hl else DARK_TEXT
                p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER
        return table_shape

    # =========================================================================
    # SLIDE 1: TITLE SLIDE (Project Name)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    add_bg(s1, NAVY)

    # Accent decorative bar
    bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.2), Inches(0.12), Inches(4.5))
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()

    tb1 = s1.shapes.add_textbox(Inches(1.2), Inches(1.2), Inches(11.0), Inches(5.0))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    tf1.margin_left = tf1.margin_top = tf1.margin_right = tf1.margin_bottom = 0

    p_badge = tf1.paragraphs[0]
    p_badge.text = "SMART INDIA HACKATHON (PROBLEM ID: SIH26038) | CAPSTONE ENGINEERING PROJECT"
    p_badge.font.size = Pt(12)
    p_badge.font.bold = True
    p_badge.font.color.rgb = TEAL

    p_main = tf1.add_paragraph()
    p_main.text = "DRISHTI-AI"
    p_main.font.size = Pt(46)
    p_main.font.bold = True
    p_main.font.color.rgb = WHITE
    p_main.space_before = Pt(8)

    p_sub = tf1.add_paragraph()
    p_sub.text = "Diabetic Retinopathy Intelligent Screening with Hierarchical Triage & Interpretability"
    p_sub.font.size = Pt(20)
    p_sub.font.color.rgb = RGBColor(148, 163, 184) # #94a3b8
    p_sub.space_before = Pt(4)

    p_desc = tf1.add_paragraph()
    p_desc.text = "An Edge-Deployable Tele-Ophthalmic Decision-Support System for Rural Primary Health Centres"
    p_desc.font.size = Pt(14)
    p_desc.font.italic = True
    p_desc.font.color.rgb = RGBColor(203, 213, 225)
    p_desc.space_before = Pt(8)

    p_team = tf1.add_paragraph()
    p_team.text = "Project Team Members (6 Engineering Domains):\n" \
                 "• Subham Panigrahi (12312794) - Data Science 1 (Dataset & IQA)\n" \
                 "• Konduri Mrunal (12316339) - Data Science 2 (Preprocessing & Queues)\n" \
                 "• Rajbardhan Kumar (12326119) - Machine Learning 1 (MobileNet Backbone)\n" \
                 "• Priyam Saxena (12313674) - Machine Learning 2 (ResNet-150 Backbone)\n" \
                 "• Kadambala Likhith (12314034) - Machine Learning 3 (EfficientNet Backbone)\n" \
                 "• Vaibhav Raj (12325142) - Full Stack (Clinical PACS Workstation & Integration)"
    p_team.font.size = Pt(12)
    p_team.font.color.rgb = RGBColor(226, 232, 240)
    p_team.space_before = Pt(24)
    p_team.line_spacing = 1.25

    # Status Pill
    status_box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(6.4), Inches(4.2), Inches(0.45))
    status_box.fill.solid()
    status_box.fill.fore_color.rgb = RGBColor(30, 41, 59)
    status_box.line.color.rgb = TEAL
    tf_st = status_box.text_frame
    p_st = tf_st.paragraphs[0]
    p_st.text = "Status: Initial Phases Established • Work In Progress"
    p_st.font.size = Pt(11)
    p_st.font.bold = True
    p_st.font.color.rgb = TEAL
    p_st.alignment = PP_ALIGN.CENTER

    # =========================================================================
    # SLIDE 2: ABOUT IT (Executive Overview of DRISHTI-AI)
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    add_bg(s2, LIGHT_BG)
    add_header(s2, "About DRISHTI-AI: System Overview & Architecture")

    add_card(s2, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "What is DRISHTI-AI?",
             [
                 "DRISHTI-AI is an edge-native, AI-driven retinal screening assistant engineered specifically for rural Primary Health Centres (PHCs) and community screening camps.",
                 "Designed to operate on standard non-GPU laptop computers, enabling community health workers (ASHAs) to capture and triage retinal scans locally without continuous high-speed internet.",
                 "Integrates multi-stage intelligence: optical quality verification, vascular contrast enhancement, transfer learning classification, and anatomical landmark localization.",
                 "Combines deep neural networks with Explainable AI (Grad-CAM) to justify clinical triage decisions to visiting medical officers.",
                 "Compliant with Indian healthcare standards through Ayushman Bharat Digital Mission (ABDM) FHIR R4 clinical JSON record generation."
             ], status_type="info")

    add_card(s2, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "End-to-End Multi-Stage Pipeline",
             [
                 "Stage 1 - Optical Quality Gate (IQA): Pre-inference evaluation of blur, illumination, and contrast to prompt immediate recapture of ungradable scans.",
                 "Stage 2 - Retinal Enhancement: CIELAB-space Rayleigh CLAHE and background flattening to reveal subtle capillary lesions without color distortion.",
                 "Stage 3 - Deep Learning Classification: Multi-model comparative study evaluating ResNet-150, MobileNet, and EfficientNet architectures across 5 ICDR clinical stages.",
                 "Stage 4 - Anatomical Landmark Localization: Tracking Optic Disc, Cup-to-Disc Ratio (CDR), and Fovea centralis for Macular Edema risk.",
                 "Stage 5 - Explainable AI (XAI): High-resolution saliency overlays pinpointing microaneurysms and hemorrhages.",
                 "Stage 6 - Workstation & Reporting: Dual-mode PACS console and single-page A4 doctor consultation printouts."
             ], status_type="info")

    # =========================================================================
    # SLIDE 3: WHY WE CHOSE IT (Clinical Motivation & Need)
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    add_bg(s3, LIGHT_BG)
    add_header(s3, "Why We Chose This: The Rural Diabetic Blindness Crisis")

    add_card(s3, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "The Reality of Healthcare Inequality in India",
             [
                 "Diabetes Epidemic: India is home to over 77 million diabetic patients, projected to exceed 100 million by 2030, putting millions at imminent risk of Diabetic Retinopathy.",
                 "Severe Specialist Disparity: Over 80% of ophthalmologists and retinal specialists practice in major urban cities, while 70% of the rural population lacks specialist access.",
                 "Asymptomatic Progression: In early stages (Mild and Moderate NPDR), Diabetic Retinopathy exhibits zero pain and minimal visual symptoms.",
                 "Late-Stage Presentation: Rural patients typically visit tertiary hospitals only after irreversible sight loss or vitreous hemorrhage has occurred.",
                 "Socioeconomic Burden: Preventable blindness severely impacts rural agricultural families and wage earners, compounding poverty."
             ], status_type="ongoing")

    add_card(s3, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Gaps in Conventional Screening Workflows",
             [
                 "High Equipment Cost: Standard hospital-grade table-top fundus cameras cost 15 to 30 Lakh INR, making deployment in sub-centres economically unviable.",
                 "Pupil Dilation Requirement: Pharmacological mydriasis creates temporary blurred vision for 4-6 hours, discouraging daily rural wage earners from participating in screening.",
                 "Doctor Fatigue & Camp Backlogs: Manual grading of hundreds of fundus images in community camps leads to diagnostic fatigue and high inter-observer variability.",
                 "Lack of Explainability: Existing automated systems act as opaque 'black boxes', failing to build clinical trust among rural medical officers.",
                 "Why DRISHTI-AI: An assistive edge triage gatekeeper that screens patients in under a minute, prioritizing sight-threatening cases for immediate specialist review."
             ], status_type="achieved")

    # =========================================================================
    # SLIDE 4: OBJECTIVES TO BE ACHIEVED
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    add_bg(s4, LIGHT_BG)
    add_header(s4, "Project Objectives: Engineering & Clinical Targets")

    add_card(s4, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Primary Technical Objectives to be Achieved",
             [
                 "Automated Optical Quality Gatekeeper: Eliminate 'garbage-in, garbage-out' by detecting blur and sensor glare at the camera edge before model inference.",
                 "Multi-Model Architectural Benchmark: Systematically compare ResNet-150, MobileNet, and EfficientNet to identify the best trade-off between edge CPU latency and diagnostic sensitivity.",
                 "Overcoming Extreme Class Imbalance: Formulate inverse-frequency loss weighting to ensure high sensitivity on rare sight-threatening stages (Severe NPDR and Proliferative DR).",
                 "Track C Landmark Localization: Automate detection of the Optic Disc boundary, Cup-to-Disc Ratio (CDR), and Fovea centralis without manual annotations.",
                 "Clinically Significant Macular Edema (CSME) Threat Assessment: Quantify physical distance from hard exudate clusters to the foveal avascular zone."
             ], status_type="info")

    add_card(s4, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Deployment & Clinical Interoperability Goals",
             [
                 "Real-Time Edge CPU Inference: Achieve forward pass execution in under 50 ms on standard non-GPU laptop processors.",
                 "Transparent Diagnostic Justification: Generate authentic Grad-CAM saliency maps detailing microaneurysms, hemorrhages, and exudate clusters.",
                 "Dual-Mode Clinical PACS Interface: Build both an International Research Console (deep technical audit) and a Doctor's Rapid Consultation Portal (1-click triage).",
                 "Ayushman Bharat Digital Mission (ABDM) Integration: Generate standard FHIR R4 JSON bundles mapped to SNOMED-CT and LOINC ontologies.",
                 "Operational Rural Camp Capacity Planning: Model discrete-event queueing dynamics to minimize rural patient wait times and optimize camera throughput."
             ], status_type="info")

    # =========================================================================
    # SLIDE 5: SUBHAM PANIGRAHI (1/2) - DATASET
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    add_bg(s5, LIGHT_BG)
    add_header(s5, "Subham Panigrahi (Data Science 1): Multi-Benchmark Dataset Curation",
               "SUBHAM PANIGRAHI (12312794) | DATA SCIENCE 1 - SLIDE 1 OF 2")

    add_card(s5, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Dataset Ingestion & Harmonization (Started)",
             [
                 "Ingested and parsed the official Indian Diabetic Retinopathy Image Dataset (IDRiD) challenge repository (516 patient fundus captures).",
                 "Structured dataset catalogs across all three official clinical tracks: Track B (Disease Grading), Track C (Landmark Localization), and Track A (Lesion Segmentation).",
                 "Standardized clinical labels from heterogeneous sources (IDRiD, APTOS-2019, EyePACS, and Messidor) onto the 5-stage International Clinical Diabetic Retinopathy (ICDR) scale.",
                 "Formulated dataset index parsers supporting both normalized relative paths and raw image directory lookups."
             ], status_type="achieved")

    add_card(s5, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Current Phase & Work Remaining",
             [
                 "Addressing Severe Class Imbalance: In the 413-image training cohort, Stage 1 (Mild NPDR) has only 20 samples compared to 136 in Stage 2; fine-tuning stratified splits to avoid zero-sample validation splits.",
                 "Cross-Benchmark Harmonization: Currently standardizing different camera resolutions ($1050x1050$ up to $4288x2848$) and color profiles across multi-center datasets.",
                 "Ongoing Task: Finalizing data pipeline testing across varying aperture aspect ratios and creating procedural verification datasets for edge stress testing."
             ], status_type="ongoing")

    # =========================================================================
    # SLIDE 6: SUBHAM PANIGRAHI (2/2) - IQA GATEKEEPER
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    add_bg(s6, LIGHT_BG)
    add_header(s6, "Subham Panigrahi (Data Science 1): 5-Parameter Optical IQA Gatekeeper",
               "SUBHAM PANIGRAHI (12312794) | DATA SCIENCE 1 - SLIDE 2 OF 2")

    add_card(s6, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Optical Quality Estimators Formulated (Started)",
             [
                 "Formulated mathematical focus blur estimation based on the variance of the discrete Laplacian operator: Var(Laplacian(I)).",
                 "Designed a 4-quadrant illumination symmetry estimator to detect non-mydriatic lens reflex, corneal glare, and pupil shadow vignetting.",
                 "Implemented dynamic range contrast estimation specifically on the retinal green channel (where hemoglobin vascular absorption is maximal).",
                 "Built initial composite quality score calculation (0 to 100) and 3-tier clinical action categorization: Good, Needs Enhancement, Retake Image."
             ], status_type="achieved")

    add_card(s6, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Current Phase & Work Remaining",
             [
                 "Calibration Against Real Optical Defects: Tuning metric weights (blur vs illumination vs noise) against real out-of-focus and poorly illuminated camp captures.",
                 "Distinguishing Cataracts vs Defocus: Currently working on differentiating patient media opacity (cataractous blur) from camera operator motion blur to avoid incorrect retake loops.",
                 "Ongoing Task: Integrating the IQA gatekeeper directly into real-time camera ingestion so health workers receive instant feedback before the patient leaves the chair."
             ], status_type="ongoing")

    # =========================================================================
    # SLIDE 7: KONDURI MRUNAL (1/2) - PREPROCESSING
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    add_bg(s7, LIGHT_BG)
    add_header(s7, "Konduri Mrunal (Data Science 2): Retinal Enhancement Pipeline",
               "KONDURI MRUNAL (12316339) | DATA SCIENCE 2 - SLIDE 1 OF 2")

    add_card(s7, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Enhancement Pipeline Setup (Started)",
             [
                 "Decoupled RGB color channels into the CIELAB (L*a*b*) color space, isolating perceptual luminance (L*) from chromaticity (a*, b*) to prevent color distortion.",
                 "Implemented initial Rayleigh-distribution Contrast Limited Adaptive Histogram Equalization (CLAHE) on the L* channel to sharpen microaneurysms and hemorrhages.",
                 "Formulated morphological background subtraction using a disk structuring element to counteract non-uniform illumination falloff.",
                 "Integrated edge-preserving 2D median filtering (3x3 kernel) to suppress high-frequency digital camera sensor noise."
             ], status_type="achieved")

    add_card(s7, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Current Phase & Work Remaining",
             [
                 "Hyperparameter Optimization: Currently experimenting with CLAHE clip limits (1.5 to 3.0) and tile grid dimensions (8x8 vs 16x16) across different fundus camera makes.",
                 "Vascular Edge Preservation: Validating that illumination correction does not inadvertently erode delicate neovascularization networks in Stage 4 scans.",
                 "Ongoing Task: Quantifying objective image enhancement metrics (PSNR, SSIM, Contrast Improvement Index) across the full dataset cohort."
             ], status_type="ongoing")

    # =========================================================================
    # SLIDE 8: KONDURI MRUNAL (2/2) - QUEUE SIMULATION
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    add_bg(s8, LIGHT_BG)
    add_header(s8, "Konduri Mrunal (Data Science 2): Rural Camp Queueing Simulation",
               "KONDURI MRUNAL (12316339) | DATA SCIENCE 2 - SLIDE 2 OF 2")

    add_card(s8, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Camp Queueing Model Initialization (Started)",
             [
                 "Initialized an M/M/c Erlang-C discrete-event queueing model simulating an 8-hour rural primary health centre screening camp.",
                 "Modeled patient arrival patterns (lambda) and camera acquisition positioning times (mu = 3.5 minutes per patient).",
                 "Formulated theoretical comparison curves between single-camera (M/M/1) and dual-camera (M/M/2) camp configurations.",
                 "Identified that the optical camera capture step—not the sub-second AI inference—represents the physical operational bottleneck in rural camps."
             ], status_type="achieved")

    add_card(s8, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Current Phase & Work Remaining",
             [
                 "Field Data Calibration: Currently collecting empirical distribution data on rural patient intake, registration delay, and operator positioning variance.",
                 "Dynamic Surge Modeling: Incorporating non-stationary arrival surges (e.g. morning crowd peaks typical in village screening camps).",
                 "Ongoing Task: Linking queue metrics directly into the clinical workstation dashboard to assist camp coordinators with staffing and camera allocation in real time."
             ], status_type="ongoing")

    # =========================================================================
    # SLIDE 9: RAJBARDHAN KUMAR (1/2) - MOBILENETV2 ARCHITECTURE & SPECS
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    add_bg(s9, LIGHT_BG)
    add_header(s9, "Rajbardhan Kumar (ML 1): MobileNetV2 Identity & Training Setup",
               "RAJBARDHAN KUMAR (12326119) | MACHINE LEARNING 1 - SLIDE 1 OF 2")

    add_card(s9, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "MobileNetV2 Model Identity & Surgery (Achieved)",
             [
                 "Backbone: MobileNetV2 (Sandler et al., CVPR 2018) on PyTorch 2.14 / Torchvision 0.29 with ImageNet-1K pretrained weights (224x224x3 RGB from 4288x2848).",
                 "Parameter Budget: 2,230,277 Total (~2.23M) — 1,687,749 Trainable (top blocks 14-18 + head) and 542,528 Frozen (early blocks 0-13).",
                 "Compact Footprint: 8.7 MB (.pth) and 2.77 MB (quantized .tflite) — ~60% smaller than EfficientNet-B0 (5.3M) and ~11.5x smaller than ResNet-50 (25.6M).",
                 "Loss & Optimizer: Inverse-Frequency Weighted Cross-Entropy w=[0.62, 4.13, 0.61, 1.12, 1.69]; AdamW (lr=1e-4, decay=1e-4) + Cosine Annealing (15 epochs, grad clip <= 1.0)."
             ], status_type="achieved")

    add_card(s9, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Preprocessing Integration & Ongoing Work",
             [
                 "Preprocessing Pipeline: Integrated CIELAB Rayleigh CLAHE (clipLimit=2.0, 8x8 grid) on L*-channel + Circular Mask Crop to isolate retinal vasculature.",
                 "Ongoing Work - Grade 1 Scarcity: Mild NPDR comprises only ~4.8% of the test set (N1=5) with subtle <15 um microaneurysms; exploring focal loss & oversampling.",
                 "Ongoing Task: Validating quantized .tflite inference parity against the PyTorch FP32 checkpoint on target ARM/x86 edge hardware.",
                 "Next Step: Cross-validating MobileNetV2 feature extraction against ResNet-150 (Priyam) and EfficientNet-B0 (Likhith) under unified IDRiD splits."
             ], status_type="ongoing")

    # =========================================================================
    # SLIDE 10: RAJBARDHAN KUMAR (2/2) - MOBILENETV2 BENCHMARKS (N=103)
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    add_bg(s10, LIGHT_BG)
    add_header(s10, "Rajbardhan Kumar (ML 1): IDRiD Track B Benchmarks (N=103)",
               "RAJBARDHAN KUMAR (12326119) | MACHINE LEARNING 1 - SLIDE 2 OF 2")

    add_card(s10, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Hold-Out Test Set Benchmarks (N=103) Achieved",
             [
                 "Referable DR Sensitivity: 85.94% (Exceeds WHO & NHS >= 80.0% clinical screening threshold for Grade >= 2).",
                 "Referable DR Specificity: 71.79% (>= 70.0% target), minimizing false-positive load on tertiary eye clinics (TP=55, FN=9, FP=11, TN=28).",
                 "Quadratic Weighted Kappa (kappa_w): 0.5823 (> 0.50 target), showing substantial ordinal agreement across 5 ICDR stages.",
                 "Binary DR Screening (Grade 0 vs 1-4): 80.58% Accuracy (82.6% Sens, 64.7% Spec); Overall 5-class Accuracy: 46.60%.",
                 "Edge Latency: 43.47 ms on non-GPU CPU (~23.0 FPS, well under 100 ms target); ~8-12 ms projected on T4 GPU (>85 FPS)."
             ], status_type="achieved")

    add_card(s10, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Current Phase & Work Remaining",
             [
                 "Hierarchical Triage Validation: Level 1 (Any DR: 80.58% acc) -> Level 2 (Referable DR: 85.94% sens) pipeline ready for clinical workstation integration.",
                 "Addressing Fine-Grained Recall: Improving Grade 1 (0.00% recall, N=5) and Grade 3 (31.58% recall, N=19) discrimination via multi-scale patching.",
                 "External Dataset Generalization: Testing the trained IDRiD MobileNetV2 weights on APTOS-2019, Messidor, and EyePACS cohorts (work in progress).",
                 "Ongoing Task: Packaging the 2.77 MB .tflite artifact for offline Android/handheld ophthalmoscope deployment."
             ], status_type="ongoing")

    # =========================================================================
    # SLIDE 11: PRIYAM SAXENA (1/2) - RESNET-150
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    add_bg(s11, LIGHT_BG)
    add_header(s11, "Priyam Saxena (Machine Learning 2): ResNet-150 Backbone Architecture",
               "PRIYAM SAXENA (12313674) | MACHINE LEARNING 2 - SLIDE 1 OF 2")

    add_card(s11, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "ResNet-150/152 Architecture Setup (Started)",
             [
                 "Implemented the deep residual transfer learning backbone (ResNet-150 / ResNet-152, 152 layers, ~60.2M parameters) featuring bottleneck residual blocks [1x1, 3x3, 1x1].",
                 "Executed custom network surgery: stripped ImageNet head, attached Adaptive Average Pooling, Dropout (p=0.40), and 5-class linear projection.",
                 "Froze early feature extraction stages (Layers 1 to 3) and fine-tuned Layer 4 + classification head to specialize on retinal microvascular lesions.",
                 "Engineered CPU-optimized forward inference pipeline achieving ~42.5 ms execution latency on standard field laptop processors."
             ], status_type="achieved")

    add_card(s11, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Current Phase & Work Remaining",
             [
                 "Inverse Class Weighting Calibration: Fine-tuning class penalty weights (w_c = N / 5N_c) in CrossEntropyLoss to eliminate misclassification of rare Severe NPDR cases.",
                 "Cosine Annealing Optimization: Tuning warm restart periods and weight decay (1e-4) to prevent overfitting on subtle fundus artifacts.",
                 "Ongoing Task: Running multi-seed cross-validation across the 516-patient IDRiD cohort to verify statistical stability."
             ], status_type="ongoing")

    # =========================================================================
    # SLIDE 12: PRIYAM SAXENA (2/2) - LANDMARKS & VALIDATION
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    add_bg(s12, LIGHT_BG)
    add_header(s12, "Priyam Saxena (Machine Learning 2): Track C Landmarks & Clinical Triage",
               "PRIYAM SAXENA (12313674) | MACHINE LEARNING 2 - SLIDE 2 OF 2")

    add_card(s12, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Landmark Localization & Triage Logic (Started)",
             [
                 "Developed initial Optic Disc (OD) detection using Circular Hough Transform and brightness thresholding.",
                 "Formulated Cup-to-Disc Ratio (CDR) estimation to screen for suspected secondary glaucoma (CDR > 0.50 alert).",
                 "Implemented geometric temporal search vector (2.5 x OD diameter) and parabolic intensity minimum search to pinpoint the Fovea centralis.",
                 "Built clinical referral triage logic: Stage 0-1 mapped to Routine PHC Surveillance; Stage 2-4 mapped to Specialist Referral (30-day, 7-day, or 24-hr emergency)."
             ], status_type="achieved")

    add_card(s12, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Current Phase & Work Remaining",
             [
                 "Clinically Significant Macular Edema (CSME) Threat Scoring: Currently testing Euclidean distance calculation between detected hard exudates and foveal coordinates (500 um threshold).",
                 "Calibration Against IDRiD Track C Ground Truths: Validating automated OD and Fovea pixel coordinates against official expert physician markups.",
                 "Ongoing Task: Expanding the automated unit testing suite and profiling multi-class Quadratic Weighted Kappa (kappa_w) against test hold-out sets."
             ], status_type="ongoing")

    # =========================================================================
    # SLIDE 13: KADAMBALA LIKHITH (1/2) - EFFICIENTNET
    # =========================================================================
    s13 = prs.slides.add_slide(blank_layout)
    add_bg(s13, LIGHT_BG)
    add_header(s13, "Kadambala Likhith (Machine Learning 3): EfficientNet Backbone Architecture",
               "KADAMBALA LIKHITH (12314034) | MACHINE LEARNING 3 - SLIDE 1 OF 2")

    add_card(s13, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "EfficientNet Architecture Setup (Started)",
             [
                 "Configured the EfficientNet (EfficientNet-B0) backbone utilizing compound scaling to balance depth, width, and resolution (~5.3M parameters).",
                 "Conducted network surgery on the classification head: connected Dropout (p=0.40) and Dense projection layer to 5-unit ICDR stage outputs.",
                 "Implemented layer freezing strategy: preserved early MBConv stages (0 to 4) while keeping top MBConv blocks (5 to 8) trainable.",
                 "Constructed training and evaluation dataloaders with standard ImageNet normalization and retinal data augmentations."
             ], status_type="achieved")

    add_card(s13, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Measured IDRiD Results (N=103) & Work Remaining",
             [
                 "Achieved on IDRiD Track B (N=103): Highest QWK (0.6473), 54.37% 5-class Acc, 83.50% Binary Acc, 84.38% Referable Sens, 79.49% Spec at 41.51 ms CPU.",
                 "Compact Footprint: 4,013,953 total params (~4.01M), 3,705,293 trainable, 15.60 MB (.pth) — running in real time under 45 ms on non-GPU CPUs.",
                 "Work Remaining: External cross-dataset validation on APTOS-2019, Messidor, and EyePACS + wiring efficientnet_b0 into classification/build_model.py."
             ], status_type="ongoing")

    # =========================================================================
    # SLIDE 14: KADAMBALA LIKHITH (2/2) - GRAD-CAM
    # =========================================================================
    s14 = prs.slides.add_slide(blank_layout)
    add_bg(s14, LIGHT_BG)
    add_header(s14, "Kadambala Likhith (Machine Learning 3): Grad-CAM Explainable AI & Roadmap",
               "KADAMBALA LIKHITH (12314034) | MACHINE LEARNING 3 - SLIDE 2 OF 2")

    add_card(s14, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Grad-CAM Explainability Engine (Started)",
             [
                 "Target Layer Verification: Hooked model.features[-1] (1x1 pointwise expansion conv outputting 1,280 channels at 7x7 spatial resolution) in MobileNetV2.",
                 "Computed neuron importance weights via global average pooling of partial derivatives: alpha_k^c = (1/Z) * sum(d(Y^c)/d(A^k)), followed by ReLU.",
                 "Clinical Verification (Grade 2 Moderate NPDR): Localized saliency over hard exudate clusters and punctate microaneurysms in the macular periphery.",
                 "Clinical Verification (Grade 4 PDR): Diffuse high-intensity activation spanning neovascular tufts near the optic disc and preretinal hemorrhages."
             ], status_type="achieved")

    add_card(s14, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Current Phase & Work Remaining",
             [
                 "Automated Lesion Bounding Boxes: Currently refining Otsu adaptive thresholding and contour extraction to draw precise bounding boxes around microaneurysms.",
                 "Anatomical Quadrant Mapping: Developing spatial mapping of lesion centroids into 4 physiological quadrants (Superotemporal, Inferotemporal, etc.).",
                 "Ongoing Task: Generating structured natural language clinical justifications explaining model visual attention to non-specialist rural healthcare workers."
             ], status_type="ongoing")

    # =========================================================================
    # SLIDE 15: VAIBHAV RAJ (1/2) - CLINICAL WORKSTATION
    # =========================================================================
    s15 = prs.slides.add_slide(blank_layout)
    add_bg(s15, LIGHT_BG)
    add_header(s15, "Vaibhav Raj (Full Stack): Dual-Mode Clinical PACS Workstation",
               "VAIBHAV RAJ (12325142) | FULL STACK & INTEGRATION - SLIDE 1 OF 2")

    add_card(s15, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Workstation Interface Setup (Started)",
             [
                 "Engineered the dual-mode web diagnostic workstation architecture in app.py.",
                 "Mode 1 - International Research Console (/): 3-column clinical PACS diagnostic layout (Study metadata -> Calibrated viewport -> Triage decision).",
                 "Integrated interactive viewport controls: zoom/pan, retinal laterality flip (OD vs OS), 3 layout orientations (Horizontal Split, 3-Column, Vertical), and 5 surgical accent palettes.",
                 "Mode 2 - Doctor's Rapid Consultation Portal (/doctor): High-clarity physician triage screen displaying ICDR stage, referral timeline, and landmark measurements."
             ], status_type="achieved")

    add_card(s15, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Current Phase & Work Remaining",
             [
                 "Dynamic Model Selector Integration: Currently connecting backend REST endpoints to allow instant switching between ResNet-150, MobileNet, and EfficientNet in the UI.",
                 "Darkroom PACS Contrast Optimization: Enhancing dark theme legibility across high-resolution retina canvases for low-ambient examination rooms.",
                 "Ongoing Task: Linking live caliper measurements (micrometers) directly to the interactive HTML5 canvas."
             ], status_type="ongoing")

    # =========================================================================
    # SLIDE 16: VAIBHAV RAJ (2/2) - ABDM FHIR & CLI
    # =========================================================================
    s16 = prs.slides.add_slide(blank_layout)
    add_bg(s16, LIGHT_BG)
    add_header(s16, "Vaibhav Raj (Full Stack): ABDM FHIR R4 Interop & Master Orchestrator",
               "VAIBHAV RAJ (12325142) | FULL STACK & INTEGRATION - SLIDE 2 OF 2")

    add_card(s16, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Interoperability & CLI Setup (Started)",
             [
                 "Built reports/export_fhir.py generating Ayushman Bharat Digital Mission (ABDM) FHIR R4 JSON diagnostic report bundles.",
                 "Mapped clinical findings to international ontologies: LOINC 59282-4 (DR study), LOINC 8687-6 (Fundus photo), and SNOMED-CT clinical codes.",
                 "Developed unified multi-mode CLI entry point (main.py) supporting --mode ui, --mode predict, --mode quality, and --mode simulate.",
                 "Created zero-overhead single-page A4 print stylesheet in the Doctor Portal for formal hospital stationery."
             ], status_type="achieved")

    add_card(s16, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.3),
             "Current Phase & Work Remaining",
             [
                 "Telemedicine Provenance & Signatures: Implementing digital physician signature sign-off lines and cryptographic checksum verification in the FHIR output.",
                 "Subsystem Decoupling: Ensuring all modules communicate over typed JSON interfaces with zero memory leaks during continuous 8-hour camp operation.",
                 "Ongoing Task: Conducting end-to-end integration stress tests simulating high-volume patient batches."
             ], status_type="ongoing")

    # =========================================================================
    # SLIDE 17: STAGE-WISE PERFORMANCE & HIERARCHICAL TRIAGE (N=103)
    # =========================================================================
    s17 = prs.slides.add_slide(blank_layout)
    add_bg(s17, LIGHT_BG)
    add_header(s17, "MobileNetV2 Stage-Wise Breakdown & Hierarchical Triage (N=103)",
               "DRISHTI-AI | IDRID TRACK B TEST COHORT BENCHMARK")

    stage_headers = ["Stage", "Clinical Label", "Precision", "Recall", "F1-Score", "Support", "Key Clinical Lesions"]
    stage_rows = [
        ["Grade 0", "No Apparent DR", "62.86%", "64.71%", "0.6377", "34", "Healthy retina, intact vasculature"],
        ["Grade 1", "Mild NPDR", "0.00%", "0.00%", "0.0000", "5", "Microaneurysms only (severe scarcity)"],
        ["Grade 2", "Moderate NPDR", "52.00%", "40.62%", "0.4561", "32", "Dot/blot hemorrhages, hard exudates"],
        ["Grade 3", "Severe NPDR", "33.33%", "31.58%", "0.3243", "19", "4-2-1 rule: venous beading, IRMA"],
        ["Grade 4", "Proliferative DR", "30.43%", "53.85%", "0.3889", "13", "Neovascularization, vitreous hemorrhage"],
        ["Macro Avg", "Unweighted (5-Class)", "35.73%", "38.15%", "0.3614", "103", "Unweighted average across 5 stages"],
        ["Weighted Avg", "Frequency-Weighted", "46.89%", "46.60%", "0.4611", "103", "QWK (kappa_w) = 0.5823 (> 0.50 target)"]
    ]
    add_styled_table(
        s17, Inches(0.8), Inches(1.6), Inches(11.7), Inches(3.25),
        stage_headers, stage_rows,
        col_widths=[Inches(1.1), Inches(1.9), Inches(1.1), Inches(1.1), Inches(1.1), Inches(0.9), Inches(4.5)],
        highlight_row=6
    )

    add_card(s17, Inches(0.8), Inches(5.0), Inches(5.7), Inches(2.15),
             "Two-Tier Hierarchical Clinical Triage",
             [
                 "Level 1 (Any DR vs No DR): 80.58% Accuracy | 82.6% Sensitivity | 64.7% Specificity.",
                 "Level 2 (Referable DR Grade >= 2): 85.94% Sensitivity (WHO >=80%) | 71.79% Specificity (TP=55, FN=9, FP=11, TN=28)."
             ], status_type="achieved")

    add_card(s17, Inches(6.8), Inches(5.0), Inches(5.7), Inches(2.15),
             "Clinical Note on Grade 1 & Ongoing Tuning",
             [
                 "Grade 1 (~4.8% of test set, N1=5) consists solely of subtle <15 um microaneurysms; often grouped into non-referable triage (Gulshan et al., JAMA 2016).",
                 "Work in Progress: Refining focal loss & multi-scale crops to boost early-stage sensitivity without sacrificing Referable DR recall."
             ], status_type="ongoing")

    # =========================================================================
    # SLIDE 18: ARCHITECTURAL COMPARISON & CONSOLIDATED WORK TO DO
    # =========================================================================
    s18 = prs.slides.add_slide(blank_layout)
    add_bg(s18, LIGHT_BG)
    add_header(s18, "Comparative Vision Backbone Study & Consolidated Roadmap",
               "DRISHTI-AI | MULTI-MODEL BENCHMARK & NEXT MILESTONES")

    arch_headers = ["Architecture (Owner)", "Params", "Size", "CPU Latency", "QWK", "Sensitivity", "Specificity"]
    arch_rows = [
        ["EfficientNet-B0 (Likhith) [MEASURED]", "4.01 M", "15.6 MB", "41.5 ms", "0.6473", "84.38%", "79.49%"],
        ["MobileNetV2 (Rajbardhan) [MEASURED]", "2.23 M", "8.7 MB", "43.5 ms", "0.5823", "85.94%", "71.79%"],
        ["MobileNetV2 (No Weighted Loss)", "2.23 M", "8.75 MB", "36.5 ms", "0.5264", "82.81%", "64.10%"],
        ["MobileNetV2 (Raw RGB, No CLAHE)", "2.23 M", "8.75 MB", "32.7 ms", "0.5006", "87.50%", "58.97%"],
        ["ResNet-152 Saved (Priyam) [MEASURED]", "58.15 M", "666.8 MB", "256.0 ms", "0.2034", "54.69%", "82.05%"],
        ["ResNet-50 / VGG-16 / ViT-B (Ref)", "25-138M", "98-528MB", "145-510ms", "--", "84-89%", "--"]
    ]
    add_styled_table(
        s18, Inches(0.8), Inches(1.6), Inches(11.7), Inches(3.0),
        arch_headers, arch_rows,
        col_widths=[Inches(3.2), Inches(1.2), Inches(1.3), Inches(1.4), Inches(1.1), Inches(1.5), Inches(2.0)],
        highlight_row=0
    )

    add_card(s18, Inches(0.8), Inches(4.75), Inches(5.7), Inches(2.4),
             "Key Measured Ablation & Model Takeaways",
             [
                 "CIELAB CLAHE + Weighted Loss Proven: Removing CLAHE drops QWK (0.5823 -> 0.5006) & Spec (71.8% -> 59.0%); removing weights drops QWK to 0.5264.",
                 "Compact Edge Models Dominate: EfficientNet-B0 (0.6473 QWK, 41.5 ms) & MobileNetV2 (85.94% sens, 8.7 MB) beat the 666.8 MB ResNet-152 checkpoint (0.2034 QWK, 256 ms)."
             ], status_type="achieved")

    add_card(s18, Inches(6.8), Inches(4.75), Inches(5.7), Inches(2.4),
             "Consolidated Work Still To Do (In Progress)",
             [
                 "Complete multi-epoch training & external validation for ResNet-150 (Priyam) and EfficientNet-B0 (Likhith) on APTOS/Messidor/EyePACS.",
                 "Connect IQA Gatekeeper -> CLAHE -> Inference -> Grad-CAM -> ABDM FHIR R4 in full end-to-end field camp stress tests with ophthalmologists."
             ], status_type="ongoing")

    # =========================================================================
    # SLIDE 19: VISUAL ANALYTICS - CONFUSION MATRIX & STAGE-WISE METRICS
    # =========================================================================
    s19 = prs.slides.add_slide(blank_layout)
    add_bg(s19, LIGHT_BG)
    add_header(s19, "Visual Analytics: Confusion Matrix & Stage-Wise Metrics (N=103)",
               "DRISHTI-AI | MOBILENETV2 DIAGNOSTIC PERFORMANCE PLOTS")

    s19.shapes.add_picture("documentation/figures/chart1_confusion_and_metrics.png",
                           Inches(0.75), Inches(1.55), width=Inches(11.8))

    add_card(s19, Inches(0.8), Inches(6.0), Inches(11.7), Inches(1.25),
             "Key Diagnostic Observation (IDRiD Track B Test Cohort, N=103)",
             [
                 "Strong separation on Healthy (Grade 0: 64.7% recall) and Proliferative DR (Grade 4: 53.9% recall), yielding 85.94% Referable DR sensitivity and 0.5823 QWK; Grade 1 (N=5) remains an active focus for focal-loss & multi-scale tuning."
             ], status_type="info")

    # =========================================================================
    # SLIDE 20: WHICH MODEL SHOWS BEST RESULTS & WHY?
    # =========================================================================
    s20 = prs.slides.add_slide(blank_layout)
    add_bg(s20, LIGHT_BG)
    add_header(s20, "Which Model Shows the Best Results & Why?",
               "DRISHTI-AI | COMPARATIVE MODEL SELECTION ANALYSIS")

    s20.shapes.add_picture("documentation/figures/chart2_model_tradeoff.png",
                           Inches(0.65), Inches(1.65), width=Inches(7.35))

    add_card(s20, Inches(8.15), Inches(1.65), Inches(4.45), Inches(5.35),
             "Edge Winners: EfficientNet-B0 & MobileNetV2",
             [
                 "Best Overall Balance (EfficientNet-B0, Likhith): Highest measured QWK (0.6473), 54.37% 5-class Acc, 83.50% Binary Acc, 84.38% Sens, 79.49% Spec at 41.51 ms CPU.",
                 "Best Sensitivity & Footprint (MobileNetV2, Rajbardhan): Highest Referable DR Sensitivity (85.94%), smallest size (8.7 MB .pth / 2.77 MB .tflite), 43.47 ms CPU.",
                 "Saved ResNet-152 (Priyam): 256.0 ms CPU (6x slower) and 666.8 MB on disk with 0.2034 QWK — proving compact edge-tuned models win for rural PHCs."
             ], status_type="achieved")

    # =========================================================================
    # SLIDE 21: LATENCY & FOOTPRINT COMPARISON + WORK IN PROGRESS
    # =========================================================================
    s21 = prs.slides.add_slide(blank_layout)
    add_bg(s21, LIGHT_BG)
    add_header(s21, "Edge Latency & Storage Footprint + Ongoing Project Roadmap",
               "DRISHTI-AI | RESOURCE EFFICIENCY & WORK IN PROGRESS")

    s21.shapes.add_picture("documentation/figures/chart3_latency_size_bars.png",
                           Inches(0.8), Inches(1.55), width=Inches(11.7))

    add_card(s21, Inches(0.8), Inches(5.45), Inches(11.7), Inches(1.7),
             "Multi-Model Comparative Paper Pipeline & Work Still To Do",
             [
                 "Reproducible Colab Notebooks Ready: DRISHTI_AI_EfficientNetB0.ipynb (Likhith), DRISHTI_AI_ResNet150.ipynb (Priyam), and DRISHTI_AI_Ablation_and_Comparison.ipynb (2-row ablation: Raw RGB vs CLAHE, Unweighted vs Weighted Loss on N=103). Active work continues on running these comparative runs, external validation, and rural camp trials."
             ], status_type="ongoing")

    prs.save(filename)
    print(f"[SUCCESS] Presentation successfully created: {filename}")
    print(f"[INFO] Total Slides: {len(prs.slides)}")

if __name__ == "__main__":
    create_deck()

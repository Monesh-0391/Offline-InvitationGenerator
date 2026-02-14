import streamlit as st
from PIL import Image, ImageDraw, ImageFont, ImageOps
import io
import textwrap

# -----------------------------
# Circular Image Function
# -----------------------------
def circular_image(img_file, size):
    img = Image.open(img_file).convert("RGBA")
    img = ImageOps.fit(img, (size, size))
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, size, size), fill=255)
    img.putalpha(mask)
    return img

# -----------------------------
# Page Setup
# -----------------------------
st.set_page_config(page_title="Premium VIT Invitation Generator", layout="centered")
st.title("🎓 Premium VIT Invitation Generator")

# -----------------------------
# Inputs
# -----------------------------
title = st.text_input("Main Title")
subtitle = st.text_input("Subtitle")
description = st.text_area("Description")

col1, col2, col3 = st.columns(3)
date_v = col1.text_input("Date")
time_v = col2.text_input("Time")
venue_v = col3.text_input("Venue")

st.subheader("Panel Members")
num_guests = st.slider("Number of Guests", 1, 3, 1)

guests = []
for i in range(num_guests):
    st.markdown(f"### Guest {i+1}")
    c1, c2 = st.columns(2)
    name = c1.text_input("Name", key=f"name{i}")
    desig = c2.text_input("Designation", key=f"desig{i}")
    photo = st.file_uploader("Upload Photo", type=["png","jpg","jpeg"], key=f"photo{i}")
    guests.append({"name": name, "desig": desig, "photo": photo})

st.subheader("Coordinators")
c1, c2 = st.columns(2)
faculty = c1.text_input("Faculty Coordinator")
student = c2.text_input("Student Coordinator")
contact = st.text_input("Contact")

# -----------------------------
# Generate
# -----------------------------
if st.button("Generate Invitation"):

    W, H = 2480, 3508
    canvas = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(canvas)

    TITLE_BLUE = "#1f3c88"
    NAVY = "#003366"
    FOOTER = "#1f4e79"
    PURPLE1 = "#b185db"
    PURPLE2 = "#c77dff"

    try:
        f_title = ImageFont.truetype("arialbd.ttf", 130)
        f_sub = ImageFont.truetype("arial.ttf", 70)
        f_body = ImageFont.truetype("arial.ttf", 60)
        f_small = ImageFont.truetype("arial.ttf", 50)
    except:
        f_title = f_sub = f_body = f_small = ImageFont.load_default()

    # ---------------- LOGO ----------------
    try:
        logo = Image.open("vit_logo.png").convert("RGBA")
        logo.thumbnail((1100,1100))
        canvas.paste(logo, (W//2 - logo.width//2, 120), logo)
    except:
        pass

    y = 550

    # ---------------- TITLE ----------------
    w = draw.textlength(title.upper(), font=f_title)
    draw.text(((W - w)/2, y), title.upper(), font=f_title, fill=TITLE_BLUE)
    y += 160

    # ---------------- SUBTITLE ----------------
    w = draw.textlength(subtitle, font=f_sub)
    draw.text(((W - w)/2, y), subtitle, font=f_sub, fill="gray")
    y += 120

    # ---------------- DESCRIPTION ----------------
    lines = textwrap.wrap(description, width=60)
    for line in lines:
        w = draw.textlength(line, font=f_body)
        draw.text(((W - w)/2, y), line, font=f_body, fill="black")
        y += 80

    y += 60

    # ---------------- PANEL MEMBERS ----------------
    draw.text((250, y), "Panel Members :", font=f_body, fill="black")
    y += 80

    card_w = 650
    card_h = 900
    gap = 150
    total_w = num_guests * card_w + (num_guests - 1) * gap
    start_x = (W - total_w) // 2

    for i, g in enumerate(guests):
        x = start_x + i * (card_w + gap)

        draw.rounded_rectangle(
            [x, y, x + card_w, y + card_h],
            radius=60,
            fill=NAVY
        )

        if g["photo"]:
            img = circular_image(g["photo"], 350)
            canvas.paste(img, (x + 150, y + 80), img)

        draw.text((x + card_w//2, y + 550),
                  g["name"].upper(),
                  font=f_body,
                  fill="white",
                  anchor="mm")

        draw.text((x + card_w//2, y + 630),
                  g["desig"],
                  font=f_small,
                  fill="white",
                  anchor="mm")

    y += card_h + 120

    # ---------------- DATE / TIME / VENUE ----------------
    center_x = W//2
    icon_x = center_x - 220
    text_x = center_x - 100
    line_gap = 130

    def draw_info(y_pos, icon_path, text):
        try:
            icon = Image.open(icon_path).convert("RGBA")
            icon.thumbnail((70,70))
            canvas.paste(icon, (icon_x, y_pos-30), icon)
        except:
            pass
        draw.text((text_x, y_pos), text, font=f_body, fill="black")

    draw_info(y, "calendar_icon.png", date_v)
    draw_info(y+line_gap, "clock_icon.png", time_v)
    draw_info(y+line_gap*2, "location_icon.png", venue_v)

    # ---------------- COORDINATORS ----------------
    footer_height = 200
    coord_y = H - footer_height - 320

    box_w = 900
    box_h = 220
    gap_boxes = 200

    left_x = W//2 - box_w - gap_boxes//2
    right_x = W//2 + gap_boxes//2

    draw.rounded_rectangle(
        [left_x, coord_y, left_x + box_w, coord_y + box_h],
        radius=50,
        fill=PURPLE1
    )

    draw.text((left_x + 40, coord_y + 40),
              "Faculty Coordinator",
              font=f_small,
              fill="white")

    draw.text((left_x + 40, coord_y + 110),
              faculty,
              font=f_body,
              fill="white")

    draw.rounded_rectangle(
        [right_x, coord_y, right_x + box_w, coord_y + box_h],
        radius=50,
        fill=PURPLE2
    )

    draw.text((right_x + 40, coord_y + 40),
              "Student Coordinator",
              font=f_small,
              fill="white")

    draw.text((right_x + 40, coord_y + 100),
              student,
              font=f_body,
              fill="white")

    draw.text((right_x + 40, coord_y + 160),
              f"Contact : {contact}",
              font=f_small,
              fill="white")

    # ---------------- FOOTER (FIXED) ----------------
    footer_y = H - footer_height
    draw.rectangle([0, footer_y, W, H], fill=FOOTER)

    items = [
        ("linkedin_icon.png", "@monesh_06"),
        ("web_icon.png", "monesh.vit.ac.in"),
        ("insta_icon.png", "monesh_06"),
        ("mail_icon.png", "mone@gmail.com")
    ]

    padding = 300
    usable_width = W - 2 * padding
    gap_space = usable_width // len(items)

    for i, (icon_path, text) in enumerate(items):
        x = padding + i * gap_space

        try:
            icon = Image.open(icon_path).convert("RGBA")
            icon.thumbnail((60,60))
            canvas.paste(icon, (x, footer_y+65), icon)
        except:
            pass

        # Prevent overflow
        max_text_width = gap_space - 120
        trimmed = text
        while draw.textlength(trimmed, font=f_small) > max_text_width and len(trimmed) > 0:
            trimmed = trimmed[:-1]

        if trimmed != text:
            trimmed = trimmed[:-3] + "..."

        draw.text(
            (x + 80, footer_y + 75),
            trimmed,
            font=f_small,
            fill="white"
        )

    # ---------------- OUTPUT ----------------
    st.image(canvas, use_container_width=True)

    pdf = io.BytesIO()
    canvas.save(pdf, format="PDF")
    st.download_button("Download Invitation",
                       data=pdf.getvalue(),
                       file_name="Invitation.pdf")
import json
import csv
import datetime
import sys
from itertools import count
import dotenv
import os
from django.http import HttpResponse
from dotenv import load_dotenv
import tempfile

import time
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

load_dotenv()

import os
import csv
import datetime
import sys
from collections.abc import MutableMapping

def flatten_dict(d, parent_key='', sep='.'):
    """Recursively flattens nested dictionaries."""
    items = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, MutableMapping):
            items.extend(flatten_dict(v, new_key, sep=sep).items())
        elif isinstance(v, list):
            # Store list as JSON string
            items.append((new_key, json.dumps(v)))
        else:
            items.append((new_key, v))
    return dict(items)

def json_to_csv(request, data,output_dir="./scan_reports"):
    print('in json_to_csv')
    username = request.user.username
    current_time = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
    filename = f'{output_dir}/{username}_{current_time}.csv'

    if not data:
        print("No data provided.")
        return False

    # Flatten each dictionary in the list
    flattened_data = [flatten_dict(item) for item in data]

    # Collect all possible keys for CSV header
    all_keys = set()
    for fd in flattened_data:
        all_keys.update(fd.keys())
    all_keys = sorted(all_keys)  # Optional: sort for consistency

    # Write CSV with all keys as columns
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=all_keys)
        writer.writeheader()
        for row in flattened_data:
            writer.writerow({key: row.get(key, '') for key in all_keys})

    print(f"CSV saved successfully at {filename}")
    return filename



# /////////////////////////////////////////////////////////////////////////////////////////



def zap_flattened_json_to_pdf(request, alert_results, url, output_dir="./scan_reports"):
    """
    Generate a PDF report from ZAP scan results.
    """
    timestamp = int(time.time())
    username = request.user.username
    email = request.user.email

    current_time = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
    filename = f'{output_dir}/{request.user.username}_{current_time}.pdf'

    # Setup PDF document
    doc = SimpleDocTemplate(filename, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    # Title
    story.append(Paragraph(f"Vulnerability Report", styles['Title']))
    story.append(Spacer(1, 12))

    # Metadata
    story.append(Paragraph(f"<b>Target URL:</b> {url}", styles['Normal']))
    story.append(Paragraph(f"<b>Generated for:</b> {username} ({email})", styles['Normal']))
    story.append(Paragraph(f"<b>Generated at:</b> {time.ctime(timestamp)}", styles['Normal']))
    story.append(Spacer(1, 20))

    # Table headers
    data = [["Risk", "Alert", "URL", "Description"]]

    # Add rows for each vulnerability
    for alert in alert_results:
        risk = alert.get("risk", "N/A")
        alert_name = alert.get("alert", "N/A")
        target_url = alert.get("url", "N/A")
        desc = alert.get("description", "N/A")

        data.append([risk, alert_name, target_url, desc])

    # Create table
    table = Table(data, colWidths=[80, 120, 150, 150])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
        ("BACKGROUND", (0, 1), (-1, -1), colors.beige),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
    ]))

    story.append(table)

    # Build PDF
    doc.build(story)

    return filename

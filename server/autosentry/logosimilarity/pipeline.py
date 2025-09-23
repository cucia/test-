# logo_pipeline/pipeline.py
from .scraper import find_logo
from .downloader import download_logo
from .features import extract_features
from .similarity import compare_features

import os
import csv
from datetime import datetime

def compare_logos(main_url, clone_urls):
    results = {}

    # Step 1: Process main site logo
    main_logo_url = find_logo(main_url)
    if not main_logo_url:
     raise Exception(f"Main logo not found for {main_url}")
    main_logo_path = download_logo(main_logo_url, "main_logo.png")
    main_features = extract_features(main_logo_path)

    # Step 2: Process each clone site
    for url in clone_urls:
        try:
            clone_logo_url = find_logo(url)
            if not clone_logo_url:
                results[url] = {'similarity': 0.0, 'logo_url': '', 'error': 'Logo not found'}
                continue
            clone_logo_path = download_logo(clone_logo_url, f"clone_{os.path.basename(url)}.png")
            clone_features = extract_features(clone_logo_path)
            similarity = compare_features(main_features, clone_features)
            results[url] = {
                'similarity': similarity,
                'logo_url': clone_logo_url
            }
        except Exception as e:
            results[url] = {'similarity': 0.0, 'logo_url': '', 'error': str(e)}

    return results


def generate_logo_similarity_csv(report_data: dict, output_dir='media/reports') -> str:
   
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'logo_similarity_report_{timestamp}.csv'
    filepath = os.path.join(output_dir, filename)

    fieldnames = ['Domain', 'Logo URL', 'Similarity Score', 'Registrar', 'Remarks']

    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        for entry in report_data.get('results', []):
            writer.writerow({
                'Domain': entry.get('domain', ''),
                'Logo URL': entry.get('logo_url', ''),
                'Similarity Score': f"{entry.get('logo_similarity', 0.0):.3f}",
                'Registrar': entry.get('registrar', 'Unknown'),
                'Remarks': entry.get('remarks', '')
            })

    return filepath
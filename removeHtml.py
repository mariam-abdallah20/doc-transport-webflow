import os
from bs4 import BeautifulSoup

# Function to process each HTML file
def process_html_file(file_path):
    print(f"Processing file: {file_path}")
    try:
        # Open and read the HTML file
        with open(file_path, 'r', encoding='utf-8') as file:
            soup = BeautifulSoup(file, 'html.parser')

        # Find all anchor tags and modify href attributes
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            if href.endswith('.html'):
                a_tag['href'] = href[:-5]  # Remove the '.html' extension

        # Write the modified HTML back to the file
        with open(file_path, 'w', encoding='utf-8') as file:
            file.write(str(soup))

        print(f"Modified: {file_path}")
    except Exception as e:
        print(f"Error processing {file_path}: {e}")

# Function to process all HTML files recursively
def process_html_files_recursively(directory_path):
    print(f"Starting to process files in: {directory_path}")
    # Walk through the directory, including subdirectories
    for root, _, files in os.walk(directory_path):
        print(f"Checking directory: {root}")
        for file_name in files:
            if file_name.endswith('.html'):
                file_path = os.path.join(root, file_name)
                process_html_file(file_path)

# Example usage
directory_path = './'  # Replace this with your actual path
if os.path.exists(directory_path):
    process_html_files_recursively(directory_path)
else:
    print(f"Directory not found: {directory_path}")

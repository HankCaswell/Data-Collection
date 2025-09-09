import os
import re

# Input folder containing scraped Markdown files
input_dir = "VASources2"

# Output folder for merged Markdown files
output_dir = os.path.join(input_dir, "merged")
os.makedirs(output_dir, exist_ok=True)

def categorize_files(file_list):
    """Groups Markdown files by category based on filename prefixes."""
    categories = {}
    for file in file_list:
        # Extract the category prefix (everything before the first underscore)
        match = re.match(r"([a-zA-Z-]+)_", file)
        if match:
            category = match.group(1)
        else:
            category = "miscellaneous"

        # Add to the category dictionary
        if category not in categories:
            categories[category] = []
        categories[category].append(file)
    
    return categories

def merge_markdown_files(category, files):
    """Merges Markdown files within the same category and saves them."""
    merged_content = f"# {category.replace('-', ' ').title()} Data\n\n"

    for file in files:
        file_path = os.path.join(input_dir, file)
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Add a section heading for each file's content
        merged_content += f"\n\n## {file.replace('_', ' ').replace('.md', '').title()}\n\n"
        merged_content += content
        merged_content += "\n\n---\n\n"  # Separator between sections

    # Save the merged file
    output_file = os.path.join(output_dir, f"{category}.md")
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(merged_content)

    print(f"✅ Merged {len(files)} files into {output_file}")

if __name__ == "__main__":
    # Get all Markdown files in the directory
    md_files = [f for f in os.listdir(input_dir) if f.endswith(".md")]

    # Categorize files based on their prefixes
    categories = categorize_files(md_files)

    # Merge Markdown files within each category
    for category, files in categories.items():
        merge_markdown_files(category, files)

    print("🎉 Merging complete! Check the 'merged' folder in VASources2.")

import requests
import json
import sys
import re

def translate_text(text):
    url = "http://192.168.31.219:11434/api/chat"
    
    payload = {
        "model": "scb10x/typhoon-translate1.5-4b",
        "messages": [
            {"role": "user", "content": f"Translate the following text to Thai:\n\n{text}"}
        ],
        "stream": False
    }
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        result = response.json()
        if 'message' in result and 'content' in result['message']:
             return result['message']['content']
        else:
             print(f"Unexpected response format: {result}")
             return "[Error: Unexpected response format]"
    except requests.exceptions.RequestException as e:
        print(f"Error calling API: {e}")
        return f"[Error: {e}]"

def main():
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
    else:
        input_file = 'input.txt'
        print(f"No input file specified. Defaulting to {input_file}")
        print("Usage: python3 translate.py <input_file>")

    output_file = f"translated_{input_file}"
    
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: {input_file} not found.")
        sys.exit(1)

    # Split into paragraphs using regex to handle multiple newlines with optional whitespace
    # This pattern matches one newline, followed by any amount of whitespace (including other newlines), followed by another newline
    paragraphs = re.split(r'\n\s*\n', content)
    translated_paragraphs = []

    print(f"Found {len(paragraphs)} paragraphs (raw split). Starting translation...")

    valid_paragraphs = []
    for p in paragraphs:
        cleaned = p.strip()
        if cleaned:
            # Replace single newlines within a paragraph with spaces to fix hard wrapping
            cleaned = re.sub(r'\s+', ' ', cleaned)
            valid_paragraphs.append(cleaned)

    print(f"Found {len(valid_paragraphs)} valid paragraphs to translate.")

    for i, paragraph in enumerate(valid_paragraphs):
        print(f"Translating paragraph {i+1}/{len(valid_paragraphs)}...")
        translated_text = translate_text(paragraph)

        translated_paragraphs.append(translated_text)
        print("-" * 20)
        print(translated_text)
        print("-" * 20)

    # Join with double newlines to recreate paragraph structure
    full_translation = '\n\n'.join(translated_paragraphs)

    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(full_translation)
        print(f"Translation saved to {output_file}")
    except IOError as e:
        print(f"Error writing to output file: {e}")

if __name__ == "__main__":
    main()

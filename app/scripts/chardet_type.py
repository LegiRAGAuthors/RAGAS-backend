import chardet 

file_path = 'app/scripts/README.md'

with open(file_path, 'rb') as f:
    raw_data = f.read()
    result = chardet.detect(raw_data)
    detected_encoding = result['encoding']

print(f"Detected encoding for '{file_path}': {detected_encoding}")
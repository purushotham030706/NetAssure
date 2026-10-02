with open('frontend/src/components/UploadScreen.tsx', 'r') as f:
    lines = f.readlines()
for i, line in enumerate(lines):
    if 'type="file"' in line or '<input' in line:
        print(f'{i-5}: {"".join(lines[i-5:i+5])}')

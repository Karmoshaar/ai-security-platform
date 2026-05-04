import requests

# Test text endpoint
text_response = requests.post('http://localhost:8000/predict-text', json={'text': 'Please verify your account urgently'})
print('Text prediction:', text_response.json())

# Test image endpoint (create a dummy image file first)
with open('test_image.jpg', 'wb') as f:
    f.write(b'dummy image data')

with open('test_image.jpg', 'rb') as f:
    image_response = requests.post('http://localhost:8000/predict-image', files={'file': ('test.jpg', f, 'image/jpeg')})

print('Image response status:', image_response.status_code)
print('Image response text:', image_response.text)
try:
    print('Image prediction:', image_response.json())
except:
    print('Could not parse JSON response')
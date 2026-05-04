import torch
import torchvision.transforms as transforms
from torchvision.models import resnet18, ResNet18_Weights
from PIL import Image
import numpy as np
import cv2
import base64

# تحميل الموديل (بدون تعديل fc)
model = resnet18(weights=ResNet18_Weights.DEFAULT)
model.eval()

# التحويل
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
])

features = None
gradients = None

# hooks
def forward_hook(module, input, output):
    global features
    features = output

def backward_hook(module, grad_input, grad_output):
    global gradients
    gradients = grad_output[0]

model.layer4.register_forward_hook(forward_hook)
model.layer4.register_full_backward_hook(backward_hook)

def generate_gradcam():
    weights = torch.mean(gradients, dim=(2, 3), keepdim=True)
    cam = torch.sum(weights * features, dim=1).squeeze()

    cam = torch.relu(cam).detach().numpy()

    if cam.max() != 0:
        cam /= cam.max()

    cam = cv2.resize(cam, (224, 224))
    return cam

def heatmap_to_base64(cam, image):
    cam = np.uint8(255 * cam)
    heatmap = cv2.applyColorMap(cam, cv2.COLORMAP_JET)

    image = np.array(image.resize((224, 224)))
    overlay = cv2.addWeighted(image, 0.6, heatmap, 0.4, 0)

    _, buffer = cv2.imencode('.jpg', overlay)
    return base64.b64encode(buffer).decode()

def predict_image(image: Image.Image):
    img = transform(image).unsqueeze(0)

    # forward
    output = model(img)

    # نحسب probability
    probs = torch.nn.functional.softmax(output, dim=1)
    prob = probs.max().item()

    # نحدد الكلاس
    class_idx = output.argmax()

    # backward صحيح
    model.zero_grad()
    output[0, class_idx].backward()

    cam = generate_gradcam()
    heatmap_base64 = heatmap_to_base64(cam, image)

    return prob, heatmap_base64
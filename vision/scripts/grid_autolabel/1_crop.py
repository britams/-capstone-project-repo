# 1단계: 원본 사진(4608x2592)에서 격자 부분만 잘라 1024x1024 로 (12/4 새벽, 서현 Claude CAP-AI-63)
# 학습 사진 자르기 상자: 1945,750,3475,2280. img_012(손가락) 제외. 입력 폴더 /mnt/user-data/uploads/train → crop/
from PIL import Image
import glob, os
box = (1945, 750, 3475, 2280)
os.makedirs('crop', exist_ok=True)
for f in sorted(glob.glob('/mnt/user-data/uploads/train/img_*.jpg')):
    b = os.path.basename(f)
    if b == 'img_012.jpg':
        continue
    Image.open(f).crop(box).resize((1024, 1024), Image.LANCZOS).save('crop/' + b, quality=92)

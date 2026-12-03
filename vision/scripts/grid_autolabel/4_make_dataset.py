# 4단계: YOLOv5(Roboflow 형식) zip 만들기 → VespAI_finetune.ipynb 가 그대로 읽음
# 네모가 크게 틀린 7장(034 050 058 071 079 094 096)은 뺌. 불빛만 바꾼 연속 묶음(056 이후 5장씩)은 같은 쪽으로 나눔.
import json, os, random, shutil
B = {int(k): v for k, v in json.load(open('boxes4.json')).items()}
drop = {34, 50, 58, 71, 79, 94, 96}
items = [n for n in sorted(B) if n not in drop and os.path.exists(f'crop/img_{n:03d}.jpg')]
grp = lambda n: n // 5 if n >= 56 else n
groups = sorted(set(grp(n) for n in items)); rng = random.Random(0); rng.shuffle(groups)
k = len(groups); val = set(groups[:int(k * .15)]); test = set(groups[int(k * .15):int(k * .25)])
for n in items:
    sp = 'valid' if grp(n) in val else 'test' if grp(n) in test else 'train'
    for d in ('images', 'labels'): os.makedirs(f'ds/{sp}/{d}', exist_ok=True)
    shutil.copy(f'crop/img_{n:03d}.jpg', f'ds/{sp}/images/img_{n:03d}.jpg')
    line = ''
    if B[n]:
        x0, y0, x1, y1 = B[n]; W = 1024
        line = f'0 {(x0+x1)/2/W:.5f} {(y0+y1)/2/W:.5f} {(x1-x0)/W:.5f} {(y1-y0)/W:.5f}\n'
    open(f'ds/{sp}/labels/img_{n:03d}.txt', 'w').write(line)
open('ds/data.yaml', 'w').write("train: ../train/images\nval: ../valid/images\ntest: ../test/images\nnc: 1\nnames: ['velutina']\n")
# 그다음: cd ds && zip -r ../hornet_grid_yolov5.zip .  → 구글 드라이브 hornet_finetune 에 넣고 노트북 '모두 실행'

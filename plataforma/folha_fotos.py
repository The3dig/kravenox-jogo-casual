# Junta fotos numa folha só: python3 folha_fotos.py SAIDA.jpg LARGURA colunas foto...
import sys; from PIL import Image
S, W, C, L = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]; A = [Image.open(f).convert('RGB') for f in L]; w = W // C; h = int(w * A[0].height / A[0].width); k = Image.new('RGB', (W, h * ((len(A) + C - 1) // C)))
for i, a in enumerate(A): k.paste(a.resize((w, h), 1), (i % C * w, i // C * h))
k.save(S, quality=86)

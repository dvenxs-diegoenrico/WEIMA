"""recorta.py brandbook.pdf : quita la linea blanca que deja el redondeo de pagina de Chromium y pone titulo al documento"""
import sys; from pypdf import PdfReader,PdfWriter
w=PdfWriter(clone_from=PdfReader(sys.argv[1]))
for p in w.pages:
    for b in (p.mediabox,p.cropbox,p.trimbox,p.bleedbox,p.artbox): t=float(p.mediabox.top); b.lower_left=(0,t-674.6 if t>674.7 else 0); b.upper_right=(1199.6,t)
w.add_metadata({'/Title':'WEIMA. Brandbook','/Author':'WEIMA'}); w.write(sys.argv[1]); print(len(w.pages),w.pages[0].mediabox)

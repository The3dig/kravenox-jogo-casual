import statistics as st, glob, sys
for c in (20,40,60):
    v={}
    for n in sys.argv[1:]:
        v[n]=sorted(int(l.split()[3]) for f in glob.glob(f'/tmp/kxd/ab2_{n}_{c}_*.txt') for l in open(f) if l.startswith('ABI'))
    print(f'cap {c}: '+' · '.join(f"{n}: mediana {st.median(x)/1e6:.2f} média {st.mean(x)/1e6:.2f} melhor {max(x)/1e6:.2f} mi ({len(x)})" for n,x in v.items() if x))

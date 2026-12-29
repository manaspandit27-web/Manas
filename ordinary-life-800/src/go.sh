# usage: go.sh film1 film2 film3   (four render workers, each claims free chunks)
cd "$(dirname "$0")"; . ../venv/bin/activate; mkdir -p ../log; export LP_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for w in 1 2 3 4; do (sleep $((w*3)); for f in "$@"; do python render.py $f >> ../log/$f.$w.log 2>&1; done) & done; wait

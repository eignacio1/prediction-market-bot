export VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=../../src
export E="$(python3 ../../scripts/data_store.py path exp_output/NBA_EVENTS)"

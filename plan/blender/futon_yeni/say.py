"""python say.py <id> <parça işlevi> t...: bir parçanın verilen anlardaki üçgen sayısı"""
import sys, importlib; sys.path.insert(0, '.')
from hava import Kare
M = importlib.import_module('j_' + sys.argv[1]); f = getattr(M, sys.argv[2])
for t in map(float, sys.argv[3:]): k = Kare(); f(k, t); print(t, len(k.al()[1]))

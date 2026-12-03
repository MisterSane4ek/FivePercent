import math
from pathlib import Path
import subprocess
import sys
import unittest
from fractions import Fraction
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from engine import calculate, benchmark

CASES=[('1/3','+','1/6','1/2'),('1','/','3','1/3'),('2/3','*','9/4','3/2'),('2','pow','-3','1/8'),('144','sqrt','0','12'),('-27','cbrt','0','-3'),('-32','root','5','-2'),('0','sin','0','0'),('0','cos','0','1'),('8','log2','0','3'),('1000','log10','0','3'),('81','log','3','4'),('5','fact','0','120'),('10','comb','3','120'),('10','perm','3','720'),('18','gcd','24','6'),('18','lcm','24','72'),('7','percent','200','14'),('-7','idiv','3','-2'),('-7','mod','3','2')]

class Science(unittest.TestCase):
    def test_science(self):
        for a,op,b,result in CASES:
            with self.subTest(op=op):self.assertTrue(math.isclose(float(calculate(a,op,b)),float(Fraction(result)),rel_tol=1e-12,abs_tol=1e-12))
    def test_exact(self):
        self.assertEqual(calculate('1/3','+','1/6'),Fraction(1,2))
        self.assertEqual(calculate('2','pow','100'),2**100)
        self.assertEqual(len(str(calculate('1','decimal-div','3')).split('.')[1]),80)
    def test_matrix(self):
        self.assertEqual(calculate('[[1,2],[3,4]]','matrix-mul','[[5,6],[7,8]]'),[[19,22],[43,50]])
        self.assertEqual(calculate('[[1,2],[3,4]]','det2'),-2)
        self.assertEqual(calculate('[[1,2]]','matrix-add','[[3,4]]'),[[4,6]])
    def test_invalid(self):
        for a,op,b in [('1','/','0'),('-1','sqrt','0'),('0','ln','0'),('2','root','0'),('-4','root','2'),('1001','fact','0'),('[[1,2]]','matrix-mul','[[1,2]]')]:
            with self.subTest(op=op),self.assertRaises((ValueError,ArithmeticError)):calculate(a,op,b)
    def test_benchmark(self):
        self.assertEqual(benchmark(1000),(3*(996*997//2+3)+7000)%1000003)
if __name__=='__main__':unittest.main(verbosity=2)

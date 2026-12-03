using FivePercent;
void Check(string a,string op,string b,string expected){var actual=MathEngine.Calculate(a,op,b);if(actual!=expected)throw new Exception($"{op}: {actual} != {expected}");}
Check("1/3","+","1/6","1/2");Check("2","pow","-3","1/8");Check("144","sqrt","0","12");Check("5","fact","0","120");Check("10","comb","3","120");Check("1 2;3 4","det2","","-2");Check("2","decimal-div","8","0.25");Check("100000000000000000000","*","2","200000000000000000000");
if(MathEngine.Benchmark(100000000,1,default)!=418753||MathEngine.Benchmark(100000000,4,default)!=418753)throw new Exception("Checksum");Console.WriteLine("Native core checks passed");

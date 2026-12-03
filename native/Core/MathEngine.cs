using System.Numerics;
using System.Globalization;
namespace FivePercent;
public readonly record struct Fraction {
 public BigInteger N {get;} public BigInteger D {get;}
 public Fraction(BigInteger n,BigInteger d){if(d==0)throw new DivideByZeroException();if(d<0){n=-n;d=-d;}var g=BigInteger.GreatestCommonDivisor(BigInteger.Abs(n),d);N=n/g;D=d/g;}
 public static Fraction Parse(string s){s=s.Trim().Replace(',','.');if(s.Length>2000)throw new FormatException();var p=s.Split('/');if(p.Length==2)return Parse(p[0])/Parse(p[1]);if(p.Length!=1)throw new FormatException();int sign=s.StartsWith('-')?-1:1;if(s.StartsWith('+')||s.StartsWith('-'))s=s[1..];var t=s.Split('.');if(t.Length>2||!t.Any(x=>x.Length>0)||t.Any(x=>x.Any(c=>c<'0'||c>'9')))throw new FormatException();return new(sign*BigInteger.Parse(string.Concat(t)),BigInteger.Pow(10,t.Length==2?t[1].Length:0));}
 public static Fraction operator +(Fraction a,Fraction b)=>new(a.N*b.D+b.N*a.D,a.D*b.D);
 public static Fraction operator -(Fraction a,Fraction b)=>new(a.N*b.D-b.N*a.D,a.D*b.D);
 public static Fraction operator *(Fraction a,Fraction b)=>new(a.N*b.N,a.D*b.D);
 public static Fraction operator /(Fraction a,Fraction b)=>new(a.N*b.D,a.D*b.N);
 public double Real()=> (double)N/(double)D;
 public BigInteger Integer()=>D==1?N:throw new ArgumentException("Integer required");
 public override string ToString()=>D==1?N.ToString():$"{N}/{D}";
}
public static class MathEngine {
 public static readonly string[] Ops=["+","-","*","/","frac","idiv","pow","sqrt","cbrt","root","sin","cos","tan","ln","log2","log10","log","abs","mod","gcd","lcm","fact","perm","comb","percent","exp","floor","ceil","matrix-add","matrix-mul","det2","decimal-div"];
 static int Count(Fraction f){var n=f.Integer();if(n<0||n>10000)throw new ArgumentException("Count 0..10000");return (int)n;}
 static Fraction[][] Matrix(string s){var m=s.Split(';').Select(r=>r.Split(' ',StringSplitOptions.RemoveEmptyEntries).Select(Fraction.Parse).ToArray()).ToArray();if(m.Length>20||m[0].Length==0||m[0].Length>20||m.Any(r=>r.Length!=m[0].Length))throw new ArgumentException("Matrix shape");return m;}
 static string MatrixCalc(string a,string op,string b){var x=Matrix(a);if(op=="det2"){if(x.Length!=2||x[0].Length!=2)throw new ArgumentException("2x2 required");return (x[0][0]*x[1][1]-x[0][1]*x[1][0]).ToString();}var y=Matrix(b);if(op=="matrix-add"&&(x.Length!=y.Length||x[0].Length!=y[0].Length)||op=="matrix-mul"&&x[0].Length!=y.Length)throw new ArgumentException("Matrix shape");return string.Join(";\n",Enumerable.Range(0,x.Length).Select(i=>string.Join("  ",Enumerable.Range(0,y[0].Length).Select(j=>op=="matrix-add"?x[i][j]+y[i][j]:Enumerable.Range(0,y.Length).Aggregate(new Fraction(0,1),(v,k)=>v+x[i][k]*y[k][j])))));}
 public static string Calculate(string a,string op,string b,bool exact=true){
  if(op.StartsWith("matrix-")||op=="det2")return MatrixCalc(a,op,b);
  var x=Fraction.Parse(a);var y=Fraction.Parse(new[]{"sqrt","cbrt","sin","cos","tan","ln","log2","log10","abs","fact","exp","floor","ceil"}.Contains(op)?"0":b);
  if(op is "fact" or "perm" or "comb"){int n=Count(x),k=op=="fact"?n:Count(y);if(k>n)return "0";BigInteger z=1;for(int i=0;i<k;i++){z*=n-i;if(op=="comb")z/=i+1;}return z.ToString();}
  if(op is "gcd" or "lcm"){var u=x.Integer();var v=y.Integer();var g=BigInteger.GreatestCommonDivisor(u,v);return (op=="gcd"?g:g==0?0:BigInteger.Abs(u/g*v)).ToString();}
  if(op=="idiv"){var q=x/y;return (q.N/q.D).ToString();}
  if(op=="decimal-div"){var q=x/y;var n=BigInteger.Abs(q.N);var whole=BigInteger.DivRem(n,q.D,out var rem);var sb=new System.Text.StringBuilder((q.N<0?"-":"")+whole);if(rem!=0){sb.Append('.');for(int i=0;i<80&&rem!=0;i++)sb.Append(BigInteger.DivRem(rem*10,q.D,out rem));}return sb.ToString();}
  if(op=="frac"||(exact&&(op is "+" or "-" or "*" or "/")))return (op switch{"+"=>x+y,"-"=>x-y,"*"=>x*y,_=>x/y}).ToString();
  if(exact&&op=="pow"&&y.D==1){if(BigInteger.Abs(y.N)>10000|| (long)Math.Max(x.N.GetByteCount(),x.D.GetByteCount())*Math.Abs((int)y.N)>250000)throw new ArgumentException("Exponent limit");int p=(int)y.N;var q=new Fraction(BigInteger.Pow(x.N,Math.Abs(p)),BigInteger.Pow(x.D,Math.Abs(p)));return (p<0?new Fraction(q.D,q.N):q).ToString();}
  double u1=x.Real(),v1=y.Real();if(!double.IsFinite(u1)||!double.IsFinite(v1))throw new ArithmeticException();
  double r=op switch{"+"=>u1+v1,"-"=>u1-v1,"*"=>u1*v1,"/"=>u1/v1,"pow"=>Math.Pow(u1,v1),"sqrt"=>Math.Sqrt(u1),"cbrt"=>Math.Cbrt(u1),"root"=>v1==0?double.NaN:u1<0?(v1%2==1||v1%2==-1?-Math.Pow(-u1,1/v1):double.NaN):Math.Pow(u1,1/v1),"sin"=>Math.Sin(u1),"cos"=>Math.Cos(u1),"tan"=>Math.Tan(u1),"ln"=>Math.Log(u1),"log2"=>Math.Log2(u1),"log10"=>Math.Log10(u1),"log"=>v1<=0||v1==1?double.NaN:Math.Log(u1,v1),"abs"=>Math.Abs(u1),"mod"=>((u1%v1)+v1)%v1,"percent"=>u1*v1/100,"exp"=>Math.Exp(u1),"floor"=>Math.Floor(u1),"ceil"=>Math.Ceiling(u1),_=>throw new ArgumentException("Operation")};if(!double.IsFinite(r))throw new ArithmeticException();return r.ToString("G17",CultureInfo.InvariantCulture);
 }
 public static long Benchmark(int n,int workers,CancellationToken token){if(n<1||n>1000000000||workers<1||workers>64)throw new ArgumentException();long total=0;Parallel.For(0,workers,new ParallelOptions{CancellationToken=token,MaxDegreeOfParallelism=workers},w=>{int start=(int)((long)n*w/workers),end=(int)((long)n*(w+1)/workers),acc=0;for(int i=start;i<end;i++){if((i&65535)==0)token.ThrowIfCancellationRequested();acc=(acc+(i%997)*3+7)%1000003;}Interlocked.Add(ref total,acc);});return total%1000003;}
}

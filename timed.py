"""Execute each experiment as a fresh process and log wall time and peak RSS."""
import subprocess,resource,sys,time
start=time.perf_counter()
subprocess.run([sys.executable,*sys.argv[1:]],check=True)
m=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
print('%s %.2f s %.2f MiB'%(sys.argv[1],time.perf_counter()-start,m/(1048576 if sys.platform=='darwin' else 1024)),flush=True)

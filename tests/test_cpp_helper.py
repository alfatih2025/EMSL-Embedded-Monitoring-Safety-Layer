import shutil,subprocess,tempfile,unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
class CppHelperTests(unittest.TestCase):
    def test_shared_bounded_helper_matches_protocol_contract(self):
        compiler=shutil.which("g++") or shutil.which("clang++")
        if not compiler:self.skipTest("no host C++ compiler available")
        with tempfile.TemporaryDirectory(prefix="emsl-cpp-") as d:
            out=Path(d)/"test-bounded"
            subprocess.run([compiler,"-std=c++11","-Wall","-Wextra","-Werror","-Ifirmware/common","tests/cpp/test_bounded.cpp","-o",str(out)],cwd=ROOT,check=True,capture_output=True,text=True)
            subprocess.run([str(out)],check=True,capture_output=True,text=True)

if __name__=="__main__":unittest.main()

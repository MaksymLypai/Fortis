"""
Finds out whether the installed llama.cpp build can really run on this machine.

Importing llama_cpp is not enough evidence. Some prebuilt wheels import and even
list the GPU, then crash with an illegal instruction because they were compiled
for AVX-512 and the CPU does not have it.

    python -m engine.runtime_check

prints "gpu" or "cpu" and exits 0 when the build is usable, otherwise exits 1.
Run it as a separate process: an incompatible build can kill the interpreter.
"""
import ctypes
import glob
import os
import platform
import sys
import sysconfig

_registered = False
_dll_handles = []  # keep references alive or Windows drops the directories


def register_cuda_libraries() -> None:
    """Makes the pip-installed NVIDIA runtime DLLs visible to llama_cpp, so
    users do not have to install the full CUDA toolkit. Windows only."""
    global _registered
    if _registered or sys.platform != "win32":
        return
    _registered = True
    root = os.path.join(sysconfig.get_paths()["purelib"], "nvidia")
    dlls = glob.glob(os.path.join(root, "**", "*.dll"), recursive=True)
    for folder in sorted({os.path.dirname(p) for p in dlls}):
        _dll_handles.append(os.add_dll_directory(folder))
        os.environ["PATH"] = folder + os.pathsep + os.environ.get("PATH", "")


def cpu_has_avx512() -> bool:
    if sys.platform == "win32":
        PF_AVX512F_INSTRUCTIONS_AVAILABLE = 41
        return bool(ctypes.windll.kernel32.IsProcessorFeaturePresent(PF_AVX512F_INSTRUCTIONS_AVAILABLE))
    if platform.system() == "Linux":
        try:
            with open("/proc/cpuinfo") as f:
                return "avx512f" in f.read()
        except OSError:
            return False
    return False


def incompatibility(system_info: str, has_avx512: bool) -> str:
    """Reason the build cannot run on this CPU, or an empty string."""
    if "AVX512 = 1" in system_info and not has_avx512:
        return "this build needs AVX-512, which this CPU does not support"
    return ""


def main() -> int:
    register_cuda_libraries()
    try:
        import llama_cpp
        gpu = bool(llama_cpp.llama_supports_gpu_offload())
        info = llama_cpp.llama_print_system_info().decode(errors="replace")
    except Exception as e:
        print(f"unusable: {type(e).__name__}: {e}", file=sys.stderr)
        return 1
    problem = incompatibility(info, cpu_has_avx512())
    if problem:
        print(f"unusable: {problem}", file=sys.stderr)
        return 1
    print("gpu" if gpu else "cpu")
    return 0


if __name__ == "__main__":
    sys.exit(main())

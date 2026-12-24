"""Katalog AI wbudowanego (nowe w 2.4): przypięte wydanie silnika llama.cpp i modele GGUF. Tylko dane, bez sieci
i bez zależności (używa go też app/perf.py i instalator).

Zmiana wersji silnika: TAG + rozmiary i sumy SHA-256 (policz z pobranych plików). Modele są przypięte do rewizji
repozytorium na Hugging Face – autorzy podmieniają pliki pod tą samą nazwą (Bielik 4.5B w listopadzie 2026)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

# --------------------------------------------------------------------------------------------- silnik (llama-server)
VERSION = "v1.2.0"          # stabilne wydanie llama.cpp z 16.12.2026; pliki binarne leżą pod tagiem kompilacji:
TAG = "b13368"
_REL = f"https://github.com/ggml-org/llama.cpp/releases/download/{TAG}/"


@dataclass(frozen=True)
class File:
    name: str               # nazwa pliku na dysku (tylko ASCII)
    url: str
    size: int               # bajty; exact=False = przybliżony (dokładny podaje serwer przy pobieraniu)
    sha256: str = ""        # "" = sumę podaje Hugging Face w nagłówku odpowiedzi (zob. download.py)
    exact: bool = True


def _asset(name: str, size: int, sha: str) -> File:
    return File(name, _REL + name, size, sha)


@dataclass(frozen=True)
class Engine:
    variant: str
    files: tuple[File, ...]
    unpacked: int           # bajty po rozpakowaniu

    @property
    def size(self) -> int:
        return sum(f.size for f in self.files)

    @property
    def folder(self) -> str:
        return f"{TAG}-{self.variant}"


# rozmiary i sumy policzone z plików pobranych z GitHuba 24.12.2026
ENGINES = {e.variant: e for e in (
    Engine("cuda13", (      # karty NVIDIA od GTX 16 / RTX 20, sterownik 580+
        _asset(f"llama-{TAG}-bin-win-cuda-13.5-x64.zip", 229711961,
               "587ec596e095bfdfa796197e47a8cd7116e580bf654d853f46fa5dd6e4efe70e"),
        _asset("cudart-llama-bin-win-cuda-13.5-x64.zip", 426314199,
               "c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba")), 845203565),
    Engine("cuda12", (      # starsze karty NVIDIA albo sterownik 525–579
        _asset(f"llama-{TAG}-bin-win-cuda-12.4-x64.zip", 389543210,
               "3295675782a69300436556f588fc56c3bd09200c6c9a259aca1114c0bcd56654"),
        _asset("cudart-llama-bin-win-cuda-12.4-x64.zip", 391443627,
               "8c79a9b226de4b3cacfd1f83d24f962d0773be79f1e7b75c6af4ded7e32ae1d6")), 1442369309),
    Engine("vulkan", (_asset(f"llama-{TAG}-bin-win-vulkan-x64.zip", 30696248,
                             "77549767d85ad0fa04d8c5823394baad7b24ee032e2f444b065c65d51e125a07"),), 79745821),
    Engine("cpu", (_asset(f"llama-{TAG}-bin-win-cpu-x64.zip", 27446602,
                          "6ddc1b22f4d41c191097cb1474e6ccc64d76f006c2b178cb04c61e64cddc103f"),), 71961885),
    Engine("metal", (_asset(f"llama-{TAG}-bin-macos-arm64.tar.gz", 17629551,
                            "615d610946ca893197d29d6fe4fced29db4a65aafc06c6883617902cdf8b066c"),), 45629286),
    Engine("linux", (_asset(f"llama-{TAG}-bin-ubuntu-x64.tar.gz", 24501903,        # tylko do testów
                            "20bc773e5520fd593df1cd7f51d9845f4b7e565296fbda940db739727358ba83"),), 62608406),
)}

# ------------------------------------------------------------------------------------------------------ modele (GGUF)
_HF = "https://huggingface.co/{repo}/resolve/{rev}/{name}"


@dataclass(frozen=True)
class Model:
    key: str                # nazwa w ustawieniach (builtin_model…) i w list_models()
    title: str              # dla użytkownika
    file: File
    max_ctx: int
    license: str
    page: str
    mmproj: Optional[File] = None       # koder obrazu (tylko modele widzące obrazy)

    @property
    def files(self) -> tuple[File, ...]:
        return (self.file, self.mmproj) if self.mmproj else (self.file,)

    @property
    def size(self) -> int:
        return sum(f.size for f in self.files)


def _hf(repo: str, rev: str, name: str, size: int, sha: str = "", exact: bool = False) -> File:
    return File(name, _HF.format(repo=repo, rev=rev, name=name), size, sha, exact)


BIELIK_11 = "bielik-11b-v3.0-instruct-q4_k_m"
BIELIK_45 = "bielik-4.5b-v3.0-instruct-q8_0"
QWEN_VL8 = "qwen3-vl-8b-instruct-q4_k_m"
QWEN_VL4 = "qwen3-vl-4b-instruct-q4_k_m"

_R11, _R45 = "speakleash/Bielik-11B-v3.0-Instruct-GGUF", "speakleash/Bielik-4.5B-v3.0-Instruct-GGUF"
_Q8, _Q4 = "Qwen/Qwen3-VL-8B-Instruct-GGUF", "Qwen/Qwen3-VL-4B-Instruct-GGUF"
_Q8_REV, _Q4_REV = "00e7d63528e65d7b64e80e1293a8360b4af6a594", "bdc46888d3da9c4578c765ca9eb9f5a385a64e6c"

MODELS = {m.key: m for m in (
    Model(BIELIK_11, "Bielik 11B v3",
          _hf(_R11, "8debc893e4e915b2ecd570f6128cbe55efafad05", "Bielik-11B-v3.0-Instruct.Q4_K_M.gguf", 6_720_000_000),
          32768, "Apache 2.0", f"https://huggingface.co/{_R11}"),
    # rewizja z 19.11.2026: poprawione dane tokenizera
    Model(BIELIK_45, "Bielik 4.5B v3",
          _hf(_R45, "a1b7791d16a0466600eaac625654260b57321229", "Bielik-4.5B-v3.0-Instruct.Q8_0.gguf", 5061215424,
              "77eafc61197b394566939c7963c66861bb284eec6b183c56f5e531116b724aa6", exact=True),
          32768, "Apache 2.0", f"https://huggingface.co/{_R45}"),
    Model(QWEN_VL8, "Qwen3-VL 8B",
          _hf(_Q8, _Q8_REV, "Qwen3VL-8B-Instruct-Q4_K_M.gguf", 5_030_000_000),
          32768, "Apache 2.0", f"https://huggingface.co/{_Q8}",
          _hf(_Q8, _Q8_REV, "mmproj-Qwen3VL-8B-Instruct-Q8_0.gguf", 752_000_000)),
    Model(QWEN_VL4, "Qwen3-VL 4B",
          _hf(_Q4, _Q4_REV, "Qwen3VL-4B-Instruct-Q4_K_M.gguf", 2_500_000_000),
          32768, "Apache 2.0", f"https://huggingface.co/{_Q4}",
          _hf(_Q4, _Q4_REV, "mmproj-Qwen3VL-4B-Instruct-Q8_0.gguf", 454_000_000)),
)}

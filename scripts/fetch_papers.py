"""Download mandatory papers (legally open-access only), write papers/manifest.csv and fetch_report.csv.
PDFs are gitignored. Anything not retrieved stays status=UNVERIFIED."""
import csv, hashlib, pathlib, sys, urllib.request
ROOT = pathlib.Path(__file__).resolve().parents[1]
PAPERS = [
 ("finqa", "FinQA", "https://finqasite.github.io/", "https://arxiv.org/pdf/2109.00122"),
 ("tatqa", "TAT-QA", "https://aclanthology.org/2021.acl-long.254/", "https://aclanthology.org/2021.acl-long.254.pdf"),
 ("antbench", "AnTBench", "https://aclanthology.org/2026.findings-emnlp.1039/", "https://aclanthology.org/2026.findings-emnlp.1039.pdf"),
 ("finverbench", "FinVerBench", "https://arxiv.org/abs/2605.29586", "https://arxiv.org/pdf/2605.29586"),
 ("questbench", "QuestBench", "https://arxiv.org/abs/2503.22674", "https://arxiv.org/pdf/2503.22674"),
 ("pyramathbench", "PyraMathBench", "https://aclanthology.org/2026.findings-acl.1869/", "https://aclanthology.org/2026.findings-acl.1869.pdf"),
 ("text_and_math", "Disentangling Text and Math", "https://aclanthology.org/2025.findings-acl.656/", "https://aclanthology.org/2025.findings-acl.656.pdf"),
]
# UNVERIFIED until resolved: AbstentionBench (NeurIPS 2025 D&B) official URL not supplied; add after search.
def main():
    pdf = ROOT/"papers"/"pdf"; pdf.mkdir(parents=True, exist_ok=True)
    man, rep = [], []
    for key, title, url, pdfurl in PAPERS:
        dest = pdf/f"{key}.pdf"; status, note, sha = "UNVERIFIED", "", ""
        try:
            if not dest.exists():
                req = urllib.request.Request(pdfurl, headers={"User-Agent": "research-fetch/0.1"})
                data = urllib.request.urlopen(req, timeout=60).read()
                if not data.startswith(b"%PDF"): raise ValueError("not a PDF")
                dest.write_bytes(data)
            sha = hashlib.sha256(dest.read_bytes()).hexdigest()[:16]; status = "FULLTEXT_DOWNLOADED"
        except Exception as e:
            note = f"{type(e).__name__}: {e}"
        man.append([key, title, url, pdfurl, status, sha])
        rep.append([key, status, dest.stat().st_size if dest.exists() else 0, note])
        print(key, status, note)
    for name, hdr, rows in [("manifest.csv", ["key","title","url","pdf_url","status","sha256_16"], man),
                            ("fetch_report.csv", ["key","status","bytes","note"], rep)]:
        with open(ROOT/"papers"/name, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(hdr); w.writerows(rows)
if __name__ == "__main__": main()

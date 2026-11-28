"""CLI script to run N.O.I.R. Zero-Paid AI APIs & Portability Audit."""

import sys
from pathlib import Path
from noir.core.compliance import ZeroPaidAuditor

def main():
    root = Path(__file__).parent.parent
    auditor = ZeroPaidAuditor(repo_root=root)
    result = auditor.audit()

    print("==================================================")
    print("N.O.I.R. ZERO-PAID AI APIS & SECURITY AUDIT")
    print("==================================================")
    print(f"Scanned Files: {result['scanned_files']}")
    print(f"Policy Status: {'COMPLIANT' if result['compliant'] else 'NON-COMPLIANT'}")
    print(f"Violations:    {result['violations_count']}")
    print("--------------------------------------------------")

    if not result["compliant"]:
        print("\nVIOLATIONS FOUND:")
        for v in result["violations"]:
            print(f"  • [{v['file']}] {v['rule']}: '{v['matched_snippet']}'")
        sys.exit(1)
    else:
        print("ALL CHECKS PASSED: Zero paid AI APIs or commercial keys detected.")
        print("System ownership: 100% First-Party & Sovereign.")
        sys.exit(0)

if __name__ == "__main__":
    main()

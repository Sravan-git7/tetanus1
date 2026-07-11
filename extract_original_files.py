import json
import re
import os

log_path = r"C:\Users\srava\.gemini\antigravity-ide\brain\5fd09ff4-ab52-428e-bd88-6aa4e075a2ca\.system_generated\logs\transcript.jsonl"

files_to_find = {
    "Customers.jsx": None,
    "Analytics.jsx": None,
    "NetworkGraph.jsx": None,
    "Inventory.jsx": None,
    "Orders.jsx": None,
    "Warehouses.jsx": None,
    "BundleRequests.jsx": None
}

with open(log_path, "r", encoding="utf-8") as f:
    for line in f:
        try:
            data = json.loads(line)
            # Look for step where we viewed this file or tool output containing it
            if "content" in data:
                content = data["content"]
                if "File Path:" in content and "Original Code" not in content:
                    for fname in files_to_find:
                        if fname in content and files_to_find[fname] is None:
                            # Extract lines
                            lines = []
                            for l in content.split("\n"):
                                m = re.match(r"^\s*\d+:\s(.*)", l)
                                if m:
                                    lines.append(m.group(1))
                                elif l.strip() == "":
                                    # Keep empty lines if inside code block
                                    if lines:
                                        lines.append("")
                            if lines:
                                files_to_find[fname] = "\n".join(lines)
                                print(f"Found original content for {fname} ({len(lines)} lines)")
        except Exception as e:
            pass

# Write the original contents back
for fname, content in files_to_find.items():
    if content:
        out_path = f"d:\\tetanus\\frontend\\frontend\\src\\pages\\seller\\{fname}"
        with open(out_path, "w", encoding="utf-8") as out_f:
            out_f.write(content)
        print(f"Restored {fname} to {out_path}")
    else:
        print(f"Could not find original content for {fname}")

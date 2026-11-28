import re
import xml.etree.ElementTree as ET
from pathlib import Path

main_dir = Path("apps/mobile/android/app/src/main")
res_dir = main_dir / "res"
errors = []

for p in sorted(res_dir.rglob("*")):
    if p.is_file():
        rel = p.relative_to(res_dir)
        stem = p.name.split(".")[0]
        if not re.match(r"^[a-z0-9_]+$", stem):
            errors.append(f"Invalid filename: {rel}")
        if p.suffix.lower() == ".xml":
            try:
                ET.parse(p)
            except Exception as e:
                errors.append(f"XML error in {rel}: {e}")

manifest_txt = (main_dir / "AndroidManifest.xml").read_text(encoding="utf-8")
ET.parse(main_dir / "AndroidManifest.xml")

for ref_type, ref_name in re.findall(r"@(mipmap|string|style)/([A-Za-z0-9_.]+)", manifest_txt):
    if ref_type == "mipmap":
        found = any(
            (res_dir / d / f"{ref_name}.png").exists()
            for d in ["mipmap-mdpi", "mipmap-hdpi", "mipmap-xhdpi", "mipmap-xxhdpi", "mipmap-xxxhdpi"]
        )
        if not found:
            errors.append(f"Missing @mipmap/{ref_name}")
    elif ref_type == "string":
        strings_xml = (res_dir / "values" / "strings.xml").read_text(encoding="utf-8")
        if f'name="{ref_name}"' not in strings_xml:
            errors.append(f"Missing @string/{ref_name}")
    elif ref_type == "style":
        styles_xml = (res_dir / "values" / "styles.xml").read_text(encoding="utf-8")
        if f'name="{ref_name}"' not in styles_xml:
            errors.append(f"Missing @style/{ref_name}")

print("Validation errors:", errors)
assert not errors, errors
print("ALL ANDROID RESOURCES VALIDATED SUCCESSFULLY")

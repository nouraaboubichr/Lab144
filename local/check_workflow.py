"""Static local checks only: this is not a GitHub Actions runner."""
from pathlib import Path
import yaml
from xml.etree import ElementTree as ET
root = Path(__file__).resolve().parents[1]
workflow = yaml.load((root/".github/workflows/ci-cd.yml").read_text(), Loader=yaml.BaseLoader)
jobs = workflow["jobs"]
assert list(jobs) == ["build", "sonarqube", "docker-build", "push"]
assert jobs["sonarqube"]["needs"] == "build"
assert jobs["docker-build"]["needs"] == ["build", "sonarqube"]
assert jobs["push"]["needs"] == "docker-build"
assert "refs/heads/main" in jobs["push"]["if"]
assert "sonar.qualitygate.wait=true" in str(jobs["sonarqube"])
assert "docker save" in str(jobs["docker-build"]) and "docker load" in str(jobs["push"])
ET.parse(root/"pom.xml")
print("PASS: workflow YAML and pom.xml parse")
print("PASS: build -> sonarqube -> docker-build -> push")
print("PASS: Quality Gate wait required")
print("PASS: push only on main (push/manual)")
print("PASS: same image transferred with docker save/load")

def evaluate(failed=None, branch="main"):
    status={}
    for name, job in jobs.items():
        needs=job.get("needs", [])
        if isinstance(needs, str): needs=[needs]
        if any(status[n]!="SUCCESS" for n in needs) or (name=="push" and branch!="main"):
            status[name]="SKIPPED"
        else:
            status[name]="FAILURE" if failed==name else "SUCCESS"
    return status

print("\nSIMULATION LOCALE DES DEPENDANCES (pas une execution GitHub)")
for label,failed,branch in [("Main OK",None,"main"),("Tests failed","build","main"),("Gate failed","sonarqube","main"),("Develop OK",None,"develop")]:
    status=evaluate(failed,branch)
    if failed or branch!="main": assert status["push"]=="SKIPPED"
    else: assert status["push"]=="SUCCESS"
    print(label+":")
    print("  "+" | ".join(k+"="+v for k,v in status.items()))

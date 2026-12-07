"""Print the narration of a scene file as Markdown (every self.say("...") line, grouped by scene).

    python toolkit/export_script.py videos/01_jpeg/scene.py > videos/01_jpeg/script.md
"""
import ast
import sys


def lines(path):
    tree = ast.parse(open(path).read())
    for cls in [n for n in tree.body if isinstance(n, ast.ClassDef)]:
        said = []
        for node in ast.walk(cls):
            if (isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "say" and node.args):
                arg = node.args[0]
                if isinstance(arg, ast.Constant):
                    said.append((node.lineno, arg.value))
                elif isinstance(arg, ast.JoinedStr):  # f-string: keep the literal parts
                    said.append((node.lineno, "".join(v.value if isinstance(v, ast.Constant) else "{…}"
                                                      for v in arg.values)))
        if said:
            yield cls.name, [t for _, t in sorted(said)]


if __name__ == "__main__":
    path = sys.argv[1]
    print(f"# Narration script\n\n_Generated from `{path.split('/')[-1]}` by toolkit/export_script.py — edit the scene file, not this._\n")
    total = 0
    for name, said in lines(path):
        print(f"## {name}\n")
        for t in said:
            print(" ".join(t.split()) + "\n")
            total += len(t.split())
    print(f"---\n{total} words ≈ {total / 150:.1f} min at 150 wpm")

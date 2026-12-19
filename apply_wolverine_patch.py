import io
import os
import sys

OLD = '''\tconst std::pair<int, const char*> languages[] = {{1, "English (US)"}, {18, "English (UK)"}, {2, "French"}, {3, "Spanish"},
\t                                                 {4, "German"},       {5, "Italian"},       {6, "Dutch"},  {7, "Portuguese"},
\t                                                 {0, "Japanese"}};'''

NEW = '''\tconst std::pair<int, const char*> languages[] = {{1, "English (US)"},  {18, "English (UK)"}, {2, "French"}, {3, "Spanish"},
\t                                                 {4, "German"},        {5, "Italian"},       {6, "Dutch"},  {7, "Portuguese"},
\t                                                 {0, "Japanese"},      {10, "Chinese (Traditional)"},
\t                                                 {11, "Chinese (Simplified)"}};'''


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "senaxx"
    path = os.path.join(root, "src", "wolverine_launcher", "wolverineLauncher.cpp")
    with io.open(path, "r", encoding="utf-8-sig", newline="") as f:
        text = f.read().replace("\r\n", "\n")
    if NEW in text:
        print("already patched")
        return
    if OLD not in text:
        raise SystemExit("language list not found in %s" % path)
    text = text.replace(OLD, NEW, 1)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("patched", path)


if __name__ == "__main__":
    main()

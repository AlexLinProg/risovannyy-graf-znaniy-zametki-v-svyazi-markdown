import argparse
import json
from pathlib import Path

from notes import analyze, scan


def render(data):
    template = Path(__file__).with_name("map.html.in").read_text(encoding="utf8")
    return template.replace("__DATA__", json.dumps(data).replace("<", "\\u003c"))


def main():
    parser = argparse.ArgumentParser(description="Карта Markdown-заметок")
    parser.add_argument("folder", type=Path)
    parser.add_argument("-o", type=Path, default=Path("map.html"))
    args = parser.parse_args()
    if args.o.suffix.lower() != ".html":
        parser.error("Укажите выходной файл .html")
    try:
        data = analyze(scan(args.folder))
        with args.o.open("x", encoding="utf8") as output:
            output.write(render(data))
    except FileExistsError:
        parser.error("Файл уже существует. Выберите другое имя через -o")
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    print(f"{args.o} | Заметок {len(data['nodes'])}, связей {len(data['edges'])}")


if __name__ == "__main__":
    main()

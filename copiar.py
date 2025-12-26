import os

DEFAULT_IGNORED_DIRS = {
    ".venv",
    "venv",
    "__pycache__",
    ".git",
    ".idea",
    ".vscode",
    ".pytest_cache",
    ".mypy_cache",
    ".tox",
    "node_modules"
}


def merge_folder_to_single_file(
    base_folder: str,
    output_file: str,
    extensions: tuple = None,
    ignored_dirs: set = None,
    ignore_binary: bool = True
):
    """
    Percorre uma pasta e salva todos os arquivos em um único arquivo texto.

    :param base_folder: Pasta raiz
    :param output_file: Arquivo final
    :param extensions: Extensões permitidas (None = todas)
    :param ignored_dirs: Pastas a ignorar
    :param ignore_binary: Ignorar arquivos binários
    """

    ignored_dirs = ignored_dirs or DEFAULT_IGNORED_DIRS

    with open(output_file, "w", encoding="utf-8") as out:
        for root, dirs, files in os.walk(base_folder):
            # Remove diretórios ignorados da recursão
            dirs[:] = [d for d in dirs if d not in ignored_dirs]

            for file in files:
                file_path = os.path.join(root, file)
                relative_path = os.path.relpath(file_path, base_folder)

                if extensions and not file.lower().endswith(extensions):
                    continue

                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()
                except UnicodeDecodeError:
                    if ignore_binary:
                        continue
                    content = "<BINARY FILE - NOT DISPLAYED>"

                out.write("===== FILE START =====\n")
                out.write(f"PATH: {relative_path}\n")
                out.write(f"FILENAME: {file}\n")
                out.write("----- CONTENT -----\n")
                out.write(content)
                out.write("\n===== FILE END =====\n\n")

    print(f"Arquivo gerado com sucesso: {output_file}")



def main():
    merge_folder_to_single_file(
    base_folder=f"{os.getcwd()}/PROJETOS/_EM_ANDAMENTO/Sombras_em_Silêncio_d8fc39e8",
    output_file="codigo_documentado.txt",
    extensions=(".py", ".md", ".txt", ".yaml", ".yml", ".log", ".json")
)
    
if __name__ == "__main__":
    main()
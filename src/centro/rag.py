import sys
from pathlib import Path

from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings


def trocear(carpeta: str = "docs_protocolos") -> list[tuple[str, str]]:
    """Un fragmento por apartado '## ', con su fuente."""
    trozos = []
    for f in sorted(Path(carpeta).glob("*.md")):
        for parte in f.read_text(encoding="utf-8").split("\n## ")[1:]:
            seccion = parte.splitlines()[0]
            trozos.append((f"{f.name} > {seccion}", parte))
    return trozos


def _almacen() -> Chroma:
    return Chroma(collection_name="protocolos", persist_directory="data/chroma",
                  embedding_function=OllamaEmbeddings(model="bge-m3"))


def indexar() -> int:
    fuentes, textos = zip(*trocear())
    _almacen().add_texts(list(textos), ids=list(fuentes),
                         metadatas=[{"fuente": f} for f in fuentes])
    return len(textos)


def buscar(pregunta: str, k: int = 2) -> list[dict]:
    return [{"fuente": d.metadata["fuente"], "texto": d.page_content}
            for d in _almacen().similarity_search(pregunta, k=k)]


if __name__ == "__main__":
    print(indexar(), "fragmentos indexados")
    for r in buscar(" ".join(sys.argv[1:]) or "varios trenes retrasados en una estación"):
        print(r["fuente"])

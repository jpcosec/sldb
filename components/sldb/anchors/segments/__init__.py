"""Document segments: the boundary types for a document seen as editable spans."""

from importlib import import_module

# Reexportes perezosos (PEP 562): importar un submodulo de este paquete no arrastra
# los demas, asi un proceso que entra por un brick no cierra ciclos sobre modulos a
# medio inicializar (la fachada sldb.api si los carga, en su orden).

_EXPORTS = {
    
    "build_document_segments": ("sldb.anchors.segments.build_document_segments", "build_document_segments"), 
    "build_extraction_segments": ("sldb.anchors.segments.build_extraction_segments", "build_extraction_segments"), 
    "CompositionPiece": ("sldb.anchors.segments.composition_piece", "CompositionPiece"), 
    "CompositionSpec": ("sldb.anchors.segments.composition_spec", "CompositionSpec"), 
    "DocumentSegments": ("sldb.anchors.segments.document_segments", "DocumentSegments"), 
    "extract_markdown_segments": ("sldb.anchors.segments.extract_markdown_segments", "extract_markdown_segments"), 
    "ExtractedField": ("sldb.anchors.segments.extracted_field", "ExtractedField"), 
    "ExtractionSegments": ("sldb.anchors.segments.extraction_segments", "ExtractionSegments"), 
    "FieldRefResolver": ("sldb.anchors.segments.field_ref_resolver", "FieldRefResolver"), 
    "FieldSegment": ("sldb.anchors.segments.field_segment", "FieldSegment"), 
    "LiteralSegment": ("sldb.anchors.segments.literal_segment", "LiteralSegment"), 
    "Segment": ("sldb.anchors.segments.segment", "Segment"), 
    "SourceRef": ("sldb.anchors.segments.source_ref", "SourceRef"), 
    "TextRange": ("sldb.anchors.segments.text_range", "TextRange"), 
}
__all__ = ['CompositionPiece', 'CompositionSpec', 'DocumentSegments', 'ExtractedField', 'ExtractionSegments', 'FieldRefResolver', 'FieldSegment', 'LiteralSegment', 'Segment', 'SourceRef', 'TextRange', 'build_document_segments', 'build_extraction_segments', 'extract_markdown_segments']


def __getattr__(name: str):
    found = _EXPORTS.get(name)
    if found is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    module, attr = found
    value = getattr(import_module(module), attr, None)
    if value is None:
        value = getattr(import_module(f"{module}.{attr}"), attr)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted([*globals(), *__all__])

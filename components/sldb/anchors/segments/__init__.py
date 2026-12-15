"""Document segments: the boundary types for a document seen as editable spans."""

from sldb.anchors.segments.build_document_segments import build_document_segments
from sldb.anchors.segments.build_extraction_segments import build_extraction_segments
from sldb.anchors.segments.composition_piece import CompositionPiece
from sldb.anchors.segments.composition_spec import CompositionSpec
from sldb.anchors.segments.document_segments import DocumentSegments
from sldb.anchors.segments.extract_markdown_segments import extract_markdown_segments
from sldb.anchors.segments.extracted_field import ExtractedField
from sldb.anchors.segments.extraction_segments import ExtractionSegments
from sldb.anchors.segments.field_ref_resolver import FieldRefResolver
from sldb.anchors.segments.field_segment import FieldSegment
from sldb.anchors.segments.literal_segment import LiteralSegment
from sldb.anchors.segments.segment import Segment
from sldb.anchors.segments.source_ref import SourceRef
from sldb.anchors.segments.text_range import TextRange

__all__ = [
    "CompositionPiece", "CompositionSpec", "DocumentSegments", "ExtractedField",
    "ExtractionSegments", "FieldRefResolver", "FieldSegment", "LiteralSegment", "Segment", "SourceRef",
    "TextRange", "build_document_segments", "build_extraction_segments",
    "extract_markdown_segments",
]

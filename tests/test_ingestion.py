"""Tests for ingestion module"""

import pytest
from src.ingestion.pdf_processor import PDFProcessor
from src.models.schemas import StandardizedInput, InputSource


def test_pdf_processor_initialization():
    """Test PDF processor initialization"""
    processor = PDFProcessor()
    assert processor is not None


def test_standardized_input():
    """Test StandardizedInput model"""
    input_data = StandardizedInput(
        case_id="test_001",
        source=InputSource.API,
        input_data={"test": "data"},
        metadata={}
    )
    assert input_data.case_id == "test_001"
    assert input_data.source == InputSource.API


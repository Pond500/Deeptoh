"""
Docling Parser Wrapper for DeepTutor
Alternative to MinerU with better ARM support
"""
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
import asyncio

logger = logging.getLogger(__name__)


class DoclingParser:
    """Parser using Docling for document processing"""
    
    def __init__(self):
        """Initialize Docling converter"""
        try:
            from docling.document_converter import DocumentConverter
            from docling.datamodel.base_models import InputFormat
            from docling.datamodel.pipeline_options import PdfPipelineOptions
            
            # Configure pipeline for optimal performance
            pipeline_options = PdfPipelineOptions()
            pipeline_options.do_ocr = True  # Enable OCR for scanned PDFs
            pipeline_options.do_table_structure = True  # Extract tables
            
            self.converter = DocumentConverter(
                format_options={
                    InputFormat.PDF: pipeline_options,
                }
            )
            logger.info("✓ Docling parser initialized successfully")
            
        except ImportError as e:
            logger.error(f"Failed to import Docling: {e}")
            raise ImportError(
                "Docling not installed. Install with: pip install docling docling-core"
            )
    
    def parse(
        self,
        file_path: str,
        output_dir: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Parse document and extract content
        
        Args:
            file_path: Path to document file
            output_dir: Directory to save extracted content
            
        Returns:
            List of content chunks with metadata
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        logger.info(f"📄 Parsing document: {file_path.name}")
        
        try:
            # Convert document
            result = self.converter.convert(str(file_path))
            
            # Extract content chunks
            content_list = []
            
            # Process document structure using iterate_items()
            for item, level in result.document.iterate_items():
                # Get label from item
                label = item.label if hasattr(item, 'label') else 'unknown'
                label_str = label.value if hasattr(label, 'value') else str(label)
                
                # Get text content
                text = getattr(item, 'text', '')
                if not text:
                    continue
                
                # Get page number safely
                page_num = 0
                if hasattr(item, "prov") and item.prov:
                    page_num = item.prov[0].get("page", 0)
                
                chunk = {
                    "type": label_str,  # heading, paragraph, table, etc.
                    "text": text,
                    "level": level,
                    "page": page_num,
                    "metadata": {
                        "source": file_path.name,
                        "element_id": getattr(item, "self_ref", None),
                    }
                }
                
                # Handle tables
                if label_str == "table" and hasattr(item, "data"):
                    chunk["table_data"] = item.data
                
                content_list.append(chunk)
            
            # Save images if output_dir provided
            if output_dir and hasattr(result.document, "pictures"):
                output_dir = Path(output_dir)
                output_dir.mkdir(parents=True, exist_ok=True)
                
                # Extract and save images
                for idx, picture in enumerate(result.document.pictures):
                    try:
                        image_path = output_dir / f"image_{idx}.png"
                        if hasattr(picture, "pil_image") and picture.pil_image:
                            picture.pil_image.save(str(image_path))
                            
                            # Get page number safely
                            pic_page = 0
                            if hasattr(picture, "prov") and picture.prov:
                                pic_page = picture.prov[0].get("page", 0)
                            
                            content_list.append({
                                "type": "image",
                                "text": f"[Image: {image_path.name}]",
                                "image_path": str(image_path),
                                "caption": getattr(picture, "caption", ""),
                                "page": pic_page,
                                "metadata": {
                                    "source": file_path.name,
                                    "image_id": idx,
                                }
                            })
                    except Exception as img_error:
                        logger.warning(f"Could not save image {idx}: {img_error}")
            
            logger.info(f"✓ Successfully parsed {len(content_list)} elements from {file_path.name}")
            return content_list
            
        except Exception as e:
            logger.error(f"✗ Error parsing document {file_path.name}: {e}")
            raise


async def parse_document_with_docling_async(
    file_path: str,
    output_dir: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Async wrapper to parse document with Docling
    
    Args:
        file_path: Path to document
        output_dir: Output directory for extracted content
        
    Returns:
        List of content chunks
    """
    parser = DoclingParser()
    # Run in thread to avoid blocking
    return await asyncio.to_thread(parser.parse, file_path, output_dir)


def parse_document_with_docling(
    file_path: str,
    output_dir: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Convenience function to parse document with Docling
    
    Args:
        file_path: Path to document
        output_dir: Output directory for extracted content
        
    Returns:
        List of content chunks
    """
    parser = DoclingParser()
    return parser.parse(file_path, output_dir)

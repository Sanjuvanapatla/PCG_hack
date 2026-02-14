import re
import uuid
import logging

logger = logging.getLogger(__name__)


class Chunker:
    def __init__(self):
        self.section_header_pattern = re.compile(
            r"^(SECTION|CHAPTER|PART)\s+\d+.*|^[A-Z\s0-9]{5,}$", re.IGNORECASE
        )
        self.clause_pattern = re.compile(r"^(Clause\s+)?\d+(\.\d+)+")

    def chunk_document(self, extracted_pages, doc_id):
        """
        Chunks the document and extracts structure.
        Uses PyMuPDF bounding boxes + Gemini Vision layout data.

        Returns: (chunks, document_structure)
        """
        chunks = []
        document_structure = {
            "sections": [],
            "tables_detected": [],
            "signatures_detected": [],
            "handwritten_regions": []
        }

        current_section = "General"
        sigs_found = set()

        for page_data in extracted_pages:
            page_num = page_data["page"]
            text = page_data["text"]
            method = page_data.get("method", "text_extraction")
            blocks = page_data.get("blocks", [])
            gemini_layout = page_data.get("gemini_layout", None)

            # --- Merge Gemini layout detections into structure ---
            if gemini_layout:
                for sec in gemini_layout.get("sections", []):
                    document_structure["sections"].append({
                        "title": sec.get("title", ""),
                        "page": page_num,
                        "summary": sec.get("summary", ""),
                        "confidence": "High"
                    })

                for tbl in gemini_layout.get("tables", []):
                    document_structure["tables_detected"].append({
                        "description": tbl.get("description", "Table detected"),
                        "page": page_num,
                        "rows": tbl.get("rows", 0),
                        "confidence": "High"
                    })

                for sig in gemini_layout.get("signatures", []):
                    sig_ctx = sig.get("context", "")
                    sig_key = f"{page_num}-{sig_ctx[:20]}"
                    if sig_key not in sigs_found:
                        document_structure["signatures_detected"].append({
                            "page": page_num,
                            "context": sig_ctx,
                            "confidence": "High"
                        })
                        sigs_found.add(sig_key)

                for hw in gemini_layout.get("handwritten_regions", []):
                    document_structure["handwritten_regions"].append({
                        "page": page_num,
                        "description": hw.get("description", ""),
                        "confidence": "Medium"
                    })

            # --- Process text blocks with bounding boxes ---
            if blocks:
                for block in blocks:
                    block_text = block.get("text", "").strip()
                    bbox = block.get("bbox", [])
                    if not block_text:
                        continue

                    lines = block_text.split("\n")
                    for line in lines:
                        line = line.strip()
                        if not line:
                            continue
                        self._process_line(
                            line, page_num, method, current_section,
                            bbox, chunks, document_structure, sigs_found
                        )
                        # Update current section if header detected
                        if self.section_header_pattern.match(line):
                            current_section = line
            else:
                # Fallback: process raw text line-by-line
                lines = text.split("\n")
                possible_table_lines = 0

                for line in lines:
                    line = line.strip()
                    if not line:
                        continue

                    if re.search(r"\w{3,}\s{3,}\w{3,}\s{3,}\w{3,}", line):
                        possible_table_lines += 1

                    self._process_line(
                        line, page_num, method, current_section,
                        [], chunks, document_structure, sigs_found
                    )
                    if self.section_header_pattern.match(line):
                        current_section = line

                if possible_table_lines > 3:
                    document_structure["tables_detected"].append({
                        "page": page_num,
                        "description": f"Potential table with {possible_table_lines} rows",
                        "confidence": "Medium"
                    })

        return chunks, document_structure

    def _process_line(self, line, page_num, method, current_section,
                      bbox, chunks, document_structure, sigs_found):
        """Process a single line: detect sections, signatures, and create chunk."""
        # Section detection (heuristic fallback; Gemini is primary)
        if self.section_header_pattern.match(line):
            # Avoid duplicates from Gemini
            existing_titles = {s["title"] for s in document_structure["sections"]}
            if line not in existing_titles:
                document_structure["sections"].append({
                    "title": line,
                    "page": page_num,
                    "summary": "",
                    "confidence": "Medium"
                })

        # Signature detection (heuristic fallback)
        if re.search(r"(signed by|signature:|authorized signatory)", line, re.IGNORECASE) or "_" * 10 in line:
            sig_key = f"{page_num}-{line[:20]}"
            if sig_key not in sigs_found:
                document_structure["signatures_detected"].append({
                    "page": page_num,
                    "context": line,
                    "bbox": bbox,
                    "confidence": "Medium"
                })
                sigs_found.add(sig_key)

        # Clause number detection
        clause_match = self.clause_pattern.match(line)
        clause_number = clause_match.group(0) if clause_match else None

        # OCR confidence scoring
        if method == "gemini_ocr":
            ocr_conf = 0.85
            parse_conf = 0.8
        elif method == "ocr":
            ocr_conf = 0.9
            parse_conf = 0.8
        else:
            ocr_conf = 1.0
            parse_conf = 1.0

        chunks.append({
            "chunk_id": str(uuid.uuid4()),
            "text": line,
            "page": page_num,
            "section": current_section,
            "clause_number": clause_number,
            "bbox": bbox,
            "ocr_confidence": ocr_conf,
            "parsing_confidence": parse_conf
        })


chunker = Chunker()

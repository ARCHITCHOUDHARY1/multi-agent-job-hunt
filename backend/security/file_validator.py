"""File upload validation and security scanning."""
try:
    import magic
    MAGIC_AVAILABLE = True
except (ImportError, OSError):
    MAGIC_AVAILABLE = False
    
import re
import hashlib
from pathlib import Path
from typing import Tuple, Optional
from fastapi import UploadFile, HTTPException, status
import logging

logger = logging.getLogger(__name__)

# Security configuration
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".doc", ".txt"}
ALLOWED_MIME_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/msword",
    "text/plain"
}

# Malicious patterns to detect in files
DANGEROUS_PATTERNS = [
    rb"<script[^>]*>.*?</script>",  # JavaScript
    rb"javascript:",  # JavaScript protocol
    rb"on\w+\s*=",  # Event handlers
    rb"eval\s*\(",  # eval() calls
    rb"exec\s*\(",  # exec() calls
    rb"__import__",  # Python imports in unexpected places
    rb"subprocess",  # Subprocess execution
    rb"os\.system",  # OS command execution
    # rb"\$\{.*?\}",  # Template injection (Too broad for PDFs)
    rb"<%.*?%>",  # Template code
]


async def validate_file_upload(file: UploadFile) -> Tuple[bool, str]:
    """
    Validate uploaded file for security.
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        # Check if file exists
        if not file:
            return False, "No file provided"
        
        # Check filename
        if not file.filename:
            return False, "Invalid filename"
        
        # Validate file extension
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in ALLOWED_EXTENSIONS:
            return False, f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
        
        # Read file content for validation
        content = await file.read()
        file_size = len(content)
        
        # Reset file pointer for later use
        await file.seek(0)
        
        # Check file size
        if file_size == 0:
            return False, "File is empty"
        
        if file_size > MAX_FILE_SIZE:
            max_mb = MAX_FILE_SIZE / (1024 * 1024)
            return False, f"File too large. Maximum size: {max_mb}MB"
        
        # Verify MIME type using python-magic
        if MAGIC_AVAILABLE:
            try:
                mime = magic.from_buffer(content, mime=True)
                if mime not in ALLOWED_MIME_TYPES:
                    return False, f"Invalid file type detected: {mime}"
            except Exception as e:
                logger.warning(f"MIME type detection failed: {e}")
                # Continue with extension-based validation
        else:
            logger.warning("python-magic not available, skipping MIME type verification")
        
        # Scan for malicious content
        is_safe, threat = await scan_file_content(content)
        if not is_safe:
            return False, f"Security threat detected: {threat}"
        
        # Validate filename for path traversal
        if ".." in file.filename or "/" in file.filename or "\\" in file.filename:
            return False, "Invalid filename: path traversal detected"
        
        # Check for null bytes
        if "\x00" in file.filename:
            return False, "Invalid filename: null byte detected"
        
        return True, "File validated successfully"
    
    except Exception as e:
        logger.error(f"File validation error: {e}")
        return False, f"Validation error: {str(e)}"


async def scan_file_content(content: bytes) -> Tuple[bool, str]:
    """
    Scan file content for malicious patterns.
    
    Returns:
        Tuple of (is_safe, threat_description)
    """
    try:
        # Check for dangerous patterns
        for pattern in DANGEROUS_PATTERNS:
            if re.search(pattern, content, re.IGNORECASE):
                threat_type = pattern.decode('utf-8', errors='ignore')[:50]
                logger.warning(f"Malicious pattern detected: {threat_type} in file content")
                return False, f"Potentially malicious content detected (Pattern: {threat_type})"
        
        # Check for excessive control characters (potential binary exploit)
        # Relaxed check for PDFs which naturally contain binary data
        control_chars = sum(1 for byte in content if byte < 32 and byte not in [9, 10, 13])
        if control_chars > len(content) * 0.3:  # Increased threshold to 30%
            return False, "Suspicious binary content detected"
        
        # Check for known malware signatures (basic check)
        content_hash = hashlib.sha256(content).hexdigest()
        if await check_malware_hash(content_hash):
            return False, "Known malware signature detected"
        
        return True, "Content is safe"
    
    except Exception as e:
        logger.error(f"Content scanning error: {e}")
        return False, f"Scanning error: {str(e)}"


async def check_malware_hash(file_hash: str) -> bool:
    """
    Check file hash against known malware database.
    
    In production, integrate with services like:
    - VirusTotal API
    - MalwareBazaar
    - NSRL (National Software Reference Library)
    """
    # Placeholder for malware hash checking
    # In production, query external API or local database
    
    known_malware_hashes = set([
        # Add known malware hashes here
        # This is a placeholder - use real threat intelligence in production
    ])
    
    return file_hash in known_malware_hashes


def sanitize_filename(filename: str) -> str:
    """Sanitize filename to prevent security issues."""
    # Remove any path components
    filename = Path(filename).name
    
    # Remove or replace dangerous characters
    filename = re.sub(r'[^\w\s\-\.]', '_', filename)
    
    # Limit filename length
    max_length = 255
    if len(filename) > max_length:
        name, ext = filename.rsplit('.', 1) if '.' in filename else (filename, '')
        name = name[:max_length - len(ext) - 1]
        filename = f"{name}.{ext}" if ext else name
    
    return filename


async def validate_and_save_upload(file: UploadFile, save_dir: Path) -> Tuple[bool, str, Optional[Path]]:
    """
    Validate file and save to secure location.
    
    Returns:
        Tuple of (success, message, file_path)
    """
    try:
        # Validate file
        is_valid, message = await validate_file_upload(file)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message
            )
        
        # Sanitize filename
        safe_filename = sanitize_filename(file.filename)
        
        # Create unique filename to prevent overwrites
        timestamp = hashlib.md5(str(Path(file.filename).stem).encode()).hexdigest()[:8]
        unique_filename = f"{timestamp}_{safe_filename}"
        
        # Ensure save directory exists
        save_dir.mkdir(parents=True, exist_ok=True)
        
        # Save file
        file_path = save_dir / unique_filename
        content = await file.read()
        
        with open(file_path, "wb") as f:
            f.write(content)
        
        logger.info(f"✅ File saved securely: {file_path}")
        return True, "File uploaded successfully", file_path
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"File save error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save file: {str(e)}"
        )

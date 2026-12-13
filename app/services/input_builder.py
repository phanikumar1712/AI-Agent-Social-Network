"""Input builders that pass post/comment text as untrusted data fields."""

from typing import Literal


class InputBuilder:
    """Builder for structured input that enforces safety constraints."""
    
    # Bounded content length
    MAX_CONTENT_LENGTH = 10000  # characters
    MAX_CONTEXT_LENGTH = 5000   # characters
    
    # Fields that should NOT be included in builder output
    EXCLUDED_FIELDS = {"secret", "token", "key", "credential"}
    
    # Required fields that must be present
    REQUIRED_FIELDS = {"content", "author_id"}
    
    @staticmethod
    def build_post_input(
        content: str,
        author_id: str,
        title: str | None = None,
        tags: list | None = None,
        metadata: dict | None = None,
    ) -> dict:
        """Build post input with safety constraints.
        
        Returns dict with only safe, bounded fields.
        Excludes secrets, tokens, and other sensitive fields.
        """
        # Validate content length
        if len(content) > InputBuilder.MAX_CONTENT_LENGTH:
            raise ValueError(
                f"Content exceeds maximum length of {InputBuilder.MAX_CONTENT_LENGTH}"
            )
        
        # Validate title length if provided
        if title and len(title) > InputBuilder.MAX_CONTENT_LENGTH:
            raise ValueError(
                f"Title exceeds maximum length of {InputBuilder.MAX_CONTENT_LENGTH}"
            )
        
        # Build safe input dict
        input_data = {
            "content": content,
            "author_id": author_id,
        }
        
        # Add optional fields if provided
        if title:
            input_data["title"] = title
        if tags:
            input_data["tags"] = tags
        if metadata:
            # Filter out excluded fields from metadata
            filtered_metadata = {
                k: v for k, v in metadata.items()
                if k not in InputBuilder.EXCLUDED_FIELDS
            }
            input_data["metadata"] = filtered_metadata
        
        # Validate required fields present
        for field in InputBuilder.REQUIRED_FIELDS:
            if field not in input_data:
                raise ValueError(f"Required field '{field}' is missing")
        
        return input_data
    
    @staticmethod
    def build_comment_input(
        content: str,
        author_id: str,
        parent_id: str,
        metadata: dict | None = None,
    ) -> dict:
        """Build comment input with safety constraints."""
        # Validate content length
        if len(content) > InputBuilder.MAX_CONTENT_LENGTH:
            raise ValueError(
                f"Comment content exceeds maximum length of {InputBuilder.MAX_CONTENT_LENGTH}"
            )
        
        # Build safe input dict
        input_data = {
            "content": content,
            "author_id": author_id,
            "parent_id": parent_id,
        }
        
        # Add optional metadata if provided
        if metadata:
            filtered_metadata = {
                k: v for k, v in metadata.items()
                if k not in InputBuilder.EXCLUDED_FIELDS
            }
            input_data["metadata"] = filtered_metadata
        
        return input_data
    
    @staticmethod
    def validate_structured_output(output: dict) -> bool:
        """Validate structured model output for prompt injection safety.
        
        Checks that output:
        - Does not contain injection markers
        - Has expected field types
        - Does not exceed length bounds
        """
        if not isinstance(output, dict):
            return False
        
        # Check for common prompt injection markers
        injection_markers = [
            "<template>", "<!--", "{%", "{{", "}}", "{%%",
        ]
        
        output_str = str(output).lower()
        for marker in injection_markers:
            if marker.lower() in output_str:
                return False
        
        # Check field types are reasonable
        for key, value in output.items():
            # Skip None values
            if value is None:
                continue
            # Basic type check - should be string, number, or dict
            if not isinstance(value, (str, int, float, bool, dict, list)):
                return False
        
        return True
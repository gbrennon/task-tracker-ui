"""Integration tests for JsonFileStorage."""

import pytest
import json
import os
from pathlib import Path

from task_tracker_tui.infrastructure.persistence.json_file_storage import JsonFileStorage


@pytest.mark.integration
class TestJsonFileStorageIntegration:
    """Integration tests for JsonFileStorage with actual file I/O."""

    @pytest.mark.asyncio
    async def test_load_empty_file_returns_empty_dict(self) -> None:
        """Test loading from a non-existent file returns empty dict."""
        # Use a path that doesn't exist
        storage = JsonFileStorage(Path("/tmp/nonexistent_file_12345.json"))
        result = await storage.load()
        
        assert isinstance(result, dict)
        assert len(result) == 0

    @pytest.mark.asyncio
    async def test_load_valid_json_returns_data(self, temp_json_file: Path) -> None:
        """Test loading valid JSON data from file."""
        storage = JsonFileStorage(temp_json_file)
        
        # Write test data
        test_data = {"item1": {"id": "item1", "name": "Test Item"}}
        temp_json_file.write_text(json.dumps(test_data))
        
        # Load and verify
        result = await storage.load()
        assert result == test_data
        assert result["item1"]["name"] == "Test Item"

    @pytest.mark.asyncio
    async def test_load_empty_json_object_returns_empty_dict(self, temp_json_file: Path) -> None:
        """Test loading empty JSON object {}."""
        storage = JsonFileStorage(temp_json_file)
        temp_json_file.write_text("{}")
        
        result = await storage.load()
        assert result == {}

    @pytest.mark.asyncio
    async def test_load_corrupted_json_returns_empty_dict(self, temp_json_file: Path) -> None:
        """Test that corrupted JSON returns empty dict."""
        storage = JsonFileStorage(temp_json_file)
        
        # Write invalid JSON
        temp_json_file.write_text("{invalid json}")
        
        result = await storage.load()
        assert result == {}

    @pytest.mark.asyncio
    async def test_persist_creates_new_record(self, temp_json_file: Path) -> None:
        """Test persisting a new record creates it in storage."""
        storage = JsonFileStorage(temp_json_file)
        data = {"id": "record1", "name": "First Record"}
        
        await storage.persist(data)
        
        # Verify file was written
        assert temp_json_file.exists()
        
        # Verify content
        result = await storage.load()
        assert "record1" in result
        assert result["record1"]["name"] == "First Record"

    @pytest.mark.asyncio
    async def test_persist_multiple_records(self, temp_json_file: Path) -> None:
        """Test persisting multiple records."""
        storage = JsonFileStorage(temp_json_file)
        data1 = {"id": "record1", "value": 1}
        data2 = {"id": "record2", "value": 2}
        
        await storage.persist(data1)
        await storage.persist(data2)
        
        result = await storage.load()
        assert len(result) == 2
        assert result["record1"]["value"] == 1
        assert result["record2"]["value"] == 2

    @pytest.mark.asyncio
    async def test_persist_updates_existing_record(self, temp_json_file: Path) -> None:
        """Test that persisting overwrites existing record with same id."""
        storage = JsonFileStorage(temp_json_file)
        original = {"id": "record1", "name": "Original"}
        updated = {"id": "record1", "name": "Updated"}
        
        await storage.persist(original)
        await storage.persist(updated)
        
        result = await storage.load()
        assert len(result) == 1  # Still only one record
        assert result["record1"]["name"] == "Updated"

    @pytest.mark.asyncio
    async def test_persist_preserves_other_records(self, temp_json_file: Path) -> None:
        """Test that updating one record preserves others."""
        storage = JsonFileStorage(temp_json_file)
        data1 = {"id": "record1", "value": 1}
        data2 = {"id": "record2", "value": 2}
        data1_updated = {"id": "record1", "value": 10}
        
        await storage.persist(data1)
        await storage.persist(data2)
        await storage.persist(data1_updated)
        
        result = await storage.load()
        assert result["record1"]["value"] == 10
        assert result["record2"]["value"] == 2

    @pytest.mark.asyncio
    async def test_remove_deletes_existing_record(self, temp_json_file: Path) -> None:
        """Test removing an existing record."""
        storage = JsonFileStorage(temp_json_file)
        data1 = {"id": "record1", "name": "Record 1"}
        data2 = {"id": "record2", "name": "Record 2"}
        
        await storage.persist(data1)
        await storage.persist(data2)
        
        await storage.remove("record1")
        
        result = await storage.load()
        assert "record1" not in result
        assert "record2" in result
        assert len(result) == 1

    @pytest.mark.asyncio
    async def test_remove_nonexistent_record_is_noop(self, temp_json_file: Path) -> None:
        """Test removing non-existent record doesn't cause error."""
        storage = JsonFileStorage(temp_json_file)
        data = {"id": "record1", "name": "Record 1"}
        await storage.persist(data)
        
        # Remove non-existent record (should not error)
        await storage.remove("nonexistent")
        
        # Verify original data still exists
        result = await storage.load()
        assert "record1" in result
        assert len(result) == 1

    @pytest.mark.asyncio
    async def test_remove_from_empty_storage_is_noop(self, temp_json_file: Path) -> None:
        """Test removing from empty storage doesn't cause error."""
        storage = JsonFileStorage(temp_json_file)
        # File is empty/non-existent
        await storage.remove("any_id")
        
        result = await storage.load()
        assert result == {}

    @pytest.mark.asyncio
    async def test_persist_and_load_roundtrip(self, temp_json_file: Path) -> None:
        """Test that data can be persisted and loaded correctly."""
        storage = JsonFileStorage(temp_json_file)
        original_data = {
            "id": "test-id",
            "name": "Test Name",
            "value": 123,
            "nested": {"key": "value"}
        }
        
        await storage.persist(original_data)
        result = await storage.load()
        
        assert result["test-id"] == original_data

    @pytest.mark.asyncio
    async def test_persistence_across_instances(self, temp_json_file: Path) -> None:
        """Test that data persisted by one instance is readable by another."""
        storage = JsonFileStorage(temp_json_file)
        data = {"id": "shared-data", "content": "This is shared"}
        
        # First instance persists
        await storage.persist(data)
        
        # Second instance reads
        storage2 = JsonFileStorage(temp_json_file)
        result = await storage2.load()
        
        assert result["shared-data"]["content"] == "This is shared"

    @pytest.mark.asyncio
    async def test_file_formatting_is_valid_json(self, temp_json_file: Path) -> None:
        """Test that written file contains valid, formatted JSON."""
        storage = JsonFileStorage(temp_json_file)
        data1 = {"id": "record1", "value": 1}
        data2 = {"id": "record2", "value": 2}
        
        await storage.persist(data1)
        await storage.persist(data2)
        
        # Read raw file content
        file_content = temp_json_file.read_text()
        
        # Should be valid JSON
        parsed = json.loads(file_content)
        assert "record1" in parsed
        assert "record2" in parsed
        
        # Should be formatted with indentation (contains newlines)
        assert "\n" in file_content

    @pytest.mark.asyncio
    async def test_special_characters_in_data(self, temp_json_file: Path) -> None:
        """Test storing data with special characters."""
        storage = JsonFileStorage(temp_json_file)
        data = {
            "id": "special",
            "text": "Quote: \"Hello\", Newline:\\n, Tab:\\t",
            "unicode": "Unicode: é à ü 中文"
        }
        
        await storage.persist(data)
        result = await storage.load()
        
        assert result["special"]["text"] == data["text"]
        assert result["special"]["unicode"] == data["unicode"]

    @pytest.mark.asyncio
    async def test_remove_last_record_leaves_empty_dict(self, temp_json_file: Path) -> None:
        """Test that removing the last record leaves empty dict."""
        storage = JsonFileStorage(temp_json_file)
        data = {"id": "only-record", "value": 1}
        
        await storage.persist(data)
        await storage.remove("only-record")
        
        result = await storage.load()
        assert result == {}

    @pytest.mark.asyncio
    async def test_remove_does_not_modify_file_if_record_not_found(self, temp_json_file: Path) -> None:
        """Test that file timestamp doesn't change if record not found."""
        storage = JsonFileStorage(temp_json_file)
        data = {"id": "record1", "value": 1}
        await storage.persist(data)
        
        # Get file modification time
        original_mtime = temp_json_file.stat().st_mtime
        
        # Try to remove non-existent record
        import time
        time.sleep(0.01)  # Ensure time would change if file was written
        await storage.remove("nonexistent")
        
        # File should not have been modified
        new_mtime = temp_json_file.stat().st_mtime
        assert original_mtime == new_mtime

    @pytest.mark.asyncio
    async def test_large_data_persistence(self, temp_json_file: Path) -> None:
        """Test storing large amounts of data."""
        storage = JsonFileStorage(temp_json_file)
        
        # Create large dataset
        large_data: dict = {}
        for i in range(1000):
            large_data[f"record{i}"] = {
                "id": f"record{i}",
                "index": i,
                "data": f"Data content {i}" * 10
            }
        
        # Persist first 100 records
        for i in range(100):
            record_id = f"record{i}"
            await storage.persist(large_data[record_id])
        
        # Load and verify
        result = await storage.load()
        assert len(result) == 100
        assert result["record50"]["index"] == 50

    @pytest.mark.asyncio
    async def test_empty_string_values_preserved(self, temp_json_file: Path) -> None:
        """Test that empty string values are preserved."""
        storage = JsonFileStorage(temp_json_file)
        data = {"id": "empty-strings", "value1": "", "value2": "not empty"}
        
        await storage.persist(data)
        result = await storage.load()
        
        assert result["empty-strings"]["value1"] == ""
        assert result["empty-strings"]["value2"] == "not empty"

    @pytest.mark.asyncio
    async def test_numeric_and_boolean_values_preserved(self, temp_json_file: Path) -> None:
        """Test that various data types are preserved correctly."""
        storage = JsonFileStorage(temp_json_file)
        data = {
            "id": "types",
            "integer": 42,
            "float": 3.14,
            "boolean_true": True,
            "boolean_false": False,
            "null": None
        }
        
        await storage.persist(data)
        result = await storage.load()
        
        assert result["types"]["integer"] == 42
        assert result["types"]["float"] == 3.14
        assert result["types"]["boolean_true"] is True
        assert result["types"]["boolean_false"] is False
        assert result["types"]["null"] is None

    @pytest.mark.asyncio
    async def test_nested_dict_values_preserved(self, temp_json_file: Path) -> None:
        """Test that nested dictionaries are preserved."""
        storage = JsonFileStorage(temp_json_file)
        data = {
            "id": "nested",
            "level1": {
                "level2": {
                    "level3": {"value": "deep"}
                }
            }
        }
        
        await storage.persist(data)
        result = await storage.load()
        
        assert result["nested"]["level1"]["level2"]["level3"]["value"] == "deep"

    @pytest.mark.asyncio
    async def test_list_values_in_data(self, temp_json_file: Path) -> None:
        """Test that list values are preserved."""
        storage = JsonFileStorage(temp_json_file)
        data = {
            "id": "list-record",
            "items": [1, 2, 3, "four", 5.0],
            "nested_lists": [[1, 2], [3, 4]]
        }
        
        await storage.persist(data)
        result = await storage.load()
        
        assert result["list-record"]["items"] == [1, 2, 3, "four", 5.0]
        assert result["list-record"]["nested_lists"] == [[1, 2], [3, 4]]

    @pytest.mark.asyncio
    async def test_concurrent_operations_sequence(self, temp_json_file: Path) -> None:
        """Test sequence of operations maintains consistency."""
        storage = JsonFileStorage(temp_json_file)
        
        # Simulate a realistic workflow
        
        # 1. Create record
        await storage.persist({"id": "user1", "name": "Alice", "score": 0})
        
        # 2. Update record
        await storage.persist({"id": "user1", "name": "Alice", "score": 10})
        
        # 3. Add another record
        await storage.persist({"id": "user2", "name": "Bob", "score": 20})
        
        # 4. Update first record again
        await storage.persist({"id": "user1", "name": "Alice", "score": 15})
        
        # 5. Delete second record
        await storage.remove("user2")
        
        # 6. Add new record
        await storage.persist({"id": "user3", "name": "Charlie", "score": 25})
        
        # Verify final state
        result = await storage.load()
        assert len(result) == 2
        assert result["user1"]["score"] == 15
        assert "user2" not in result
        assert result["user3"]["name"] == "Charlie"


@pytest.mark.integration
class TestJsonFileStorageEdgeCases:
    """Integration tests for edge cases and error conditions."""

    @pytest.mark.asyncio
    async def test_file_with_whitespace_only_returns_empty_dict(self, temp_json_file: Path) -> None:
        """Test that file with only whitespace returns empty dict."""
        temp_json_file.write_text("   \n\n   ")
        
        storage = JsonFileStorage(temp_json_file)
        # This will raise JSONDecodeError which is caught
        result = await storage.load()
        assert result == {}

    @pytest.mark.asyncio
    async def test_file_with_comment_like_content_returns_empty_dict(self, temp_json_file: Path) -> None:
        """Test that JSON with comments (invalid JSON) returns empty dict."""
        # JSON doesn't support comments, so this is invalid
        temp_json_file.write_text('{"key": "value"} // comment')
        
        storage = JsonFileStorage(temp_json_file)
        result = await storage.load()
        assert result == {}

    @pytest.mark.asyncio
    async def test_persist_to_readonly_directory_raises_error(self, temp_json_file: Path) -> None:
        """Test that persisting to read-only directory raises an error."""
        import tempfile
        # Create a read-only directory (if possible)
        readonly_dir = Path(tempfile.gettempdir()) / "readonly_test_12345"
        try:
            readonly_dir.mkdir(exist_ok=True)
            readonly_dir.chmod(0o444)
            
            storage = JsonFileStorage(readonly_dir / "test.json")
            data = {"id": "test", "value": 1}
            
            # Should raise PermissionError
            with pytest.raises((PermissionError, OSError)):
                await storage.persist(data)
        finally:
            # Clean up - restore permissions
            try:
                readonly_dir.chmod(0o755)
                readonly_dir.rmdir()
            except:
                pass

    @pytest.mark.asyncio
    async def test_load_json_array_instead_of_object_returns_array(self, temp_json_file: Path) -> None:
        """Test that JSON array is returned as-is by load()."""
        temp_json_file.write_text('[{"id": "record1"}]')
        
        storage = JsonFileStorage(temp_json_file)
        result = await storage.load()
        # load() returns whatever is in the JSON, even if it's not a dict
        assert isinstance(result, list)
        assert len(result) == 1
        assert result[0]["id"] == "record1"

    @pytest.mark.asyncio
    async def test_very_long_key_names(self, temp_json_file: Path) -> None:
        """Test storage with very long key names."""
        storage = JsonFileStorage(temp_json_file)
        long_key = "k" * 1000
        data = {"id": long_key, "value": "test"}
        
        await storage.persist(data)
        
        result = await storage.load()
        assert long_key in result

    @pytest.mark.asyncio
    async def test_numeric_string_ids(self, temp_json_file: Path) -> None:
        """Test that numeric string IDs work correctly."""
        storage = JsonFileStorage(temp_json_file)
        data1 = {"id": "12345", "value": "numeric string id"}
        data2 = {"id": "99999", "value": "another numeric"}
        
        await storage.persist(data1)
        await storage.persist(data2)
        
        result = await storage.load()
        assert result["12345"]["value"] == "numeric string id"
        assert result["99999"]["value"] == "another numeric"

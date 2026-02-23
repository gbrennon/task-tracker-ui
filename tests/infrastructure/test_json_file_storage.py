"""Integration tests for JsonFileStorage."""

import pytest
import json
import tempfile
import os
from pathlib import Path

from task_tracker_tui.infrastructure.persistence.json_file_storage import JsonFileStorage


@pytest.mark.integration
class TestJsonFileStorageIntegration:
    """Integration tests for JsonFileStorage with actual file I/O."""

    def setup_method(self):
        """Create a temporary file for each test."""
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        self.temp_file.close()
        self.file_path = Path(self.temp_file.name)
        self.storage = JsonFileStorage(self.file_path)

    def teardown_method(self):
        """Clean up temporary file after each test."""
        if self.file_path.exists():
            os.unlink(self.file_path)

    def test_load_empty_file_returns_empty_dict(self):
        """Test loading from a non-existent file returns empty dict."""
        # Use a path that doesn't exist
        storage = JsonFileStorage(Path("/tmp/nonexistent_file_12345.json"))
        result = storage.load()
        
        assert isinstance(result, dict)
        assert len(result) == 0

    def test_load_valid_json_returns_data(self):
        """Test loading valid JSON data from file."""
        # Write test data
        test_data = {"item1": {"id": "item1", "name": "Test Item"}}
        self.file_path.write_text(json.dumps(test_data))
        
        # Load and verify
        result = self.storage.load()
        assert result == test_data
        assert result["item1"]["name"] == "Test Item"

    def test_load_empty_json_object_returns_empty_dict(self):
        """Test loading empty JSON object {}."""
        self.file_path.write_text("{}")
        
        result = self.storage.load()
        assert result == {}

    def test_load_corrupted_json_returns_empty_dict(self):
        """Test that corrupted JSON returns empty dict."""
        # Write invalid JSON
        self.file_path.write_text("{invalid json}")
        
        result = self.storage.load()
        assert result == {}

    def test_persist_creates_new_record(self):
        """Test persisting a new record creates it in storage."""
        data = {"id": "record1", "name": "First Record"}
        
        self.storage.persist(data)
        
        # Verify file was written
        assert self.file_path.exists()
        
        # Verify content
        result = self.storage.load()
        assert "record1" in result
        assert result["record1"]["name"] == "First Record"

    def test_persist_multiple_records(self):
        """Test persisting multiple records."""
        data1 = {"id": "record1", "value": 1}
        data2 = {"id": "record2", "value": 2}
        
        self.storage.persist(data1)
        self.storage.persist(data2)
        
        result = self.storage.load()
        assert len(result) == 2
        assert result["record1"]["value"] == 1
        assert result["record2"]["value"] == 2

    def test_persist_updates_existing_record(self):
        """Test that persisting overwrites existing record with same id."""
        original = {"id": "record1", "name": "Original"}
        updated = {"id": "record1", "name": "Updated"}
        
        self.storage.persist(original)
        self.storage.persist(updated)
        
        result = self.storage.load()
        assert len(result) == 1  # Still only one record
        assert result["record1"]["name"] == "Updated"

    def test_persist_preserves_other_records(self):
        """Test that updating one record preserves others."""
        data1 = {"id": "record1", "value": 1}
        data2 = {"id": "record2", "value": 2}
        data1_updated = {"id": "record1", "value": 10}
        
        self.storage.persist(data1)
        self.storage.persist(data2)
        self.storage.persist(data1_updated)
        
        result = self.storage.load()
        assert result["record1"]["value"] == 10
        assert result["record2"]["value"] == 2

    def test_remove_deletes_existing_record(self):
        """Test removing an existing record."""
        data1 = {"id": "record1", "name": "Record 1"}
        data2 = {"id": "record2", "name": "Record 2"}
        
        self.storage.persist(data1)
        self.storage.persist(data2)
        
        self.storage.remove("record1")
        
        result = self.storage.load()
        assert "record1" not in result
        assert "record2" in result
        assert len(result) == 1

    def test_remove_nonexistent_record_is_noop(self):
        """Test removing non-existent record doesn't cause error."""
        data = {"id": "record1", "name": "Record 1"}
        self.storage.persist(data)
        
        # Remove non-existent record (should not error)
        self.storage.remove("nonexistent")
        
        # Verify original data still exists
        result = self.storage.load()
        assert "record1" in result
        assert len(result) == 1

    def test_remove_from_empty_storage_is_noop(self):
        """Test removing from empty storage doesn't cause error."""
        # File is empty/non-existent
        self.storage.remove("any_id")
        
        result = self.storage.load()
        assert result == {}

    def test_persist_and_load_roundtrip(self):
        """Test that data can be persisted and loaded correctly."""
        original_data = {
            "id": "test-id",
            "name": "Test Name",
            "value": 123,
            "nested": {"key": "value"}
        }
        
        self.storage.persist(original_data)
        result = self.storage.load()
        
        assert result["test-id"] == original_data

    def test_persistence_across_instances(self):
        """Test that data persisted by one instance is readable by another."""
        data = {"id": "shared-data", "content": "This is shared"}
        
        # First instance persists
        self.storage.persist(data)
        
        # Second instance reads
        storage2 = JsonFileStorage(self.file_path)
        result = storage2.load()
        
        assert result["shared-data"]["content"] == "This is shared"

    def test_file_formatting_is_valid_json(self):
        """Test that written file contains valid, formatted JSON."""
        data1 = {"id": "record1", "value": 1}
        data2 = {"id": "record2", "value": 2}
        
        self.storage.persist(data1)
        self.storage.persist(data2)
        
        # Read raw file content
        file_content = self.file_path.read_text()
        
        # Should be valid JSON
        parsed = json.loads(file_content)
        assert "record1" in parsed
        assert "record2" in parsed
        
        # Should be formatted with indentation (contains newlines)
        assert "\n" in file_content

    def test_special_characters_in_data(self):
        """Test storing data with special characters."""
        data = {
            "id": "special",
            "text": "Quote: \"Hello\", Newline:\\n, Tab:\\t",
            "unicode": "Unicode: é à ü 中文"
        }
        
        self.storage.persist(data)
        result = self.storage.load()
        
        assert result["special"]["text"] == data["text"]
        assert result["special"]["unicode"] == data["unicode"]

    def test_remove_last_record_leaves_empty_dict(self):
        """Test that removing the last record leaves empty dict."""
        data = {"id": "only-record", "value": 1}
        
        self.storage.persist(data)
        self.storage.remove("only-record")
        
        result = self.storage.load()
        assert result == {}

    def test_remove_does_not_modify_file_if_record_not_found(self):
        """Test that file timestamp doesn't change if record not found."""
        data = {"id": "record1", "value": 1}
        self.storage.persist(data)
        
        # Get file modification time
        original_mtime = self.file_path.stat().st_mtime
        
        # Try to remove non-existent record
        import time
        time.sleep(0.01)  # Ensure time would change if file was written
        self.storage.remove("nonexistent")
        
        # File should not have been modified
        new_mtime = self.file_path.stat().st_mtime
        assert original_mtime == new_mtime

    def test_large_data_persistence(self):
        """Test storing large amounts of data."""
        # Create large dataset
        large_data = {}
        for i in range(1000):
            large_data[f"record{i}"] = {
                "id": f"record{i}",
                "index": i,
                "data": f"Data content {i}" * 10
            }
        
        # Persist first 100 records
        for i in range(100):
            record_id = f"record{i}"
            self.storage.persist(large_data[record_id])
        
        # Load and verify
        result = self.storage.load()
        assert len(result) == 100
        assert result["record50"]["index"] == 50

    def test_empty_string_values_preserved(self):
        """Test that empty string values are preserved."""
        data = {"id": "empty-strings", "value1": "", "value2": "not empty"}
        
        self.storage.persist(data)
        result = self.storage.load()
        
        assert result["empty-strings"]["value1"] == ""
        assert result["empty-strings"]["value2"] == "not empty"

    def test_numeric_and_boolean_values_preserved(self):
        """Test that various data types are preserved correctly."""
        data = {
            "id": "types",
            "integer": 42,
            "float": 3.14,
            "boolean_true": True,
            "boolean_false": False,
            "null": None
        }
        
        self.storage.persist(data)
        result = self.storage.load()
        
        assert result["types"]["integer"] == 42
        assert result["types"]["float"] == 3.14
        assert result["types"]["boolean_true"] is True
        assert result["types"]["boolean_false"] is False
        assert result["types"]["null"] is None

    def test_nested_dict_values_preserved(self):
        """Test that nested dictionaries are preserved."""
        data = {
            "id": "nested",
            "level1": {
                "level2": {
                    "level3": {"value": "deep"}
                }
            }
        }
        
        self.storage.persist(data)
        result = self.storage.load()
        
        assert result["nested"]["level1"]["level2"]["level3"]["value"] == "deep"

    def test_list_values_in_data(self):
        """Test that list values are preserved."""
        data = {
            "id": "list-record",
            "items": [1, 2, 3, "four", 5.0],
            "nested_lists": [[1, 2], [3, 4]]
        }
        
        self.storage.persist(data)
        result = self.storage.load()
        
        assert result["list-record"]["items"] == [1, 2, 3, "four", 5.0]
        assert result["list-record"]["nested_lists"] == [[1, 2], [3, 4]]

    def test_concurrent_operations_sequence(self):
        """Test sequence of operations maintains consistency."""
        # Simulate a realistic workflow
        
        # 1. Create record
        self.storage.persist({"id": "user1", "name": "Alice", "score": 0})
        
        # 2. Update record
        self.storage.persist({"id": "user1", "name": "Alice", "score": 10})
        
        # 3. Add another record
        self.storage.persist({"id": "user2", "name": "Bob", "score": 20})
        
        # 4. Update first record again
        self.storage.persist({"id": "user1", "name": "Alice", "score": 15})
        
        # 5. Delete second record
        self.storage.remove("user2")
        
        # 6. Add new record
        self.storage.persist({"id": "user3", "name": "Charlie", "score": 25})
        
        # Verify final state
        result = self.storage.load()
        assert len(result) == 2
        assert result["user1"]["score"] == 15
        assert "user2" not in result
        assert result["user3"]["name"] == "Charlie"


@pytest.mark.integration
class TestJsonFileStorageEdgeCases:
    """Integration tests for edge cases and error conditions."""

    def setup_method(self):
        """Create a temporary file for each test."""
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        self.temp_file.close()
        self.file_path = Path(self.temp_file.name)

    def teardown_method(self):
        """Clean up temporary file after each test."""
        if self.file_path.exists():
            os.unlink(self.file_path)

    def test_file_with_whitespace_only_returns_empty_dict(self):
        """Test that file with only whitespace returns empty dict."""
        self.file_path.write_text("   \n\n   ")
        
        storage = JsonFileStorage(self.file_path)
        # This will raise JSONDecodeError which is caught
        result = storage.load()
        assert result == {}

    def test_file_with_comment_like_content_returns_empty_dict(self):
        """Test that JSON with comments (invalid JSON) returns empty dict."""
        # JSON doesn't support comments, so this is invalid
        self.file_path.write_text('{"key": "value"} // comment')
        
        storage = JsonFileStorage(self.file_path)
        result = storage.load()
        assert result == {}

    def test_persist_to_readonly_directory_raises_error(self):
        """Test that persisting to read-only directory raises an error."""
        # Create a read-only directory (if possible)
        readonly_dir = Path(tempfile.gettempdir()) / "readonly_test_12345"
        try:
            readonly_dir.mkdir(exist_ok=True)
            readonly_dir.chmod(0o444)
            
            storage = JsonFileStorage(readonly_dir / "test.json")
            data = {"id": "test", "value": 1}
            
            # Should raise PermissionError
            with pytest.raises((PermissionError, OSError)):
                storage.persist(data)
        finally:
            # Clean up - restore permissions
            try:
                readonly_dir.chmod(0o755)
                readonly_dir.rmdir()
            except:
                pass

    def test_load_json_array_instead_of_object_returns_array(self):
        """Test that JSON array is returned as-is by load()."""
        self.file_path.write_text('[{"id": "record1"}]')
        
        storage = JsonFileStorage(self.file_path)
        result = storage.load()
        # load() returns whatever is in the JSON, even if it's not a dict
        assert isinstance(result, list)
        assert len(result) == 1
        assert result[0]["id"] == "record1"

    def test_very_long_key_names(self):
        """Test storage with very long key names."""
        long_key = "k" * 1000
        data = {"id": long_key, "value": "test"}
        
        storage = JsonFileStorage(self.file_path)
        storage.persist(data)
        
        result = storage.load()
        assert long_key in result

    def test_numeric_string_ids(self):
        """Test that numeric string IDs work correctly."""
        data1 = {"id": "12345", "value": "numeric string id"}
        data2 = {"id": "99999", "value": "another numeric"}
        
        storage = JsonFileStorage(self.file_path)
        storage.persist(data1)
        storage.persist(data2)
        
        result = storage.load()
        assert result["12345"]["value"] == "numeric string id"
        assert result["99999"]["value"] == "another numeric"
